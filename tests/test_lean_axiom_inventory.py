import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit-lean-axiom-inventory.py"
SPEC = importlib.util.spec_from_file_location("lean_axiom_inventory", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class LeanAxiomInventoryTests(unittest.TestCase):
    def test_inventory_requires_every_reported_declaration(self):
        source = """
#print axioms theoremA
#print axioms Namespace.theoremB
"""
        report = (
            "'Namespace.theoremA' does not depend on any axioms\n"
            "'Namespace.theoremB' does not depend on any axioms\n"
        )
        result = MODULE.audit(source, report)
        self.assertEqual(result["status"], "accepted", result["findings"])
        self.assertEqual(result["expectedCount"], 2)

    def test_missing_report_declaration_is_rejected(self):
        source = "#print axioms theoremA\n#print axioms theoremB\n"
        report = "'theoremA' does not depend on any axioms\n"
        result = MODULE.audit(source, report)
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(result["missingOrAmbiguous"][0]["declaration"], "theoremB")

    def test_duplicate_report_declaration_is_rejected(self):
        source = "#print axioms theoremA\n"
        report = (
            "'theoremA' does not depend on any axioms\n"
            "'theoremA' does not depend on any axioms\n"
        )
        result = MODULE.audit(source, report)
        self.assertIn("theoremA", result["duplicates"])

    def test_unrequested_report_declaration_is_rejected(self):
        source = "#print axioms theoremA\n"
        report = (
            "'theoremA' does not depend on any axioms\n"
            "'theoremExtra' does not depend on any axioms\n"
        )
        result = MODULE.audit(source, report)
        self.assertIn("theoremExtra", result["unexpected"])

    def test_no_inventory_or_no_report_fails_closed(self):
        empty_source = MODULE.audit("-- no directives\n", "'theoremA' does not depend on any axioms\n")
        empty_report = MODULE.audit("#print axioms theoremA\n", "Lean build completed\n")
        self.assertEqual(empty_source["status"], "rejected")
        self.assertEqual(empty_report["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
