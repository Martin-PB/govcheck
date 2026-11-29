# Branch inventory and deletion candidates — 2026-11-29

**Status:** read-only inventory; no branch was deleted. **Snapshot:** `main` at `253aad701e7bc99ecd0ebff4475e7cd4550b7d50`. **French:** [inventaire des branches et candidats à suppression](branch-audit-2026-11-29.fr.md).

## Method and snapshot

The inventory compares the 44 branch refs visible at the snapshot with the first 100 repository pull-request records (covering every PR associated with the listed refs). Every branch head below was checked against the corresponding PR's current head SHA. The audit classifies refs; it does not delete or mutate any branch.

- **44 refs total:** protected `main` plus 43 working branches.
- **39 branches** are exact heads of PRs merged into `main`, with no open PR using the head. They are **candidates for owner-approved cleanup**, not automatic deletion instructions.
- **1 branch** is used by open PR #231; retain it pending resolution.
- **2 branches** belong to closed, unmerged PRs #232 and #233. Their content was superseded by merged PR #237, but the refs remain non-merged histories and are retained pending owner cleanup approval.
- **1 unassociated branch** (`verification/tlc-report-replay-binding-2026-11-29`) has no PR record. Its eight commits implement an earlier AC-018/TLC report-manifest iteration; the current mainline contains the later `scripts/tlc-run-manifest.py`, `tests/test_tlc_run_manifest.py`, and AC-018 coverage via PR #227. It is classified **superseded, retain pending owner decision**, not as a merged branch.
- The audit branch used to produce this refreshed report was created after the snapshot and is excluded from the 44-ref count.

## Protected and active refs

