import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit-assurance-justification.py"
SPEC = importlib.util.spec_from_file_location("assurance_justification", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)
FIXTURE = json.loads((ROOT / "formal/fixtures/assurance-justification-graph.example.json").read_text())


class AssuranceJustificationAuditTests(unittest.TestCase):
    def test_synthetic_mixed_chain_is_typed_and_does_not_promote_test_to_proof(self):
        report = MODULE.audit(FIXTURE)
        self.assertEqual(report["status"], "valid", report["findings"])
        self.assertEqual(report["claimStatuses"]["claim:model:001"], "supported-by-declared-evidence")
        self.assertEqual(report["claimStatuses"]["claim:implementation:001"], "supported-by-declared-evidence")
        self.assertEqual(report["claimStatuses"]["claim:conformance:001"], "unknown")
        self.assertTrue(any("not a truth claim" in item for item in report["limits"]))

    def test_empirical_test_cannot_support_model_property(self):
        graph = copy.deepcopy(FIXTURE)
        graph["links"][1]["claimId"] = "claim:model:001"
        report = MODULE.audit(graph)
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("method-not-admissible", codes)
        self.assertIn("method-claim-kind-mismatch", codes)
        self.assertIn("subject-revision-mismatch", codes)

    def test_exact_subject_revision_is_required(self):
        graph = copy.deepcopy(FIXTURE)
        graph["evidence"][0]["subject"]["revision"] = "different-model-revision"
        report = MODULE.audit(graph)
        self.assertIn("subject-revision-mismatch", {item["code"] for item in report["findings"]})

    def test_link_relation_must_match_evidence_outcome(self):
        graph = copy.deepcopy(FIXTURE)
        graph["links"][0]["relation"] = "refutes"
        report = MODULE.audit(graph)
        self.assertIn("result-relation-mismatch", {item["code"] for item in report["findings"]})

    def test_required_evidence_must_be_linked(self):
        graph = copy.deepcopy(FIXTURE)
        graph["links"] = graph["links"][:1]
        report = MODULE.audit(graph)
        self.assertIn("required-evidence-unlinked", {item["code"] for item in report["findings"]})
        self.assertEqual(report["claimStatuses"]["claim:implementation:001"], "unknown")

    def test_conflicting_support_and_refutation_remain_conflict(self):
        graph = copy.deepcopy(FIXTURE)
        refutation = copy.deepcopy(graph["evidence"][1])
        refutation["evidenceId"] = "evidence:test:002"
        refutation["result"] = "refutes"
        refutation["provenance"]["recordedAt"] = "2026-11-30T00:00:02Z"
        graph["evidence"].append(refutation)
        graph["links"].append({
            "relation": "refutes",
            "evidenceId": "evidence:test:002",
            "claimId": "claim:implementation:001",
            "rationale": "Synthetic counter-test contradicts the first observation."
        })
        report = MODULE.audit(graph)
        self.assertEqual(report["claimStatuses"]["claim:implementation:001"], "conflict")
        self.assertEqual(report["status"], "valid", report["findings"])

    def test_acceptance_method_is_not_admissible_for_technical_claim(self):
        graph = copy.deepcopy(FIXTURE)
        graph["evidence"][0]["methodClass"] = "acceptance"
        graph["claims"][0]["admissibleMethods"] = ["acceptance"]
        report = MODULE.audit(graph)
        self.assertIn("method-claim-kind-mismatch", {item["code"] for item in report["findings"]})


if __name__ == "__main__":
    unittest.main()
