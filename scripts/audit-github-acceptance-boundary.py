#!/usr/bin/env python3
"""Audit effective GitHub acceptance-boundary evidence from read-only API snapshots.

The auditor never changes repository settings. Missing or inaccessible protection
snapshots remain UNKNOWN; an empty ruleset/status-check list is not treated as
evidence that another protection mechanism is absent.
"""
from __future__ import annotations
import argparse, fnmatch, json, sys
from pathlib import Path
from typing import Any

def _read_json(path: Path) -> Any:
    try: return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON snapshot {path}: {exc}") from exc

def _patterns_match(patterns: list[str], branch: str) -> bool:
    for pattern in patterns:
        if pattern in ("~ALL", "~DEFAULT_BRANCH"): return True
        if pattern.startswith("refs/heads/"): pattern = pattern.removeprefix("refs/heads/")
        if fnmatch.fnmatchcase(branch, pattern): return True
    return False

def ruleset_applies(ruleset: dict, default_branch: str) -> bool:
    if ruleset.get("enforcement") != "active" or ruleset.get("target") != "branch": return False
    conditions = ruleset.get("conditions")
    if not isinstance(conditions, dict): return False
    ref_name = conditions.get("ref_name")
    if not isinstance(ref_name, dict): return False
    include, exclude = ref_name.get("include", []), ref_name.get("exclude", [])
    if not isinstance(include, list) or not isinstance(exclude, list): return False
    if exclude and _patterns_match(exclude, default_branch): return False
    return bool(include) and _patterns_match(include, default_branch)

def _rule_parameters(ruleset: dict, rule_type: str) -> list[dict]:
    rules = ruleset.get("rules", [])
    if not isinstance(rules, list): return []
    return [r.get("parameters", {}) if isinstance(r.get("parameters", {}), dict) else {}
            for r in rules if isinstance(r, dict) and r.get("type") == rule_type]

def _status_check_names(parameters: dict) -> list[str]:
    items = parameters.get("required_status_checks", []) or []
    if not isinstance(items, list):
        return []
    names = {
        item["context"] for item in items
        if isinstance(item, dict) and isinstance(item.get("context"), str) and item["context"]
    }
    return sorted(names)

