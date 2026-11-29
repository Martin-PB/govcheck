"""Tests for source- and byte-bound TLC report manifests."""
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "tlc-report-manifest.py"
SPEC = importlib.util.spec_from_file_location("tlc_report_manifest", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class TlcReportManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        self.report_dir = self.repo / "reports"
        self.report_dir.mkdir()
        (self.repo / ".github/workflows").mkdir(parents=True)
        (self.repo / "formal/tla").mkdir(parents=True)
        self.model = self.repo / "formal/tla/Sample.tla"
        self.config = self.repo / "formal/tla/Sample.cfg"
        self.caller = self.repo / ".github/workflows/sample.yml"
        self.reusable = self.repo / ".github/workflows/tla-model-reusable.yml"
        self.model.write_text("---- MODULE Sample ----\n====\n", encoding="utf-8")
        self.config.write_text("SPECIFICATION Spec\n", encoding="utf-8")
        self.caller.write_text("name: sample\n", encoding="utf-8")
        self.reusable.write_text("name: reusable\n", encoding="utf-8")
        (self.report_dir / "sany-Sample.txt").write_text("SANY parsed\n", encoding="utf-8")
        (self.report_dir / "tlc-Sample-Sample.txt").write_text("Model checking completed\n", encoding="utf-8")
        (self.report_dir / "tla2tools.sha256").write_text("abc  tla2tools.jar\n", encoding="utf-8")
        self.run_git("init", "-q")
        self.run_git("config", "user.email", "test@example.invalid")
        self.run_git("config", "user.name", "Test")
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "fixture baseline")
        self.manifest_path = self.report_dir / "tlc-report-manifest.json"
        self.manifest = MODULE.create_manifest(
            self.repo, self.report_dir, "Sample", "Sample.cfg",
            "Martin-PB/govcheck/.github/workflows/sample.yml@refs/pull/1/merge",
            "workflow-sha-fixture", "123", "1", "pull_request",
            self.run_git("rev-parse", "HEAD"), "head-fixture", "base-fixture",
        )
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def test_exact_revision_and_report_bytes_validate(self):
        self.assertEqual(MODULE.validate_manifest(self.repo, self.manifest_path), [])

    def test_stale_report_bytes_are_rejected(self):
        report = self.report_dir / "tlc-Sample-Sample.txt"
        report.write_text("replayed report from another model\n", encoding="utf-8")
        errors = MODULE.validate_manifest(self.repo, self.manifest_path)
        self.assertTrue(any("Report bytes changed" in error for error in errors))

    def test_uncommitted_source_change_is_rejected(self):
        self.model.write_text("---- MODULE Sample ----\nNewConstant == TRUE\n====\n", encoding="utf-8")
        errors = MODULE.validate_manifest(self.repo, self.manifest_path)
        self.assertTrue(any("working tree is not clean" in error for error in errors))

    def test_changed_model_configuration_or_workflow_commit_is_rejected(self):
        for path in (self.model, self.config, self.caller, self.reusable):
            with self.subTest(path=path.name):
                original = path.read_text(encoding="utf-8")
                path.write_text(original + "# changed after report\n", encoding="utf-8")
                self.run_git("add", ".")
                self.run_git("commit", "-qm", "tamper source after report")
                errors = MODULE.validate_manifest(self.repo, self.manifest_path)
                self.assertTrue(errors, f"accepted stale report after {path}")
                # Return to the original source revision before testing the next path.
                self.run_git("reset", "--hard", self.manifest["run"]["checkoutSha"])

    def test_manifest_declares_unsigned_trust_boundary(self):
        self.assertEqual(self.manifest["evidenceStatus"], "unsigned-source-and-byte-binding")
        self.assertIn("not signed", self.manifest["trustLimit"])
        self.assertEqual(self.manifest["run"]["prHeadSha"], "head-fixture")
        self.assertEqual(self.manifest["run"]["prBaseSha"], "base-fixture")


if __name__ == "__main__":
    unittest.main()
