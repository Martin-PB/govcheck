# Branch inventory and deletion candidates — 2026-11-29

**Status:** read-only audit; no branch was deleted. **Snapshot:** `main` at `7366914aa347f87b1ce817c90f468cfa9688a45c`. **French:** [inventaire des branches et candidats à suppression](branch-audit-2026-11-29.fr.md).

## Method

The inventory compares the repository's branch refs with GitHub pull-request records: open PR heads and closed PRs merged into `main`. A merged PR branch is only a deletion candidate when its head is not used by an open PR. The audit does not infer that a branch is safe to delete merely because it is old or unprotected.

## Snapshot summary

- Branch refs observed: **38**.
- Protected default branch: `main` — retain.
- Branches associated with merged PRs into `main`, with no open PR using the head: **31** — eligible for owner-approved cleanup.
- Branches used by open PRs: **5** — retain.
- Unassociated branches: **1** — inspect individually; no automatic deletion.

## Candidate branches after merged PRs

| Branch | Merged PR | Evidence |
|---|---:|---|
| `docs/record-scoped-hosted-ci-authorization` | [#215](https://github.com/Martin-PB/govcheck/pull/215) | merged into main; no open PR references this head |
| `docs/unit-vs-bundle-validation-contract` | [#209](https://github.com/Martin-PB/govcheck/pull/209) | merged into main; no open PR references this head |
| `feat/audit-governance-model-workflow-routing` | [#214](https://github.com/Martin-PB/govcheck/pull/214) | merged into main; no open PR references this head |
| `feat/ci-routing-glob-justifications` | [#205](https://github.com/Martin-PB/govcheck/pull/205) | merged into main; no open PR references this head |
| `feat/ci-routing-model-category-audit` | [#206](https://github.com/Martin-PB/govcheck/pull/206) | merged into main; no open PR references this head |
| `feat/ci-routing-model-dependency-audit` | [#207](https://github.com/Martin-PB/govcheck/pull/207) | merged into main; no open PR references this head |
| `feat/read-only-github-ruleset-audit` | [#208](https://github.com/Martin-PB/govcheck/pull/208) | merged into main; no open PR references this head |
| `feat/validate-package-formal-schemas` | [#196](https://github.com/Martin-PB/govcheck/pull/196) | merged into main; no open PR references this head |
| `fix/ci-routing-audit-unsupported-filters` | [#195](https://github.com/Martin-PB/govcheck/pull/195) | merged into main; no open PR references this head |
| `fix/pijul-provenance-change-set-digest` | [#194](https://github.com/Martin-PB/govcheck/pull/194) | merged into main; no open PR references this head |
| `fix/reproduction-audit-validation-dependency` | [#212](https://github.com/Martin-PB/govcheck/pull/212) | merged into main; no open PR references this head |
| `maintenance/events-execution-isolation-corpus-2026-11-28` | [#224](https://github.com/Martin-PB/govcheck/pull/224) | merged into main; no open PR references this head |
| `maintenance/portfolio-sync-2026-11-28` | [#221](https://github.com/Martin-PB/govcheck/pull/221) | merged into main; no open PR references this head |
| `maintenance/semantic-audit-event-2026-11-28` | [#226](https://github.com/Martin-PB/govcheck/pull/226) | merged into main; no open PR references this head |
| `research/check-execution-isolation-2026-11-28` | [#222](https://github.com/Martin-PB/govcheck/pull/222) | merged into main; no open PR references this head |
| `research/complete-critique-findings-matrix` | [#213](https://github.com/Martin-PB/govcheck/pull/213) | merged into main; no open PR references this head |
| `research/reproduce-critique-129-current-main` | [#211](https://github.com/Martin-PB/govcheck/pull/211) | merged into main; no open PR references this head |
| `research/semantic-mapping-audit-2026-11-28` | [#225](https://github.com/Martin-PB/govcheck/pull/225) | merged into main; no open PR references this head |
| `research/source-grounded-ontology-crosswalk` | [#217](https://github.com/Martin-PB/govcheck/pull/217) | merged into main; no open PR references this head |
| `research/threat-model-coverage-audit-2026-11-28` | [#219](https://github.com/Martin-PB/govcheck/pull/219) | merged into main; no open PR references this head |
| `research/typed-metamodel-relation-candidate` | [#216](https://github.com/Martin-PB/govcheck/pull/216) | merged into main; no open PR references this head |
| `test/acceptance-and-forge-identity-fixtures` | [#200](https://github.com/Martin-PB/govcheck/pull/200) | merged into main; no open PR references this head |
| `test/assurance-evaluation-schema-fixture` | [#203](https://github.com/Martin-PB/govcheck/pull/203) | merged into main; no open PR references this head |
| `test/attestation-trust-policy-fixture` | [#201](https://github.com/Martin-PB/govcheck/pull/201) | merged into main; no open PR references this head |
| `test/independent-review-schema-fixture` | [#198](https://github.com/Martin-PB/govcheck/pull/198) | merged into main; no open PR references this head |
| `test/journal-event-schema-fixture` | [#204](https://github.com/Martin-PB/govcheck/pull/204) | merged into main; no open PR references this head |
| `test/journal-receipt-schema-fixtures` | [#202](https://github.com/Martin-PB/govcheck/pull/202) | merged into main; no open PR references this head |
| `test/validate-package-schema-fixtures` | [#197](https://github.com/Martin-PB/govcheck/pull/197) | merged into main; no open PR references this head |
| `test/vcs-provenance-schema-fixture` | [#199](https://github.com/Martin-PB/govcheck/pull/199) | merged into main; no open PR references this head |
| `verification/adversarial-candidate-corpus-v1` | [#220](https://github.com/Martin-PB/govcheck/pull/220) | merged into main; no open PR references this head |
| `verification/adversarial-workflow-routing-cases` | [#223](https://github.com/Martin-PB/govcheck/pull/223) | merged into main; no open PR references this head |

These refs are no longer needed to keep the merged PR's change on `main`; this is a repository-maintenance recommendation only. Branch deletion is a separate, irreversible administrative action and was not performed.

## Open PR branches — retain

| Branch | PR | Disposition |
|---|---:|---|
| `research/assurance-chain-examples-2026-11-29` | [#229](https://github.com/Martin-PB/govcheck/pull/229) | open PR; retain |
| `research/reference-status-profile-2026-11-29` | [#230](https://github.com/Martin-PB/govcheck/pull/230) | open PR; retain |
| `maintenance/branch-audit-2026-11-29` | [#231](https://github.com/Martin-PB/govcheck/pull/231) | open PR; retain |
| `verification/lean-axiom-injection-fixtures-2026-11-28` | [#228](https://github.com/Martin-PB/govcheck/pull/228) | open PR; retain |
| `verification/tlc-report-provenance-2026-11-28` | [#227](https://github.com/Martin-PB/govcheck/pull/227) | open PR; retain |

All four PRs are still awaiting review; branch protection remains in force.

## Unassociated branch — owner review

| Branch | Head SHA | Finding |
|---|---|---|
| `verification/tlc-report-replay-binding-2026-11-29` | `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` | no open or merged PR reference found; owner review required |

The unassociated branch `verification/tlc-report-replay-binding-2026-11-29` was created during the current work session for a duplicate AC-018 implementation, then abandoned in favor of the existing [PR #227](https://github.com/Martin-PB/govcheck/pull/227). It has no PR and is not merged into main. I recommend deleting this redundant branch after owner confirmation; I have not deleted it.


**Snapshot update:** PRs [#232](https://github.com/Martin-PB/govcheck/pull/232) and [#233](https://github.com/Martin-PB/govcheck/pull/233) were opened after this inventory. The current open-PR branch count is now **7**; the 2026-11-29 inventory above remains a historical snapshot. Do not execute any deletion without a fresh inventory.

## Disposition

- No branch deletion was executed.
- Merged-PR refs above are proposed for owner-approved cleanup.
- Open PR refs and `main` are explicitly excluded.
- Re-run this audit immediately before any deletion; branch refs and PR states can change.
