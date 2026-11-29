# 0041 — Aggregate CI gate and concern-scoped verification

**Status:** proposed architecture; not an implementation authorization.  
**Issue:** #55.  
**Date:** 2026-11-29.  
**French:** [0041 — Barrière CI agrégée et vérification par préoccupation](0041-aggregate-ci-gate-design.fr.md).

## 1. Context and observed repository state

GovCheck currently has several GitHub Actions workflows with different triggering and trust properties:

| Workflow/check | Trigger shape | Current role | Required-check suitability |
|---|---|---|---|
| `govcheck-check` / `govcheck-check` | Unfiltered `pull_request`, `push` to main | Full Python unit suite is blocking; the GovCheck evaluator invocation is explicitly report-only/continue-on-error | Stable test check, **not** an acceptance decision |
| `reference-check` / `reference-integrity` | Unfiltered `pull_request`, `push` to main | Offline catalogue/link integrity | Stable baseline check |
| `package-alignment` / `package-alignment` | Unfiltered `pull_request`, `push` to main | Meta/package structural alignment | Stable baseline check |
| `lean-coherence` / `Kernel-check coherence slice` | Path-filtered `pull_request` and `push` | Pinned Lean build and axiom audits | Do not require directly: non-matching PRs do not create the workflow check |
| TLA wrappers and other model workflows | Mostly path-filtered `pull_request` and `push`; reusable TLC workflow is `workflow_call` | Concern-specific model checking | Do not require individual wrappers directly |
| `govcheck-authenticated-pr-receipt` / `receipt-check` | `pull_request_target` and `issue_comment`; feature-variable gated | Optional authenticated receipt/invalidation mechanism; writes check runs | Keep separate; not an unconditional baseline check |

