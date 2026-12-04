#!/usr/bin/env python3
"""Tests for the bootstrap inspect/plan/apply/rollback contract (govcheck/bootstrap.py)."""
from __future__ import annotations

import importlib.util
import io
import json
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("govcheck_bootstrap", ROOT / "govcheck" / "bootstrap.py")
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)

ALL = list(bootstrap.DEFAULT_CAPABILITIES)


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name) / "repo"

    def test_package_identity_is_stable(self):
        self.assertEqual(bootstrap.package_digest(), bootstrap.package_digest())
        self.assertTrue(bootstrap.package_version())
        files = bootstrap.package_files()
        self.assertIn("check.py", files)
        self.assertIn("attestation.py", files)
        self.assertIn("journal.py", files)
        self.assertNotIn("bootstrap.py", files)

    def test_inspect_does_not_mutate_missing_target(self):
        rep = bootstrap.inspect_target(self.target)
        self.assertFalse(self.target.exists())
        self.assertFalse(rep["exists"])
        self.assertTrue(rep["empty"])
        self.assertEqual(rep["conflicts"], [])
        self.assertIsNone(rep["marker"])

    def test_plan_is_deterministic_and_side_effect_free(self):
        p1 = bootstrap.build_plan(self.target, ALL)
        p2 = bootstrap.build_plan(self.target, ALL)
        self.assertEqual(json.dumps(p1), json.dumps(p2))
        self.assertFalse(self.target.exists())
        self.assertGreater(len(p1["actions"]), 5)
        self.assertTrue(all(a["action"] == "create" for a in p1["actions"]))

    def test_apply_then_idempotent(self):
        r1, code = bootstrap.apply_plan(self.target, ALL)
        self.assertEqual(code, 0)
        self.assertGreater(r1["created_count"], 5)
        self.assertTrue((self.target / "check.py").is_file())
        self.assertTrue((self.target / bootstrap.MARKER_NAME).is_file())
        r2, code2 = bootstrap.apply_plan(self.target, ALL)
        self.assertEqual(code2, 0)
        self.assertEqual(r2["created_count"], 0)
        self.assertEqual(r2["already_present"], r1["created_count"])
        self.assertEqual(r2["conflicts_preserved"], [])

    def test_apply_refuses_symlink_target_root(self):
        real_target = Path(self.tmp.name) / "real-target"
        real_target.mkdir()
        self.target.symlink_to(real_target, target_is_directory=True)
        result, code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(code, 2)
        self.assertIn("symlink", result["error"])
        self.assertFalse((real_target / "check.py").exists())

    def test_apply_marks_symlinked_parent_as_conflict_without_writing_through_it(self):
        self.target.mkdir()
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        (self.target / "docs").symlink_to(outside, target_is_directory=True)
        plan = bootstrap.build_plan(self.target, ["docs"])
        self.assertTrue(plan["actions"])
        self.assertTrue(all(a["action"] == "conflict" for a in plan["actions"]))
        self.assertTrue(all("symlink" in a.get("reason", "") for a in plan["actions"]))
        result, code = bootstrap.apply_plan(self.target, ["docs"])
        self.assertEqual(code, 0)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertTrue((self.target / bootstrap.MARKER_NAME).is_file())

    def test_apply_refuses_symlinked_marker(self):
        self.target.mkdir()
        outside_marker = Path(self.tmp.name) / "outside-marker.json"
        outside_marker.write_text("keep" + chr(10), encoding="utf-8")
        (self.target / bootstrap.MARKER_NAME).symlink_to(outside_marker)
        result, code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(code, 2)
        self.assertIn("marker is a symlink", result["error"])
        self.assertEqual(outside_marker.read_text(encoding="utf-8"), "keep" + chr(10))
        self.assertFalse((self.target / "check.py").exists())

    def test_rollback_rejects_path_traversal_in_marker(self):
        self.target.mkdir()
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("keep" + chr(10), encoding="utf-8")
        marker = {
            "tool": bootstrap.TOOL,
            "installed": [{"path": "../outside.txt", "sha256": bootstrap.sha256_file(outside)}],
        }
        (self.target / bootstrap.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")
        result, code = bootstrap.rollback_target(self.target)
        self.assertEqual(code, 1)
        self.assertIn("unsafe path", result["error"])
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep" + chr(10))
        self.assertTrue((self.target / bootstrap.MARKER_NAME).is_file())

    def test_rollback_refuses_symlinked_parent(self):
        self.target.mkdir()
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        victim = outside / "victim.txt"
        victim.write_text("keep" + chr(10), encoding="utf-8")
        (self.target / "docs").symlink_to(outside, target_is_directory=True)
        marker = {
            "tool": bootstrap.TOOL,
            "installed": [{"path": "docs/victim.txt", "sha256": bootstrap.sha256_file(victim)}],
        }
        (self.target / bootstrap.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")
        result, code = bootstrap.rollback_target(self.target)
        self.assertEqual(code, 1)
        self.assertIn("symlink", result["error"])
        self.assertEqual(victim.read_text(encoding="utf-8"), "keep" + chr(10))
        self.assertTrue((self.target / bootstrap.MARKER_NAME).is_file())

    def test_rollback_refuses_symlinked_marker(self):
        self.target.mkdir()
        outside_marker = Path(self.tmp.name) / "outside-marker.json"
        outside_marker.write_text(json.dumps({"tool": bootstrap.TOOL, "installed": []}), encoding="utf-8")
        (self.target / bootstrap.MARKER_NAME).symlink_to(outside_marker)
        result, code = bootstrap.rollback_target(self.target)
        self.assertEqual(code, 1)
        self.assertIn("invalid", result["error"])
        self.assertTrue((self.target / bootstrap.MARKER_NAME).is_symlink())
        self.assertEqual(json.loads(outside_marker.read_text(encoding="utf-8"))["installed"], [])

    def test_legacy_init_refuses_symlink_target_root(self):
        real_target = Path(self.tmp.name) / "real-target"
        real_target.mkdir()
        self.target.symlink_to(real_target, target_is_directory=True)
        with redirect_stdout(io.StringIO()):
            code = bootstrap.main([str(self.target)])
        self.assertEqual(code, 1)
        self.assertEqual(list(real_target.iterdir()), [])

    def test_apply_does_not_claim_preexisting_identical_files_as_owned(self):
        self.target.mkdir()
        existing = self.target / "check.py"
        existing.write_bytes((bootstrap.PACKAGE_ROOT / "check.py").read_bytes())
        result, code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(code, 0)
        marker = json.loads((self.target / bootstrap.MARKER_NAME).read_text(encoding="utf-8"))
        self.assertEqual(marker["installed"], [])
        rollback, rollback_code = bootstrap.rollback_target(self.target)
        self.assertEqual(rollback_code, 0)
        self.assertEqual(rollback["removed"], [])
        self.assertTrue(existing.is_file())

    def test_apply_accumulates_owned_files_across_capability_updates(self):
        first, first_code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(first_code, 0)
        second, second_code = bootstrap.apply_plan(self.target, ["journal"])
        self.assertEqual(second_code, 0)
        marker = json.loads((self.target / bootstrap.MARKER_NAME).read_text(encoding="utf-8"))
        installed_paths = {entry["path"] for entry in marker["installed"]}
        self.assertEqual(
            installed_paths,
            {
                "check.py",
                "journal.py",
                "formal/schemas/journal-event-v1.schema.json",
                "formal/schemas/journal-receipt-v1.schema.json",
            },
        )
        self.assertEqual(set(marker["capabilities"]), {"check", "journal"})
        rollback, rollback_code = bootstrap.rollback_target(self.target)
        self.assertEqual(rollback_code, 0)
        self.assertEqual(set(rollback["removed"]), installed_paths)
        self.assertFalse((self.target / "check.py").exists())
        self.assertFalse((self.target / "journal.py").exists())

    def test_apply_refuses_existing_marker_with_unsafe_record(self):
        self.target.mkdir()
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("keep" + chr(10), encoding="utf-8")
        marker_path = self.target / bootstrap.MARKER_NAME
        marker = {
            "tool": bootstrap.TOOL,
            "capabilities": ["check"],
            "installed": [{"path": "../outside.txt", "sha256": bootstrap.sha256_file(outside)}],
        }
        original = json.dumps(marker)
        marker_path.write_text(original, encoding="utf-8")
        result, code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(code, 2)
        self.assertIn("unsafe path", result["error"])
        self.assertEqual(marker_path.read_text(encoding="utf-8"), original)
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep" + chr(10))
        self.assertFalse((self.target / "check.py").exists())

    def test_cli_apply_refuses_symlink_target_root(self):
        real_target = Path(self.tmp.name) / "real-target"
        real_target.mkdir()
        self.target.symlink_to(real_target, target_is_directory=True)
        with redirect_stdout(io.StringIO()):
            code = bootstrap.main(["apply", str(self.target), "--capabilities", "check"])
        self.assertEqual(code, 2)
        self.assertFalse((real_target / "check.py").exists())

    def _fake_package(self, version, body):
        root = Path(self.tmp.name) / "fake-package"
        root.mkdir(exist_ok=True)
        (root / "check.py").write_text(
            'VERSION = "' + version + '"' + chr(10) + 'PAYLOAD = "' + body + '"' + chr(10),
            encoding="utf-8",
        )
        return root

    def test_upgrade_updates_only_unchanged_owned_files(self):
        source = self._fake_package("1.0", "old")
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            first, first_code = bootstrap.apply_plan(self.target, ["check"])
            self.assertEqual(first_code, 0)
            (source / "check.py").write_text('VERSION = "2.0"' + chr(10) + 'PAYLOAD = "new"' + chr(10), encoding="utf-8")
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            self.assertEqual([a["action"] for a in plan["actions"]], ["update"])
            plan_path = Path(self.tmp.name) / "upgrade-plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"], str(plan_path))
            self.assertEqual(code, 0)
            self.assertEqual(result["updated"], ["check.py"])
            self.assertIn('VERSION = "2.0"', (self.target / "check.py").read_text(encoding="utf-8"))
            marker = json.loads((self.target / bootstrap.MARKER_NAME).read_text(encoding="utf-8"))
            self.assertEqual(marker["installed"][0]["sha256"], bootstrap.sha256_file(self.target / "check.py"))

    def test_upgrade_preserves_modified_owned_file_as_conflict(self):
        source = self._fake_package("1.0", "old")
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            _, first_code = bootstrap.apply_plan(self.target, ["check"])
            self.assertEqual(first_code, 0)
            (self.target / "check.py").write_text("user edit" + chr(10), encoding="utf-8")
            (source / "check.py").write_text('VERSION = "2.0"' + chr(10) + 'PAYLOAD = "new"' + chr(10), encoding="utf-8")
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            self.assertEqual([a["action"] for a in plan["actions"]], ["conflict"])
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"])
            self.assertEqual(code, 0)
            self.assertEqual(result["conflicts_preserved"], ["check.py"])
            self.assertEqual((self.target / "check.py").read_text(encoding="utf-8"), "user edit" + chr(10))
            rollback, rollback_code = bootstrap.rollback_target(self.target)
            self.assertEqual(rollback_code, 0)
            self.assertEqual(rollback["removed"], [])
            self.assertEqual((self.target / "check.py").read_text(encoding="utf-8"), "user edit" + chr(10))

    def test_upgrade_does_not_claim_preexisting_identical_unowned_file(self):
        source = self._fake_package("1.0", "same")
        self.target.mkdir()
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            (self.target / "check.py").write_bytes((source / "check.py").read_bytes())
            marker = {
                "tool": bootstrap.TOOL,
                "package_version": "0.9",
                "package_digest": "0" * 64,
                "capabilities": ["journal"],
                "installed": [],
            }
            (self.target / bootstrap.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            self.assertEqual([a["action"] for a in plan["actions"]], ["identical"])
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"])
            self.assertEqual(code, 0)
            updated_marker = json.loads((self.target / bootstrap.MARKER_NAME).read_text(encoding="utf-8"))
            self.assertEqual(updated_marker["installed"], [])
            rollback, rollback_code = bootstrap.rollback_target(self.target)
            self.assertEqual(rollback_code, 0)
            self.assertTrue((self.target / "check.py").is_file())

    def test_upgrade_preserves_preexisting_unowned_conflicting_file(self):
        source = self._fake_package("1.0", "package")
        self.target.mkdir()
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            (self.target / "check.py").write_text("user-owned" + chr(10), encoding="utf-8")
            marker = {
                "tool": bootstrap.TOOL,
                "package_version": "0.9",
                "package_digest": "0" * 64,
                "capabilities": ["journal"],
                "installed": [],
            }
            (self.target / bootstrap.MARKER_NAME).write_text(json.dumps(marker), encoding="utf-8")
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            self.assertEqual([a["action"] for a in plan["actions"]], ["conflict"])
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"])
            self.assertEqual(code, 0)
            self.assertEqual(result["conflicts_preserved"], ["check.py"])
            self.assertEqual((self.target / "check.py").read_text(encoding="utf-8"), "user-owned" + chr(10))
            updated_marker = json.loads((self.target / bootstrap.MARKER_NAME).read_text(encoding="utf-8"))
            self.assertEqual(updated_marker["installed"], [])

    def test_upgrade_requires_a_valid_existing_marker(self):
        source = self._fake_package("1.0", "body")
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            self.assertIn("error", plan)
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"])
            self.assertEqual(code, 2)
            self.assertIn("marker", result["error"])

    def test_upgrade_rejects_stale_marker_bound_plan(self):
        source = self._fake_package("1.0", "old")
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            _, first_code = bootstrap.apply_plan(self.target, ["check"])
            self.assertEqual(first_code, 0)
            plan = bootstrap.build_upgrade_plan(self.target, ["check"])
            plan_path = Path(self.tmp.name) / "upgrade-plan.json"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            marker_path = self.target / bootstrap.MARKER_NAME
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["capabilities"] = ["check", "journal"]
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            result, code = bootstrap.apply_upgrade_plan(self.target, ["check"], str(plan_path))
            self.assertEqual(code, 2)
            self.assertIn("stale", result["error"])

    def test_cli_plan_then_upgrade_apply(self):
        source = self._fake_package("1.0", "old")
        with patch.object(bootstrap, "PACKAGE_ROOT", source):
            _, first_code = bootstrap.apply_plan(self.target, ["check"])
            self.assertEqual(first_code, 0)
            (source / "check.py").write_text('VERSION = "2.0"' + chr(10) + 'PAYLOAD = "new"' + chr(10), encoding="utf-8")
            plan_path = Path(self.tmp.name) / "cli-upgrade-plan.json"
            with redirect_stdout(io.StringIO()):
                plan_code = bootstrap.main(["plan", str(self.target), "--mode", "upgrade", "--capabilities", "check", "--out", str(plan_path)])
                apply_code = bootstrap.main(["apply", str(self.target), "--mode", "upgrade", "--capabilities", "check", "--plan", str(plan_path)])
            self.assertEqual((plan_code, apply_code), (0, 0))
            self.assertIn('VERSION = "2.0"', (self.target / "check.py").read_text(encoding="utf-8"))

    def test_apply_preserves_conflicting_user_content(self):
        victim_dir = self.target / "docs" / "specifications"
        victim_dir.mkdir(parents=True)
        f = victim_dir / "0002-canonical-governance-model.md"
        f.write_text("# my own spec" + chr(10), encoding="utf-8")
        r, code = bootstrap.apply_plan(self.target, ALL)
        self.assertEqual(code, 0)
        self.assertIn("docs/specifications/0002-canonical-governance-model.md", r["conflicts_preserved"])
        self.assertEqual(f.read_text(encoding="utf-8"), "# my own spec" + chr(10))

    def test_apply_with_stale_plan_aborts_without_writing(self):
        plan_path = Path(self.tmp.name) / "plan.json"
        plan = bootstrap.build_plan(self.target, ALL)
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        self.target.mkdir(parents=True)
        (self.target / "check.py").write_text("tampered" + chr(10), encoding="utf-8")
        r, code = bootstrap.apply_plan(self.target, ALL, plan_path=str(plan_path))
        self.assertEqual(code, 2)
        self.assertEqual((self.target / "check.py").read_text(encoding="utf-8"), "tampered" + chr(10))
        self.assertFalse((self.target / bootstrap.MARKER_NAME).exists())

    def test_apply_rejects_plan_created_for_a_different_target(self):
        planned_target = Path(self.tmp.name) / "planned-repository"
        other_target = Path(self.tmp.name) / "other-repository"
        plan_path = Path(self.tmp.name) / "plan.json"
        plan = bootstrap.build_plan(planned_target, ["check"])
        plan_path.write_text(json.dumps(plan), encoding="utf-8")

        result, code = bootstrap.apply_plan(other_target, ["check"], plan_path=str(plan_path))

        self.assertEqual(code, 2)
        self.assertIn("target", result["error"])
        self.assertFalse(other_target.exists())
        self.assertFalse((other_target / "check.py").exists())
        self.assertFalse((other_target / bootstrap.MARKER_NAME).exists())

    def test_apply_with_matching_plan_applies(self):
        plan_path = Path(self.tmp.name) / "plan.json"
        plan = bootstrap.build_plan(self.target, ALL)
        plan_path.write_text(json.dumps(plan), encoding="utf-8")
        r, code = bootstrap.apply_plan(self.target, ALL, plan_path=str(plan_path))
        self.assertEqual(code, 0)
        self.assertGreater(r["created_count"], 0)

    def test_capabilities_subset_creates_only_selected_parts(self):
        r, code = bootstrap.apply_plan(self.target, ["check"])
        self.assertEqual(code, 0)
        self.assertEqual([a["path"] for a in r["created"]], ["check.py"])
        self.assertFalse((self.target / "docs").exists())

    def test_attestation_verify_capability_installs_verifier_and_trust_schema(self):
        r, code = bootstrap.apply_plan(self.target, ["attestation-verify"])
        self.assertEqual(code, 0)
        self.assertEqual(
            [a["path"] for a in r["created"]],
            ["attestation.py", "attestation_verify.py",
             "formal/schemas/assurance-evaluation-v1.schema.json",
             "formal/schemas/attestation-trust-policy-v1.schema.json"],
        )
        self.assertTrue((self.target / "attestation.py").is_file())
        self.assertTrue((self.target / "attestation_verify.py").is_file())
        self.assertTrue((self.target / "formal/schemas/attestation-trust-policy-v1.schema.json").is_file())
        self.assertFalse((self.target / "check.py").exists())

    def test_journal_capability_installs_only_journal_module(self):
        r, code = bootstrap.apply_plan(self.target, ["journal"])
        self.assertEqual(code, 0)
        self.assertEqual(
            [a["path"] for a in r["created"]],
            ["formal/schemas/journal-event-v1.schema.json",
             "formal/schemas/journal-receipt-v1.schema.json", "journal.py"],
        )
        self.assertTrue((self.target / "journal.py").is_file())
        self.assertTrue((self.target / "formal/schemas/journal-event-v1.schema.json").is_file())
        self.assertTrue((self.target / "formal/schemas/journal-receipt-v1.schema.json").is_file())
        self.assertFalse((self.target / "check.py").exists())

    def test_attestation_capability_installs_only_attestation_module(self):
        r, code = bootstrap.apply_plan(self.target, ["attestation"])
        self.assertEqual(code, 0)
        self.assertEqual(
            [a["path"] for a in r["created"]],
            ["attestation.py", "formal/schemas/assurance-evaluation-v1.schema.json"],
        )
        self.assertTrue((self.target / "attestation.py").is_file())
        self.assertTrue((self.target / "formal/schemas/assurance-evaluation-v1.schema.json").is_file())

    def test_inspect_reports_previous_marker(self):
        bootstrap.apply_plan(self.target, ["check"])
        rep = bootstrap.inspect_target(self.target)
        self.assertIsNotNone(rep["marker"])
        self.assertEqual(rep["marker"]["package_digest"], bootstrap.package_digest())
        self.assertIn("check.py", rep["present_top_level"])
        self.assertFalse(rep["empty"])

    def test_rollback_removes_only_installed_files(self):
        self.target.mkdir(parents=True)
        user = self.target / "my-notes.txt"
        user.write_text("keep me" + chr(10), encoding="utf-8")
        bootstrap.apply_plan(self.target, ["check"])
        r, code = bootstrap.rollback_target(self.target)
        self.assertEqual(code, 0)
        self.assertEqual(r["removed"], ["check.py"])
        self.assertFalse((self.target / "check.py").exists())
        self.assertFalse((self.target / bootstrap.MARKER_NAME).exists())
        self.assertEqual(user.read_text(encoding="utf-8"), "keep me" + chr(10))

    def test_rollback_without_marker_fails(self):
        self.target.mkdir(parents=True)
        r, code = bootstrap.rollback_target(self.target)
        self.assertEqual(code, 1)

    def test_legacy_init_refuses_non_empty_target(self):
        self.target.mkdir(parents=True)
        (self.target / "x.txt").write_text("x" + chr(10), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = bootstrap.main([str(self.target)])
        self.assertEqual(code, 1)
        self.assertIn("not empty", buf.getvalue())

    def test_legacy_init_empty_target(self):
        with redirect_stdout(io.StringIO()):
            code = bootstrap.main([str(self.target)])
        self.assertEqual(code, 0)
        self.assertTrue((self.target / "check.py").is_file())
        self.assertFalse((self.target / "bootstrap.py").exists())

    def test_cli_plan_then_apply(self):
        out = Path(self.tmp.name) / "plan.json"
        with redirect_stdout(io.StringIO()):
            c1 = bootstrap.main(["plan", str(self.target), "--capabilities", "check", "--out", str(out)])
            c2 = bootstrap.main(["apply", str(self.target), "--capabilities", "check", "--plan", str(out)])
        self.assertEqual((c1, c2), (0, 0))
        self.assertTrue((self.target / "check.py").is_file())
        self.assertTrue(out.is_file())



class ForgeCapabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name) / "repo"

    def test_forge_py_is_a_package_file(self):
        self.assertIn("forge.py", bootstrap.package_files())

    def test_forge_capability_installs_only_forge_py(self):
        r, code = bootstrap.apply_plan(self.target, ["forge"])
        self.assertEqual(code, 0)
        self.assertEqual([a["path"] for a in r["created"]], ["forge.py"])
        self.assertTrue((self.target / "forge.py").is_file())

if __name__ == "__main__":
    unittest.main()
