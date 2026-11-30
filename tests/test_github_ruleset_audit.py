import importlib.util
import json
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit-github-ruleset.py"
SPEC = importlib.util.spec_from_file_location("github_ruleset_audit", SCRIPT)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def sample_ruleset():
    return {
        "id": 28251664,
        "name": "Protection Main",
        "source": "Martin-PB/govcheck",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {"type": "pull_request", "parameters": {
                "required_approving_review_count": 0,
                "require_code_owner_review": False,
                "require_last_push_approval": False,
                "require_extra_approval_for_unattributed_changes": True,
            }},
            {"type": "required_status_checks", "parameters": {
                "strict_required_status_checks_policy": False,
                "required_status_checks": [],
            }},
        ],
        "bypass_actors": [],
        "current_user_can_bypass": "never",
    }


class GitHubRulesetAuditTests(unittest.TestCase):
    def test_active_single_contributor_ruleset_is_reported_without_overclaim(self):
        report = AUDIT.audit_ruleset(sample_ruleset())
        self.assertEqual(report["finding_count"], 1)
        self.assertIn("required-status-checks-empty", {item["kind"] for item in report["findings"]})
        self.assertTrue(report["pull_request_required"])
        self.assertEqual(report["required_approving_review_count"], 0)
        self.assertIs(report["require_extra_approval_for_unattributed_changes"], True)
        self.assertEqual(report["required_status_checks"], [])
        self.assertEqual(report["required_check_liveness"], "not_applicable_no_required_status_checks")
        self.assertEqual(report["effective_govcheck_acceptance_gate"], "not-established")
        self.assertEqual(report["branch_protection_endpoint"], "not-inspected")
        self.assertIn("required-status-checks-empty", {item["kind"] for item in report["findings"]})

    def test_bypass_actor_is_a_finding(self):
        document = sample_ruleset()
        document["bypass_actors"] = [{"actor_id": 123, "actor_type": "Team", "bypass_mode": "always"}]
        report = AUDIT.audit_ruleset(document)
        self.assertIn("bypass-actors-configured", {item["kind"] for item in report["findings"]})

    def test_required_check_without_liveness_mapping_is_not_pass(self):
        document = sample_ruleset()
        document["rules"][-1]["parameters"]["required_status_checks"] = [
            {"context": "govcheck-check", "app_id": None}
        ]
        report = AUDIT.audit_ruleset(document)
        self.assertEqual(report["required_check_liveness"], "unverified_requires_trusted_source_and_path_mapping")
        self.assertIn("required-check-liveness-unverified", {item["kind"] for item in report["findings"]})

    def test_approval_requirement_can_be_checked_against_solo_policy(self):
        document = sample_ruleset()
        document["rules"][2]["parameters"]["required_approving_review_count"] = 1
        report = AUDIT.audit_ruleset(document)
        self.assertIn("approval-count-mismatch", {item["kind"] for item in report["findings"]})

    def test_extra_unattributed_change_approval_is_reported_separately(self):
        document = sample_ruleset()
        parameters = document["rules"][2]["parameters"]
        parameters["required_approving_review_count"] = 0
        parameters["require_extra_approval_for_unattributed_changes"] = True
        report = AUDIT.audit_ruleset(document)
        self.assertEqual(report["required_approving_review_count"], 0)
        self.assertIs(report["require_extra_approval_for_unattributed_changes"], True)
        self.assertEqual(report["effective_govcheck_acceptance_gate"], "not-established")


    def test_ruleset_scope_must_exclude_every_non_default_branch(self):
        document = sample_ruleset()
        document["conditions"]["ref_name"]["include"] = ["~DEFAULT_BRANCH", "refs/heads/release"]
        report = AUDIT.audit_ruleset(document)
        self.assertFalse(report["default_branch_scoped"])
        self.assertIn("default-branch-not-explicitly-protected", {item["kind"] for item in report["findings"]})

    def test_duplicate_rules_are_reported(self):
        document = sample_ruleset()
        document["rules"].append({"type": "pull_request", "parameters": {"required_approving_review_count": 0}})
        report = AUDIT.audit_ruleset(document)
        self.assertIn("duplicate-rule-types", {item["kind"] for item in report["findings"]})

    def test_required_checks_need_strict_freshness(self):
        document = sample_ruleset()
        document["rules"][-1]["parameters"]["required_status_checks"] = [
            {"context": "govcheck-check", "app_id": 15368}
        ]
        report = AUDIT.audit_ruleset(document)
        self.assertIn("required-check-liveness-unverified", {item["kind"] for item in report["findings"]})
        self.assertIn("required-status-check-freshness-not-strict", {item["kind"] for item in report["findings"]})

    def test_missing_required_status_check_array_is_malformed(self):
        document = sample_ruleset()
        del document["rules"][-1]["parameters"]["required_status_checks"]
        report = AUDIT.audit_ruleset(document)
        self.assertIn("required-status-checks-malformed", {item["kind"] for item in report["findings"]})

    def test_pull_request_rule_is_required(self):
        document = sample_ruleset()
        document["rules"] = [rule for rule in document["rules"] if rule["type"] != "pull_request"]
        report = AUDIT.audit_ruleset(document)
        self.assertIn("pull-request-not-required", {item["kind"] for item in report["findings"]})

    def test_fetch_uses_read_only_public_api_endpoint(self):
        captured = {}

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps(sample_ruleset()).encode("utf-8")

        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["headers"] = request.headers
            captured["timeout"] = timeout
            return Response()

        result = AUDIT.fetch_ruleset("Martin-PB/govcheck", 28251664, opener=opener)
        self.assertEqual(result["id"], 28251664)
        self.assertEqual(captured["url"], "https://api.github.com/repos/Martin-PB/govcheck/rulesets/28251664")
        self.assertEqual(captured["timeout"], 20)
        self.assertEqual(captured["headers"]["User-agent"], "GovCheck-read-only-ruleset-audit")


if __name__ == "__main__":
    unittest.main()