GitHub documents that a workflow skipped by path/branch filtering or commit-message instructions leaves its associated check pending, which can block a PR requiring that check. A conditionally skipped job, by contrast, reports success. A required check must be reported for the latest commit SHA; if a merge queue is used, workflows must also listen for `merge_group`. See [R-256](../references.md#r-256) and [R-257](../references.md#r-257).

The live `Protection Main` ruleset snapshot inspected on 2026-11-29 is active and requires a pull request, but has zero required approvals, an empty required-status-check list, non-strict freshness and no bypass actors. The classic branch-protection endpoint is not readable by the current integration (HTTP 403). No forge setting is changed by this architecture record.

## 2. Problem

Requiring every existing job individually is brittle: concern-specific workflows are path-filtered, optional workflows can be skipped, and reusable workflow check names are composite. Requiring only the current always-running checks is also insufficient: the GovCheck evaluator itself is report-only, and formal concerns may not run on changes that affect them if path selection is wrong.

The design needs one stable aggregate status check that is always created for every candidate update, while preserving concern-scoped execution and making non-applicability explicit rather than silently treating a skipped job as success.

## 3. Options

### A. Require every individual workflow/job

**Advantages:** simple to configure; each failure is visible.  
**Disadvantages:** path-filtered workflows can remain pending; conditionally skipped jobs can report success; reusable workflow names are brittle; optional receipt checks are not a universal requirement.  
**Disposition:** reject as the default gate architecture. Individual checks remain useful diagnostics.

### B. Unfiltered aggregate workflow with an unconditional final job

A single workflow is triggered for every pull request (and pushes to main for observability). It has no workflow-level path filters. A deterministic classifier selects concern-specific jobs, and a final `govcheck-required` job runs with `if: always()` after all dependencies.

**Advantages:** one stable required check; expensive models remain concern-scoped; the final job can distinguish explicit non-applicability from an unexpected skip; one result can bind all selected evidence to the exact candidate.  
**Disadvantages:** classifier correctness becomes security-critical; duplicated workflow logic can drift unless checks are factored into reusable workflows/actions; a PR-controlled workflow can tamper with its own gate unless the verifier source is independently protected.  
**Disposition:** preferred candidate architecture, subject to the trust boundary in §6.

### C. Independently sourced required workflow or GitHub App verifier

A protected external control plane supplies the required workflow/check and verifies the candidate's results. GitHub rulesets can pin the expected source GitHub App for a required status check ([R-258](../references.md#r-258)).

**Advantages:** separates the verifier's identity and policy from candidate-controlled workflow files.  
**Disadvantages:** additional app/organization administration, credential lifecycle and availability; may require capabilities outside the current repository/plan; still needs a precise evidence contract.  
**Disposition:** strongest future trust option; evaluate separately before claiming an authenticated acceptance decision.

### D. Local-only validation

Maintainers run the same validators locally and publish evidence.

**Advantages:** forge-neutral and does not depend on hosted CI availability.  
**Disadvantages:** no automatic remote merge gate; results can be omitted or become stale unless the forge independently requires a bound receipt.  
**Disposition:** required fallback and developer workflow, not a substitute for remote enforcement.

## 4. Proposed aggregate contract

The following is a design proposal, not a workflow implementation.

### 4.1 Trigger and status identity

- Trigger on every `pull_request`; trigger on `push` to the protected default branch for post-merge observation.
- If a merge queue is enabled, also trigger on `merge_group`; otherwise the required check will not be reported for merge-queue candidates ([R-257](../references.md#r-257)).
- Do not use workflow-level `paths`, `paths-ignore`, branch filters or commit-skip directives on the required workflow. Optional diagnostic workflows may retain them.
- Publish exactly one stable final job name: **`govcheck-required`**. The job name, not merely the workflow display name, is the status-check identity.
- Configure the expected status-check source as the GitHub Actions app only after a recent run establishes the check; use strict/up-to-date semantics unless the maintainer explicitly accepts stale-base risk ([R-258](../references.md#r-258)).

### 4.2 Concern selection

The classifier emits a versioned selection manifest bound to:
- candidate head SHA and base SHA;
- merge-base/diff identity;
- classifier version and policy revision;
- workflow revision;
- selected concern suites and explicit non-applicable suites.

Baseline checks always run: complete Python unit tests, reference integrity, package alignment, formal-fixture/schema validation and workflow-routing audit. Concern-specific jobs run when relevant paths or declared dependencies select them: Lean, TLA+, SACM/XMI ingestion, diagrams, and other model-specific checks.

If the diff cannot be computed, the classifier is missing, a path mapping is ambiguous, or the selection manifest is invalid, the result is **UNKNOWN** and the aggregate fails closed. It must not infer that a concern is irrelevant.

### 4.3 Result semantics

| Concern result | Meaning | Aggregate treatment |
|---|---|---|
| `PASS` | Selected check completed and its exact result is accepted by the declared policy | Eligible for aggregate PASS |
| `FAIL` | Selected check failed or a required invariant was violated | Aggregate FAIL |
| `UNKNOWN` | Missing/ambiguous selection, missing output, untrusted runner, invalid provenance, timeout or unverifiable result | Aggregate FAIL (blocking) |
| `CONFLICT` | Evidence or policy sources disagree | Aggregate FAIL (blocking) |
| `NOT-APPLICABLE` | Classifier explicitly proves that the concern was not selected for this candidate | Allowed for that concern only, with reason and classifier evidence |
| `NOT-RUN` | A selected concern did not execute | Aggregate UNKNOWN/FAIL |

A GitHub job's `skipped` conclusion is not sufficient evidence of `NOT-APPLICABLE`: GitHub treats skipped jobs as successful for dependent checks. The aggregator must compare every skipped job with the signed/versioned selection manifest. An unaccounted skip is UNKNOWN, not PASS ([R-257](../references.md#r-257)).

### 4.4 Final job

The final `govcheck-required` job must use `if: always()` and depend on the classifier plus every baseline and concern-specific job. It verifies:
1. the classifier succeeded and produced a complete selection manifest;
2. every selected job completed successfully;
3. every non-selected job has an explicit `NOT-APPLICABLE` reason;
4. no selected job is skipped, cancelled, timed out or missing;
5. all result records bind to the same candidate/base/workflow/policy revisions.

It emits a machine-readable aggregate report with the per-concern outcomes, check-run IDs, source identity, revisions, limitations and final result. Only an aggregate PASS can satisfy the proposed required check. The report is evidence about this CI execution, not a theorem proof or an independent assurance claim.

## 5. Current-workflow mapping

- Keep `govcheck-check`, `reference-integrity` and `package-alignment` as unfiltered baseline checks; factor their commands into reusable scripts/actions before aggregating to avoid copy/paste drift.
- Keep Lean and TLA wrappers concern-scoped. The aggregate classifier selects them; the wrappers themselves need not become direct required checks.
- Keep `govcheck-authenticated-pr-receipt` separate. It uses `pull_request_target` and `checks: write`, and its execution is gated by `GOVCHECK_RECEIPT_CHECK_ENABLED`. It must continue to check out trusted code from `main` and must never execute candidate-controlled code in that privileged context. A disabled receipt feature is not a successful acceptance receipt.
- Do not label the current report-only `govcheck-check` evaluator output as an acceptance PASS. Its unit tests block; its evaluator report does not.

## 6. Trust, threat model and residual risk

The aggregate workflow alone does not solve self-modification: a pull request can change workflow files or scripts that it executes. A status check sourced from GitHub Actions identifies the producer app, but does not by itself prove that the workflow logic came from a trusted revision. Before calling the result an authenticated acceptance decision, the control plane must separately protect/pin the verifier revision or use an independently administered verifier (Option C).

Additional threats:
- incomplete or adversarial path-to-concern mapping;
- a skipped/conditional job incorrectly treated as success;
- stale results from a different head/base/policy/workflow revision;
- missing `merge_group` trigger when a merge queue is enabled;
- malicious dependency installation, test code or action supply chain;
- secret exfiltration or privileged token exposure;
- report forgery, truncation or replay;
- a required check whose expected source is not pinned.

Baseline permissions should be read-only (`contents: read`), with no repository/deployment/cloud secrets in candidate-executing jobs, pinned third-party actions, ephemeral hosted runners and bounded artifacts. The receipt workflow's narrowly scoped write permission remains separate. These are proposed requirements, not verified properties of every current workflow.

## 7. Cost and operational trade-offs

- The maintainer has separately authorized GitHub Actions use for this public repository; this design does not rely on personal Actions credits.
- Running every Lean/TLC model on every PR increases latency and runner consumption; concern-scoped selection is therefore preferred.
- The classifier and aggregate job are cheap relative to formal model checking, but become critical trusted components and require their own tests and negative fixtures.
- A full unfiltered Python/reference/package baseline gives stable checks but may duplicate existing jobs until the workflows are factored.
- Local validation remains necessary for offline work and as a forge-neutral fallback.

## 8. Local validation procedure

From a clean checkout with the repository's pinned validation dependencies:

```sh
python3 -m pip install --requirement requirements-validation.txt
python3 -m unittest discover -s tests -v
python3 scripts/check-reference-integrity.py
python3 scripts/check-package-alignment.py
python3 scripts/validate-formal-fixtures.py
python3 scripts/audit-ci-workflow-routing.py --root .
```

For changes to the Lean coherence slice:

```sh
cd formal/lean
lake update
lake build GovCheckCoherence
lake build GovCheckCoherence.Reproductions.PartialMappingInstanceCandidates
```

For a concern-specific TLA+ model, use the corresponding workflow's pinned TLC version and configuration locally; run SANY first, then TLC, and retain the source-bound run manifest. The ordinary `govcheck/check.py` report remains report-only and must not be substituted for the blocking validators above.

## 9. Authorization boundary and decision

This record completes the **design** scope of issue #55 only. It adds no workflow, changes no repository/ruleset setting, does not enable the receipt feature and does not trigger a new hosted workflow beyond ordinary PR validation. A separate explicit authorization is required before implementing the aggregate workflow, changing required checks, enabling a merge queue or altering receipt-check settings.

The maintainer must also decide whether Option B's workflow source can be trusted independently enough for the intended assurance level, or whether Option C is required. Until then, the current status checks remain diagnostic signals; GovCheck must not claim that the remote acceptance boundary is enforced.