def build_report(repository: dict, rulesets_snapshot: Any, branch_protection: Any = None,
                 branch_protection_error: str | None = None) -> dict:
    if not isinstance(repository, dict): raise ValueError("repository snapshot must be a JSON object")
    default_branch, full_name = repository.get("default_branch"), repository.get("full_name")
    if not isinstance(default_branch, str) or not default_branch: raise ValueError("repository snapshot must contain default_branch")
    if not isinstance(full_name, str) or not full_name: raise ValueError("repository snapshot must contain full_name")
    if not isinstance(rulesets_snapshot, list) or any(not isinstance(x, dict) for x in rulesets_snapshot):
        raise ValueError("rulesets snapshot must be a JSON array of objects")
    applicable = [x for x in rulesets_snapshot if ruleset_applies(x, default_branch)]
    pull = [p for x in applicable for p in _rule_parameters(x, "pull_request")]
    checks = [p for x in applicable for p in _rule_parameters(x, "required_status_checks")]
    required_checks = sorted({n for p in checks for n in _status_check_names(p)})
    review_counts = [p["required_approving_review_count"] for p in pull
                     if isinstance(p.get("required_approving_review_count"), int)
                     and not isinstance(p.get("required_approving_review_count"), bool)]
    approval_count = max(review_counts) if review_counts else None
    code_owner = any(p.get("require_code_owner_review") is True for p in pull)
    extra_unattributed = any(p.get("require_extra_approval_for_unattributed_changes") is True for p in pull)
    bypass = []
    for item in applicable:
        for actor in item.get("bypass_actors", []) if isinstance(item.get("bypass_actors", []), list) else []:
            if isinstance(actor, dict): bypass.append({k: actor.get(k) for k in ("actor_id", "actor_type", "bypass_mode")})
    if branch_protection is not None:
        if not isinstance(branch_protection, dict): raise ValueError("branch-protection snapshot must be a JSON object")
        bp_state = "inspected"
        reviews = branch_protection.get("required_pull_request_reviews") or {}
        bp_approval = reviews.get("required_approving_review_count", 0) if isinstance(reviews, dict) else 0
        bp_code_owner = reviews.get("require_code_owner_reviews") is True if isinstance(reviews, dict) else False
        raw_checks = branch_protection.get("required_status_checks") or {}
        contexts = raw_checks.get("contexts", []) if isinstance(raw_checks, dict) else []
        bp_checks = sorted({x for x in contexts if isinstance(x, str) and x}) if isinstance(contexts, list) else []
        if not isinstance(bp_approval, int): bp_approval = 0
        if not isinstance(bp_checks, list): bp_checks = []
    elif branch_protection_error:
        bp_state, bp_approval, bp_code_owner, bp_checks = "unavailable", None, None, None
    else: bp_state, bp_approval, bp_code_owner, bp_checks = "not-supplied", None, None, None
    observed_review_counts = [x for x in (approval_count, bp_approval) if isinstance(x, int) and not isinstance(x, bool)]
    effective_reviews = max(observed_review_counts) if observed_review_counts else None
    effective_code_owner = code_owner or bp_code_owner is True
    effective_checks = sorted(set(required_checks) | set(bp_checks or []))
    branch_protection_reviews = branch_protection.get("required_pull_request_reviews") if isinstance(branch_protection, dict) else None
    pr_required = bool(pull) or (isinstance(branch_protection_reviews, dict) and bool(branch_protection_reviews))
    if not applicable and bp_state != "inspected": assessment = "unknown-no-applicable-active-ruleset"
    elif not pr_required: assessment = "no-pull-request-requirement-observed"
    elif effective_reviews is None and not effective_code_owner:
        assessment = "approval-requirement-unknown"
    elif effective_reviews == 0 and not effective_code_owner and not effective_checks:
        assessment = "pull-requests-required-but-no-independent-review-or-required-checks"
    elif effective_reviews == 0 and not effective_code_owner:
        assessment = "required-status-checks-observed-independent-review-not-required"
    elif not effective_checks: assessment = "pull-requests-and-review-required-but-no-required-status-checks"
    else: assessment = "required-controls-observed-policy-not-fully-assessed"
    return {
        "format": "govcheck.github-acceptance-boundary-audit/v1", "repository": full_name, "defaultBranch": default_branch,
        "applicableActiveRulesets": [{"id": x.get("id"), "name": x.get("name")} for x in applicable],
        "rulesetEvidence": {"pullRequestsRequired": pr_required,
            "requiredApprovingReviews": approval_count if pull else None,
            "codeOwnerReviewRequired": code_owner if pull else None, "requiredStatusChecks": required_checks,
            "extraApprovalForUnattributedChanges": extra_unattributed,
            "bypassActors": bypass,
            "currentUserBypassCapabilities": [
                {"rulesetId": x.get("id"), "present": "current_user_can_bypass" in x,
                 "value": x.get("current_user_can_bypass")} for x in applicable],
        },
        "branchProtectionEvidence": {"inspection": bp_state,
            "inspectionError": branch_protection_error if bp_state == "unavailable" else None,
            "requiredApprovingReviews": bp_approval, "codeOwnerReviewRequired": bp_code_owner, "requiredStatusChecks": bp_checks},
        "combinedObservedControls": {"pullRequestsRequiredObserved": pr_required,
            "minimumApprovingReviewsObserved": effective_reviews, "codeOwnerReviewRequiredObserved": effective_code_owner,
            "requiredStatusChecksObserved": effective_checks, "bypassActorsObserved": bypass},
        "assessment": assessment,
        "limitations": ["Report covers only supplied read-only API snapshots.",
            "Missing or inaccessible branch-protection evidence is UNKNOWN, not an empty policy.",
            "An empty required-status-check list means this ruleset contributes no required checks; other mechanisms may exist.",
            "Extra approval for unattributed changes is not a minimum independent-review requirement.",
            "Workflow execution, even a successful run, does not make a check required by repository policy.",
            "This audit does not test a real protected-ref rejection and never changes forge configuration."],
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True, help="GET /repos/{owner}/{repo} JSON")
    parser.add_argument("--rulesets", type=Path, required=True, help="GET /repos/{owner}/{repo}/rulesets JSON")
    parser.add_argument("--branch-protection", type=Path, help="Optional GET /branches/{branch}/protection JSON")
    parser.add_argument("--branch-protection-error", help="Record access/error response without treating it as an empty policy")
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.branch_protection and args.branch_protection_error: raise ValueError("provide a branch-protection snapshot or an access error, not both")
        report = build_report(_read_json(args.repository), _read_json(args.rulesets),
            _read_json(args.branch_protection) if args.branch_protection else None, args.branch_protection_error)
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "setup-error", "message": str(exc)}), file=sys.stderr); return 2
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2 if args.pretty else None)); return 0

if __name__ == "__main__": raise SystemExit(main())