| Branch | PR | Head SHA | Disposition |
|---|---:|---|---|
| `main` | — | `253aad701e7b` | Protected default branch; retain |
| `maintenance/branch-audit-2026-11-29` | [#231](https://github.com/Martin-PB/govcheck/pull/231) | `94d2cb7ec46e` | Open PR; retain until refreshed report replaces it |
| `research/privateerproj-assessment-2026-11-29` | [#233](https://github.com/Martin-PB/govcheck/pull/233) | `bc961f56ece4` | Closed unmerged; superseded by #237; retain pending owner decision |
| `research/source-identification-issues-64-66-2026-11-29` | [#232](https://github.com/Martin-PB/govcheck/pull/232) | `a3fefa243d57` | Closed unmerged; superseded by #237; retain pending owner decision |
| `verification/tlc-report-replay-binding-2026-11-29` | — | `97e1761cb230` | Unassociated; earlier AC-018 implementation superseded by #227/current main; retain pending owner decision |

## Merged-PR branch refs: cleanup candidates

A branch is listed only when its current head SHA matches the head recorded by a merged PR and no open PR references that branch.

| Branch | Merged PR | Current head SHA |
|---|---:|---|
| `docs/record-scoped-hosted-ci-authorization` | [#215](https://github.com/Martin-PB/govcheck/pull/215) | `f271cab610be` |
| `docs/refresh-adversarial-corpus-1.3.0` | [#236](https://github.com/Martin-PB/govcheck/pull/236) | `96faea028dc6` |
| `docs/unit-vs-bundle-validation-contract` | [#209](https://github.com/Martin-PB/govcheck/pull/209) | `7f0c58acb13d` |
| `feat/audit-governance-model-workflow-routing` | [#214](https://github.com/Martin-PB/govcheck/pull/214) | `4c55aedb7bc6` |
| `feat/ci-routing-glob-justifications` | [#205](https://github.com/Martin-PB/govcheck/pull/205) | `18b733500d06` |
| `feat/ci-routing-model-category-audit` | [#206](https://github.com/Martin-PB/govcheck/pull/206) | `3e74d00dea89` |
| `feat/ci-routing-model-dependency-audit` | [#207](https://github.com/Martin-PB/govcheck/pull/207) | `891129ce74a4` |
| `feat/read-only-github-ruleset-audit` | [#208](https://github.com/Martin-PB/govcheck/pull/208) | `c3826e7d121c` |
| `feat/validate-package-formal-schemas` | [#196](https://github.com/Martin-PB/govcheck/pull/196) | `6abf4749f3c3` |
| `fix/ci-routing-audit-unsupported-filters` | [#195](https://github.com/Martin-PB/govcheck/pull/195) | `2880fdda0672` |
| `fix/pijul-provenance-change-set-digest` | [#194](https://github.com/Martin-PB/govcheck/pull/194) | `5f6091a8fae1` |
| `fix/reproduction-audit-validation-dependency` | [#212](https://github.com/Martin-PB/govcheck/pull/212) | `91dc0cd7f567` |
| `fix/ruleset-audit-fail-closed-2026-11-29` | [#235](https://github.com/Martin-PB/govcheck/pull/235) | `d16c054568e6` |
| `maintenance/events-execution-isolation-corpus-2026-11-28` | [#224](https://github.com/Martin-PB/govcheck/pull/224) | `dfd22f9e6720` |
| `maintenance/portfolio-sync-2026-11-28` | [#221](https://github.com/Martin-PB/govcheck/pull/221) | `e650f6f1a90a` |
| `maintenance/semantic-audit-event-2026-11-28` | [#226](https://github.com/Martin-PB/govcheck/pull/226) | `5c19f402868e` |
| `research/assurance-chain-examples-2026-11-29` | [#229](https://github.com/Martin-PB/govcheck/pull/229) | `8c2407211a7d` |
| `research/check-execution-isolation-2026-11-28` | [#222](https://github.com/Martin-PB/govcheck/pull/222) | `65506fc9dedd` |
| `research/complete-critique-findings-matrix` | [#213](https://github.com/Martin-PB/govcheck/pull/213) | `b10c5d144205` |
| `research/reference-status-profile-2026-11-29` | [#230](https://github.com/Martin-PB/govcheck/pull/230) | `679d21ed8d29` |
| `research/refresh-historical-and-privateer-2026-11-29` | [#237](https://github.com/Martin-PB/govcheck/pull/237) | `1fb1c55464c2` |
| `research/reproduce-critique-129-current-main` | [#211](https://github.com/Martin-PB/govcheck/pull/211) | `e9f1f33d5fc6` |
| `research/semantic-mapping-audit-2026-11-28` | [#225](https://github.com/Martin-PB/govcheck/pull/225) | `39f8012bb9e4` |
| `research/source-grounded-ontology-crosswalk` | [#217](https://github.com/Martin-PB/govcheck/pull/217) | `309949e01915` |
| `research/threat-model-coverage-audit-2026-11-28` | [#219](https://github.com/Martin-PB/govcheck/pull/219) | `afc4f0b08f48` |
| `research/typed-metamodel-relation-candidate` | [#216](https://github.com/Martin-PB/govcheck/pull/216) | `d81e03c24e2b` |
| `test/acceptance-and-forge-identity-fixtures` | [#200](https://github.com/Martin-PB/govcheck/pull/200) | `893a3780e0f1` |
| `test/assurance-evaluation-schema-fixture` | [#203](https://github.com/Martin-PB/govcheck/pull/203) | `6cb90e3b49d4` |
| `test/attestation-trust-policy-fixture` | [#201](https://github.com/Martin-PB/govcheck/pull/201) | `9b682d04348f` |
| `test/independent-review-schema-fixture` | [#198](https://github.com/Martin-PB/govcheck/pull/198) | `739d00926af1` |
| `test/journal-event-schema-fixture` | [#204](https://github.com/Martin-PB/govcheck/pull/204) | `2a3c91902d0d` |
| `test/journal-receipt-schema-fixtures` | [#202](https://github.com/Martin-PB/govcheck/pull/202) | `331eda393f88` |
| `test/validate-package-schema-fixtures` | [#197](https://github.com/Martin-PB/govcheck/pull/197) | `d282bc3c50b2` |
| `test/vcs-provenance-schema-fixture` | [#199](https://github.com/Martin-PB/govcheck/pull/199) | `0a0722c32bd7` |
| `verification/adversarial-candidate-corpus-v1` | [#220](https://github.com/Martin-PB/govcheck/pull/220) | `b67ff68ccc0c` |
| `verification/adversarial-workflow-routing-cases` | [#223](https://github.com/Martin-PB/govcheck/pull/223) | `887951231bcb` |
| `verification/lean-axiom-injection-fixtures-2026-11-28` | [#228](https://github.com/Martin-PB/govcheck/pull/228) | `524f42ae6014` |
| `verification/partial-mapping-composition-counterexample-2026-11-29` | [#234](https://github.com/Martin-PB/govcheck/pull/234) | `a8179442aa7e` |
| `verification/tlc-report-provenance-2026-11-28` | [#227](https://github.com/Martin-PB/govcheck/pull/227) | `b9494edff620` |

## Safety and next action

No branch deletion is authorized by this report or by issue #76. Before any cleanup, re-read the live branch ref and PR association, confirm the exact head SHA and absence of unique commits or external consumers, then obtain explicit owner approval for each destructive operation. The old PR #231 report was based on `7366914` and is superseded by this current-main snapshot.
