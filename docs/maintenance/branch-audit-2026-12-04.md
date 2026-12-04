# Branch inventory and cleanup-review candidates — 2026-12-04

**Status:** read-only API snapshot and targeted ancestry comparisons; no branch deleted.  
**Main snapshot:** `2a7439ec414330d35509c6c083e75b0e25cc2a85`.  
**French:** [inventaire des branches](branch-audit-2026-12-04.fr.md).  
**Previous snapshot:** [2026-11-30 inventory](branch-audit-2026-11-30.md).

## 1. Snapshot and classification

GitHub's branches endpoint returned **94 refs**. The latest 100 pull-request records returned **0 open PRs**. Branch association yields:

| Classification | Count | Disposition |
|---|---:|---|
| Protected default branch | 1 | Retain |
| Branches associated with merged PRs | 85 | Cleanup review only; not safe-to-delete claims |
| Branches associated with closed, unmerged PRs | 4 | Retain; unique commits confirmed |
| Branches without a PR association | 4 | Individual review |
| **Total** | **94** | |

The read-only inventory script `scripts/audit-branch-inventory.py` classifies PR associations only. It does not prove tree equivalence, inspect external refs or authorize deletion. A merged PR association is not enough to delete a branch: squash/rebase merges can leave unique commits behind.

## 2. Unassociated branches — exact comparison to main

Comparisons below use the exact branch SHA and main snapshot above.

| Branch | Head SHA | Ahead | Behind | Files changed in comparison | Disposition |
|---|---|---:|---:|---:|---|
| `formalize/justification-chain-record-contract-2026-11-29` | `2dd60be3748dbfa46b83a7e9f778eece3680c2e9` | 0 | 179 | 0 | No unique commits in ancestry comparison; retain pending owner decision and final tree/reference check |
| `maintenance/branch-inventory-snapshot-2026-12-03` | `fbab9b51a11990d042160209acf9cb392947493c` | 3 | 6 | 3 | Preserve: contains a branch inventory snapshot and related auditor/test changes |
| `research/computational-ontology-and-specifications-2026-12-03` | `3441c64d475e3fb008d8912e9b709f376181afa0` | 0 | 6 | 0 | No unique commits in ancestry comparison; retain pending owner decision and final tree/reference check |
| `verification/tlc-report-replay-binding-2026-11-29` | `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` | 8 | 263 | 6 | Preserve: unique TLC report-manifest implementation and workflow work |

A zero-ahead result means no unique commits relative to the selected main snapshot; it is not, by itself, owner authorization to delete the ref.

## 3. Closed, unmerged PR branches — unique work confirmed

| Branch | PR | Head SHA | Ahead | Behind | Disposition |
|---|---:|---|---:|---:|---|
| `formalize/intermodel-assurance-authority-contract-2026-11-30` | #256 | `8683679077d94ae49bd89f16cf3cbf92cf43ab61` | 26 | 138 | Retain; contains a distinct inter-model contract and TLA+ work |
| `maintenance/branch-audit-2026-11-29` | #231 | `94d2cb7ec46eef3e8033065b4e86069c1c0f2764` | 9 | 263 | Retain pending unique documentation review |
| `research/privateerproj-assessment-2026-11-29` | #233 | `bc961f56ece469cc93393172f77518e1da8b7f41` | 7 | 263 | Retain; contains research and reference-catalogue changes |
| `research/source-identification-issues-64-66-2026-11-29` | #232 | `a3fefa243d579ba8f1cd5ec68ffd75fc16675052` | 14 | 263 | Retain; contains research and reference-catalogue changes |

These branches are not cleanup candidates. Their PRs were closed without merge, and their heads contain commits not reachable from main.

## 4. Merged-PR-associated refs

There are 85 refs associated with merged PRs in this snapshot. They are **review candidates only**. Before any deletion, each must be checked for:
- exact head equality with the merged PR's recorded head;
- unique commits relative to main (not merely patch equivalence);
- unique files, tags, external references or evidence not archived elsewhere;
- branch-specific work that is still useful.

This snapshot does not perform 85 ancestry/tree reviews and therefore does not nominate these refs as safe to delete.

## 5. Reproduction

With GitHub CLI authenticated for read access:

```sh
gh api --paginate --slurp repos/Martin-PB/govcheck/branches > /tmp/govcheck-branches.json
gh api --paginate --slurp 'repos/Martin-PB/govcheck/pulls?state=all&per_page=100' > /tmp/govcheck-pulls.json
python3 scripts/audit-branch-inventory.py --branches /tmp/govcheck-branches.json --pulls /tmp/govcheck-pulls.json --default-branch main --pretty > /tmp/govcheck-branch-inventory.json
```

For ancestry comparisons, use the exact SHA values in this document with `gh api repos/Martin-PB/govcheck/compare/<main-sha>...<branch-sha>`.

## 6. Owner decision boundary

No branch was deleted. The four unassociated branches and four closed/unmerged PR branches are explicitly preserved. The 85 merged-PR-associated refs remain candidates for further review, not approved deletions. Branch removal requires a separate explicit owner decision after exact commit/tree and reference checks. Issue #76 remains open.
