import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit-github-acceptance-boundary.py"
SPEC = importlib.util.spec_from_file_location("audit_github_acceptance_boundary", SCRIPT)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)

class GitHubAcceptanceBoundaryAuditTests(unittest.TestCase):
    def setUp(self):
        self.repository = {"full_name": "Martin-PB/govcheck", "default_branch": "main"}
        self.rulesets = [{"id": 28251664, "name": "Protection Main", "target": "branch", "enforcement": "active",
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"},
                {"type": "pull_request", "parameters": {"required_approving_review_count": 0,
                    "require_code_owner_review": False, "require_extra_approval_for_unattributed_changes": True}},
                {"type": "required_status_checks", "parameters": {"required_status_checks": []}}], "bypass_actors": []}]

    def test_current_ruleset_does_not_require_independent_review_or_status_checks(self):
        report = AUDIT.build_report(self.repository, self.rulesets, branch_protection_error="403 Resource not accessible by integration")
        self.assertEqual(report["assessment"], "pull-requests-required-but-no-independent-review-or-required-checks")
        self.assertEqual(report["rulesetEvidence"]["requiredApprovingReviews"], 0)
        self.assertEqual(report["rulesetEvidence"]["requiredStatusChecks"], [])
        self.assertTrue(report["rulesetEvidence"]["extraApprovalForUnattributedChanges"])
        self.assertEqual(report["branchProtectionEvidence"]["inspection"], "unavailable")
        self.assertIsNone(report["branchProtectionEvidence"]["requiredApprovingReviews"])

    def test_current_user_bypass_capability_is_preserved_per_applicable_ruleset(self):
        second = dict(self.rulesets[0], id=28251665, name="Second")
        second["current_user_can_bypass"] = "pull_request"
        self.rulesets[0]["current_user_can_bypass"] = "never"
        report = AUDIT.build_report(self.repository, [self.rulesets[0], second])
        self.assertEqual(report["rulesetEvidence"]["currentUserBypassCapabilities"], [
            {"rulesetId": 28251664, "present": True, "value": "never"},
            {"rulesetId": 28251665, "present": True, "value": "pull_request"},
        ])

    def test_missing_current_user_bypass_capability_is_not_inferred(self):
        report = AUDIT.build_report(self.repository, self.rulesets)
        self.assertEqual(report["rulesetEvidence"]["currentUserBypassCapabilities"], [
            {"rulesetId": 28251664, "present": False, "value": None},
        ])

    def test_missing_branch_protection_snapshot_remains_unknown(self):
        report = AUDIT.build_report(self.repository, self.rulesets)
        self.assertEqual(report["branchProtectionEvidence"]["inspection"], "not-supplied")
        self.assertIsNone(report["branchProtectionEvidence"]["requiredStatusChecks"])

    def test_separately_supplied_branch_protection_controls_are_combined(self):
        protection = {"required_pull_request_reviews": {"required_approving_review_count": 1, "require_code_owner_reviews": True},
            "required_status_checks": {"contexts": ["GovCheck / test", "GovCheck / test"]}}
        report = AUDIT.build_report(self.repository, self.rulesets, protection)
        self.assertEqual(report["combinedObservedControls"]["minimumApprovingReviewsObserved"], 1)
        self.assertTrue(report["combinedObservedControls"]["codeOwnerReviewRequiredObserved"])
        self.assertEqual(report["combinedObservedControls"]["requiredStatusChecksObserved"], ["GovCheck / test"])

    def test_inactive_or_nonmatching_rulesets_do_not_apply(self):
        inactive = dict(self.rulesets[0], enforcement="disabled")
        other = dict(self.rulesets[0]); other["conditions"] = {"ref_name": {"include": ["release/*"], "exclude": []}}
        report = AUDIT.build_report(self.repository, [inactive, other])
        self.assertEqual(report["assessment"], "unknown-no-applicable-active-ruleset")
        self.assertEqual(report["applicableActiveRulesets"], [])

    def test_explicit_required_check_and_review_are_reported(self):
        configured = dict(self.rulesets[0]); configured["rules"] = [
            {"type": "pull_request", "parameters": {"required_approving_review_count": 1}},
            {"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "GovCheck / authenticated receipt"}]}}]
        report = AUDIT.build_report(self.repository, [configured])
        self.assertEqual(report["assessment"], "required-controls-observed-policy-not-fully-assessed")
        self.assertEqual(report["rulesetEvidence"]["requiredApprovingReviews"], 1)
        self.assertEqual(report["rulesetEvidence"]["requiredStatusChecks"], ["GovCheck / authenticated receipt"])

    def test_null_branch_protection_contexts_are_an_empty_observed_list(self):
        protection = {"required_status_checks": {"contexts": None}}
        report = AUDIT.build_report(self.repository, self.rulesets, protection)
        self.assertEqual(report["branchProtectionEvidence"]["requiredStatusChecks"], [])

    def test_checks_without_approval_do_not_claim_independent_review(self):
        configured = dict(self.rulesets[0])
        configured["rules"] = [
            {"type": "pull_request", "parameters": {"required_approving_review_count": 0}},
            {"type": "required_status_checks", "parameters": {
                "required_status_checks": [{"context": "GovCheck / test"}]}}
        ]
        report = AUDIT.build_report(self.repository, [configured])
        self.assertEqual(report["assessment"], "required-status-checks-observed-independent-review-not-required")

    def test_missing_approval_parameter_is_not_misreported_as_zero(self):
        configured = dict(self.rulesets[0])
        configured["rules"] = [{"type": "pull_request", "parameters": {}}]
        report = AUDIT.build_report(self.repository, [configured])
        self.assertIsNone(report["rulesetEvidence"]["requiredApprovingReviews"])
        self.assertEqual(report["assessment"], "approval-requirement-unknown")

    def test_cli_reads_snapshots_and_emits_machine_readable_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository_path = root / "repository.json"
            rulesets_path = root / "rulesets.json"
            repository_path.write_text(json.dumps(self.repository), encoding="utf-8")
            rulesets_path.write_text(json.dumps(self.rulesets), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--repository", str(repository_path),
                 "--rulesets", str(rulesets_path), "--branch-protection-error", "403", "--pretty"],
                check=False, capture_output=True, text=True,
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(json.loads(completed.stdout)["assessment"],
                         "pull-requests-required-but-no-independent-review-or-required-checks")

    def test_invalid_snapshot_shapes_fail_closed(self):
        with self.assertRaises(ValueError): AUDIT.build_report(self.repository, {"not": "an array"})

if __name__ == "__main__": unittest.main()