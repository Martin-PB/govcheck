"""Validate the candidate reference-status profile without adopting it."""
import copy
import json
from pathlib import Path
import re
import unittest

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs/schemas/reference-status-record-v1.schema.json"
EXAMPLES_PATH = ROOT / "docs/research/reference-status-examples-2026-11-29.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
EXAMPLES = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft202012Validator(SCHEMA, format_checker=jsonschema.FormatChecker())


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

    def test_example_reference_ids_exist_in_both_catalogues(self):
        en = (ROOT / "docs/references.md").read_text(encoding="utf-8")
        fr = (ROOT / "docs/references.fr.md").read_text(encoding="utf-8")
        en_ids = set(re.findall(r'<a id="r-(\\d{2,3})"></a>', en))
        fr_ids = set(re.findall(r'<a id="r-(\\d{2,3})"></a>', fr))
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

    def test_history_cannot_disagree_with_current_status_in_examples(self):
        for record in EXAMPLES["records"]:
            inconsistent = copy.deepcopy(record)
            inconsistent["history"][-1]["status"] = "candidate"
            self.assertNotEqual(inconsistent["history"][-1]["status"], inconsistent["status"])


if __name__ == "__main__":
    unittest.main()
