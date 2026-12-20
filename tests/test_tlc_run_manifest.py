import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from argparse import Namespace
from jsonschema import Draft202012Validator

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "tlc-run-manifest.py"
SPEC = importlib.util.spec_from_file_location("tlc_run_manifest", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class TlcRunManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        files = {
            "formal/tla/Example.tla": "---- MODULE Example ----\n====\n",
            "formal/tla/Example.cfg": "SPECIFICATION Spec\nCHECK_DEADLOCK FALSE\nINVARIANTS\n  TypeOK\n  Safety\nPROPERTIES\n  EventuallyDone\n",
            ".github/workflows/tla-model-reusable.yml": "name: reusable\n",
            ".github/workflows/example.yml": "name: caller\n",
            "sany-Example.txt": "SANY2.1: SANY finished.\n",
            "tlc-Example-Example.txt": "Model checking completed. No error has been found.\n12844 states generated, 5858 distinct states found, 0 states left on queue.\nThe depth of the complete state graph search is 6.\n",
            "tla2tools.sha256": "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88  tla2tools.jar\n",
        }
        for name, content in files.items():
            path = self.root / name; path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self.git("init", "-q"); self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Manifest test"); self.git("add", "."); self.git("commit", "-qm", "fixture")
        self.args = Namespace(model="Example", config="Example.cfg",
            workflow_ref="owner/repo/.github/workflows/example.yml@refs/pull/1/merge",
            event_path=None, run_id="123", run_attempt="2", event_name="pull_request",
            workflow_sha="deadbeef", java_version="17.0.12", sany_outcome="success", tlc_outcome="success")
        self.manifest = MODULE.build_manifest(self.root, self.args)

    def tearDown(self): self.temp.cleanup()
    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True).stdout.strip()
    def commit_change(self, path, content):
        (self.root / path).write_text(content, encoding="utf-8"); self.git("add", path); self.git("commit", "-qm", "change " + path)

    def test_manifest_binds_run_sources_and_parsed_result(self):
        self.assertEqual(self.manifest["format"], "govcheck.tlc-run-manifest/v2")
        self.assertEqual(self.manifest["run"]["id"], "123")
        self.assertEqual(self.manifest["run"]["attempt"], "2")
        self.assertEqual(self.manifest["invocation"]["tla2toolsVersion"], "1.7.4")
        self.assertEqual(self.manifest["invocation"]["sanyVersion"], "2.1")
        self.assertEqual(self.manifest["invocation"]["tlcVersion"], "2.19")
        self.assertEqual(self.manifest["invocation"]["javaVersion"], "17.0.12")
        self.assertIn("callerWorkflow", self.manifest["sources"])
        self.assertTrue(all(x["present"] for x in self.manifest["reports"]))
        result = self.manifest["modelChecking"]
        self.assertEqual(result["conclusion"], "no-counterexample")
        self.assertEqual((result["statesGenerated"], result["distinctStates"], result["statesRemaining"], result["graphDepth"]), (12844, 5858, 0, 6))
        self.assertEqual(result["configuredInvariants"], ["Safety", "TypeOK"])
        self.assertEqual(result["configuredTemporalProperties"], ["EventuallyDone"])
        self.assertEqual(MODULE.verify_manifest(self.root, self.manifest), [])

    def test_rejects_stale_model_revision(self):
        self.commit_change("formal/tla/Example.tla", "---- MODULE Example ----\n\\* changed\n====\n")
        self.assertTrue(any("model" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_stale_transitive_tla_source_tree(self):
        self.commit_change("formal/tla/OtherModule.tla", "---- MODULE OtherModule ----\n====\n")
        self.assertTrue(any("formalTlaTree" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_stale_configuration_revision(self):
        self.commit_change("formal/tla/Example.cfg", "SPECIFICATION Other\n")
        self.assertTrue(any("configuration" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_stale_reusable_workflow_revision(self):
        self.commit_change(".github/workflows/tla-model-reusable.yml", "name: changed\n")
        self.assertTrue(any("reusableWorkflow" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_stale_caller_workflow_revision(self):
        self.commit_change(".github/workflows/example.yml", "name: changed caller\n")
        self.assertTrue(any("callerWorkflow" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_replayed_or_modified_report(self):
        (self.root / "tlc-Example-Example.txt").write_text("replayed report\n", encoding="utf-8")
        self.assertTrue(any("digest or size" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_missing_report(self):
        (self.root / "sany-Example.txt").unlink()
        self.assertTrue(any("presence differs" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_path_traversal(self):
        bad = json.loads(json.dumps(self.manifest)); bad["reports"][0]["path"] = "../outside.txt"
        self.assertTrue(any("escapes repository" in x for x in MODULE.verify_manifest(self.root, bad)))
    def test_rejects_uncommitted_model_edit(self):
        (self.root / "formal/tla/Example.tla").write_text("edited\n", encoding="utf-8")
        self.assertTrue(any("working tree is not clean" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_untracked_tla_module(self):
        (self.root / "formal/tla/Untracked.tla").write_text("---- MODULE Untracked ----\n====\n", encoding="utf-8")
        self.assertTrue(any("untracked TLA source" in x for x in MODULE.verify_manifest(self.root, self.manifest)))
    def test_rejects_missing_report_record(self):
        bad = json.loads(json.dumps(self.manifest)); bad["reports"] = bad["reports"][:-1]
        self.assertTrue(any("required SANY/TLC/tool-checksum set" in x for x in MODULE.verify_manifest(self.root, bad)))
    def test_rejects_inconsistent_manifest_summary(self):
        bad = json.loads(json.dumps(self.manifest)); bad["modelChecking"]["statesGenerated"] += 1
        self.assertTrue(any("summary differs" in x for x in MODULE.verify_manifest(self.root, bad)))
    def test_success_without_complete_tlc_output_is_not_no_counterexample(self):
        parsed = MODULE.parse_tlc_output("Model checking completed. No error has been found.\n", {"invariants": [], "temporalProperties": []}, "success")
        self.assertEqual(parsed["conclusion"], "incomplete-or-unparsed")
        self.assertFalse(parsed["metricsParsed"])
    def test_counterexample_is_distinguished_from_tool_failure(self):
        parsed = MODULE.parse_tlc_output("Error: Invariant Safety is violated.\n", {"invariants": ["Safety"], "temporalProperties": []}, "success")
        self.assertEqual(parsed["conclusion"], "counterexample")
        self.assertEqual(parsed["reportedViolations"], ["Safety"])
    def test_failed_runner_is_not_a_counterexample(self):
        parsed = MODULE.parse_tlc_output("", {"invariants": [], "temporalProperties": []}, "failure")
        self.assertEqual(parsed["conclusion"], "failed-or-cancelled")
    def test_config_parser_captures_singular_and_plural_directives(self):
        self.assertEqual(MODULE.configured_checks("INVARIANT Safe\nPROPERTY Live\nINVARIANTS\n  TypeOK\nPROPERTIES\n  Progress\n"), {"invariants": ["Safe", "TypeOK"], "temporalProperties": ["Live", "Progress"]})
    def test_manifest_conforms_to_published_schema(self):
        schema_path = SCRIPT.parents[1] / "formal" / "schemas" / "tlc-run-manifest-v2.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema).validate(self.manifest)

    def test_unsigned_boundary_is_explicit(self):
        self.assertEqual(self.manifest["trust"], "unsigned-integrity-record-not-an-authenticated-attestation")


if __name__ == "__main__": unittest.main()
