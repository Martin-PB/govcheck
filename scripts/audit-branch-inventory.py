#!/usr/bin/env python3
"""Read-only inventory of GitHub branch refs and their pull-request associations."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def flatten_pages(value: Any) -> list[dict]:
    if not isinstance(value, list):
        raise ValueError("snapshot must be a JSON array")
    result: list[dict] = []
    for item in value:
        if isinstance(item, list):
            result.extend(x for x in item if isinstance(x, dict))
        elif isinstance(item, dict):
            result.append(item)
        else:
            raise ValueError("snapshot page entries must be objects or arrays of objects")
    return result


def build_inventory(branches_snapshot: Any, pulls_snapshot: Any, default_branch: str = "main") -> dict[str, Any]:
    branches = flatten_pages(branches_snapshot)
    pulls = flatten_pages(pulls_snapshot)
    by_head: dict[str, list[dict]] = {}
    for pr in pulls:
        head = pr.get("head")
        ref = head.get("ref") if isinstance(head, dict) else None
        if not isinstance(ref, str) or not ref:
            continue
        by_head.setdefault(ref, []).append(pr)

    records = []
    for branch in branches:
        name = branch.get("name")
        commit = branch.get("commit")
        sha = commit.get("sha") if isinstance(commit, dict) else None
        if not isinstance(name, str) or not name or not isinstance(sha, str) or not sha:
            continue
        prs = by_head.get(name, [])
        open_prs = sorted(int(p["number"]) for p in prs if p.get("state") == "open" and isinstance(p.get("number"), int))
        merged = [p for p in prs if p.get("merged_at") and isinstance(p.get("number"), int)]
        merged_prs = sorted(int(p["number"]) for p in merged)
        merged_head_matches = sorted(
            int(p["number"])
            for p in merged
            if isinstance(p.get("head"), dict) and p["head"].get("sha") == sha
        )
        merged_head_mismatches = sorted(set(merged_prs) - set(merged_head_matches))
        closed_unmerged = sorted(int(p["number"]) for p in prs if p.get("state") == "closed" and not p.get("merged_at") and isinstance(p.get("number"), int))
        if name == default_branch:
            status = "default-branch"
            disposition = "retain"
        elif open_prs:
            status = "open-pr-head"
            disposition = "retain"
        elif merged_prs and closed_unmerged:
            status = "mixed-pr-history"
            disposition = "retain-pending-diff-review"
        elif merged_prs and merged_head_matches:
            status = "merged-pr-head"
            disposition = "cleanup-candidate-pending-owner-approval"
        elif merged_prs:
            status = "merged-pr-branch-advanced"
            disposition = "retain-pending-diff-review"
        elif closed_unmerged:
            status = "closed-unmerged-pr-head"
            disposition = "retain-pending-diff-review"
        else:
            status = "unassociated"
            disposition = "manual-review"
        records.append({
            "branch": name,
            "headSha": sha,
            "status": status,
            "disposition": disposition,
            "openPullRequests": open_prs,
            "mergedPullRequests": merged_prs,
            "mergedHeadMatches": merged_head_matches,
            "mergedHeadMismatches": merged_head_mismatches,
            "closedUnmergedPullRequests": closed_unmerged,
            "deletionPerformed": False,
            "deletionAllowedByThisAudit": False,
        })
    records.sort(key=lambda item: item["branch"])
    counts: dict[str, int] = {}
    for item in records:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {
        "format": "govcheck.branch-inventory/v1",
        "defaultBranch": default_branch,
        "branchCount": len(records),
        "pullRequestSnapshotCount": len(pulls),
        "openPullRequestCount": sum(1 for p in pulls if p.get("state") == "open"),
        "counts": counts,
        "branches": records,
        "limitations": [
            "This is a read-only association inventory, not a deletion command.",
            "A merged pull request does not prove that the branch has no unique commits or external references.",
            "Unassociated branches require ancestry/tree comparison and owner review.",
            "The snapshot does not inspect protection/rulesets or hidden refs."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branches", type=Path, required=True, help="GitHub API branches snapshot (JSON)")
    parser.add_argument("--pulls", type=Path, required=True, help="GitHub API pull-request snapshot (JSON)")
    parser.add_argument("--default-branch", default="main")
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()
    try:
        branches = json.loads(args.branches.read_text(encoding="utf-8"))
        pulls = json.loads(args.pulls.read_text(encoding="utf-8"))
        report = build_inventory(branches, pulls, args.default_branch)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"status": "setup-error", "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2 if args.pretty else None, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
