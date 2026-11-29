"""Validate the candidate reference-status profile without adopting it."""
import copy
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs/schemas/reference-status-record-v1.schema.json"
EXAMPLES_PATH = ROOT / "docs/research/reference-status-examples-2026-11-29.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
EXAMPLES = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA, format_checker=jsonschema.FormatChecker())

VALIDATOR_SCRIPT = ROOT / "scripts/validate-reference-status-profile.py"
VALIDATOR_SPEC = importlib.util.spec_from_file_location("reference_status_validator", VALIDATOR_SCRIPT)
STATUS_MODULE = importlib.util.module_from_spec(VALIDATOR_SPEC)
assert VALIDATOR_SPEC.loader is not None
VALIDATOR_SPEC.loader.exec_module(STATUS_MODULE)


def base_record(status):
    return {
        "schemaVersion": 1,
        "referenceId": "R-999",
        "status": status,
        "statusRationale": "Synthetic test record only; not a catalogue assignment.",
        "exampleOnly": True,
        "recordedAt": "2026-11-29",
        "provenance": {
            "catalogueRevision": "a" * 40,
            "cataloguePath": "docs/references.md",
            "entryAnchor": "r-999",
            "recordedBy": "test fixture",
            "eventId": "test-event",
            "eventRevision": "1",
        },
        "history": [{
            "status": status,
            "eventId": "test-event",
            "eventRevision": "1",
            "recordedAt": "2026-11-29",
            "rationale": "Synthetic transition record.",
        }],
    }


class ReferenceStatusProfileTests(unittest.TestCase):
    def test_candidate_examples_validate_and_are_not_adopted(self):
        self.assertEqual(EXAMPLES["registryStatus"], "research-only; not adopted")
        self.assertEqual(EXAMPLES["registryVersion"], "0.1.0-candidate")
        self.assertTrue(all(record["exampleOnly"] for record in EXAMPLES["records"]))
        for record in EXAMPLES["records"]:
            with self.subTest(reference=record["referenceId"]):
                VALIDATOR.validate(record)
                self.assertEqual(record["history"][-1]["status"], record["status"])

    def test_registry_validator_accepts_candidate_example_subset(self):
        errors = STATUS_MODULE.audit_registry(ROOT, EXAMPLES_PATH, SCHEMA_PATH)
        self.assertEqual(errors, [])

    def test_registry_validator_rejects_duplicate_ids_and_stale_history(self):
        duplicate = copy.deepcopy(EXAMPLES)
        duplicate["records"].append(copy.deepcopy(duplicate["records"][0]))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "registry.json"
            path.write_text(json.dumps(duplicate), encoding="utf-8")
            errors = STATUS_MODULE.audit_registry(ROOT, path, SCHEMA_PATH)
        self.assertTrue(any("duplicate status record" in error for error in errors))

        stale = copy.deepcopy(EXAMPLES)
        stale["records"][0]["history"][-1]["status"] = "candidate"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "registry.json"
            path.write_text(json.dumps(stale), encoding="utf-8")
            errors = STATUS_MODULE.audit_registry(ROOT, path, SCHEMA_PATH)
        self.assertTrue(any("latest history item" in error for error in errors))

    def test_candidate_registry_cannot_mark_a_record_normative(self):
        candidate = copy.deepcopy(EXAMPLES)
        record = candidate["records"][0]
        record["exampleOnly"] = False
        record["status"] = "normative-for-commitment"
        record["commitment"] = {
            "decisionId": "decision:example",
            "commitmentId": "commitment:example",
            "scope": "synthetic",
            "sourceRevision": "revision",
            "effectiveEvent": "event:adopted",
        }
        record["history"][-1]["status"] = record["status"]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "registry.json"
            path.write_text(json.dumps(candidate), encoding="utf-8")
            errors = STATUS_MODULE.audit_registry(ROOT, path, SCHEMA_PATH)
        self.assertTrue(any("cannot be normative" in error for error in errors))

    def test_complete_mode_rejects_partial_example_registry(self):
        errors = STATUS_MODULE.audit_registry(ROOT, EXAMPLES_PATH, SCHEMA_PATH, require_complete=True)
        self.assertTrue(any("registry coverage mismatch" in error for error in errors))

    def test_example_reference_ids_exist_in_both_catalogues(self):
        en = (ROOT / "docs/references.md").read_text(encoding="utf-8")
        fr = (ROOT / "docs/references.fr.md").read_text(encoding="utf-8")
        en_ids = set(re.findall(r'<a id="r-([0-9]{2,3})"></a>', en))
        fr_ids = set(re.findall(r'<a id="r-([0-9]{2,3})"></a>', fr))
        self.assertEqual(en_ids, fr_ids)
        for record in EXAMPLES["records"]:
            number = record["referenceId"].split("-", 1)[1]
            self.assertIn(number, en_ids)

    def test_normative_status_requires_exact_adopted_commitment(self):
        record = base_record("normative-for-commitment")
        record["commitment"] = {
            "decisionId": "decision:example",
            "commitmentId": "commitment:example",
            "scope": "synthetic scope",
            "sourceRevision": "source-revision",
            "effectiveEvent": "event:adopted",
        }
        VALIDATOR.validate(record)
        record.pop("commitment")
        self.assertTrue(list(VALIDATOR.iter_errors(record)))

    def test_candidate_status_requires_context(self):
        record = base_record("candidate")
        record["candidateContext"] = "synthetic mapping proposal"
        VALIDATOR.validate(record)
        record.pop("candidateContext")
        self.assertTrue(list(VALIDATOR.iter_errors(record)))

    def test_rejected_status_requires_rejection_decision(self):
        record = base_record("rejected")
        record["rejectionDecisionId"] = "decision:reject-example"
        VALIDATOR.validate(record)
        record.pop("rejectionDecisionId")
        self.assertTrue(list(VALIDATOR.iter_errors(record)))

    def test_withdrawn_status_requires_retained_history_and_successors(self):
        record = base_record("historical-withdrawn")
        record["withdrawal"] = {
            "eventId": "event:withdraw",
            "previousStatus": "decision-informing",
            "successorReferenceIds": [],
            "preserveHistorical": True,
        }
        VALIDATOR.validate(record)
        record.pop("withdrawal")
        self.assertTrue(list(VALIDATOR.iter_errors(record)))



if __name__ == "__main__":
    unittest.main()
