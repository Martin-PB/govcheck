import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit-branch-inventory.py"
SPEC = importlib.util.spec_from_file_location("branch_inventory", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class BranchInventoryTests(unittest.TestCase):
    def setUp(self):
        self.branches = [
            {"name":"main","commit":{"sha":"a"*40}},
            {"name":"merged","commit":{"sha":"b"*40}},
            {"name":"open","commit":{"sha":"c"*40}},
            {"name":"closed-unmerged","commit":{"sha":"d"*40}},
            {"name":"unassociated","commit":{"sha":"e"*40}},
            {"name":"mixed","commit":{"sha":"f"*40}},
            {"name":"merged-advanced","commit":{"sha":"g"*40}},
        ]
        self.pulls = [
            {"number":1,"state":"closed","merged_at":"2026-11-30T10:00:00Z","head":{"ref":"merged","sha":"b"*40}},
            {"number":2,"state":"open","merged_at":None,"head":{"ref":"open"}},
            {"number":3,"state":"closed","merged_at":None,"head":{"ref":"closed-unmerged"}},
            {"number":4,"state":"closed","merged_at":"2026-11-30T10:00:00Z","head":{"ref":"mixed","sha":"f"*40}},
            {"number":6,"state":"closed","merged_at":"2026-11-30T10:00:00Z","head":{"ref":"merged-advanced","sha":"h"*40}},
            {"number":5,"state":"closed","merged_at":None,"head":{"ref":"mixed"}},
        ]

    def test_classifies_without_deleting_any_branch(self):
        report = MODULE.build_inventory(self.branches, self.pulls)
        by_name = {item["branch"]: item for item in report["branches"]}
        self.assertEqual(by_name["main"]["status"], "default-branch")
        self.assertEqual(by_name["merged"]["disposition"], "cleanup-candidate-pending-owner-approval")
        self.assertEqual(by_name["open"]["status"], "open-pr-head")
        self.assertEqual(by_name["closed-unmerged"]["status"], "closed-unmerged-pr-head")
        self.assertEqual(by_name["unassociated"]["status"], "unassociated")
        self.assertEqual(by_name["mixed"]["status"], "mixed-pr-history")
        self.assertEqual(by_name["merged-advanced"]["status"], "merged-pr-branch-advanced")
        self.assertEqual(by_name["merged-advanced"]["disposition"], "retain-pending-diff-review")
        self.assertEqual(by_name["merged"]["mergedHeadMatches"], [1])
        self.assertTrue(all(not item["deletionPerformed"] for item in report["branches"]))
        self.assertTrue(all(not item["deletionAllowedByThisAudit"] for item in report["branches"]))

    def test_flattens_paginated_slurp_snapshots(self):
        report = MODULE.build_inventory([self.branches[:2], self.branches[2:]], [self.pulls[:2], self.pulls[2:]])
        self.assertEqual(report["branchCount"], 7)
        self.assertEqual(report["pullRequestSnapshotCount"], 6)

    def test_invalid_snapshot_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.build_inventory({"not":"an array"}, self.pulls)


if __name__ == "__main__":
    unittest.main()
