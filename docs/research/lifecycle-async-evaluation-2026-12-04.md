# Asynchronous lifecycle evaluation candidate — 2026-12-04

**Status:** exploratory finite model; not an adopted lifecycle semantics and not yet a refinement of `GovCheckLifecycle`.

## Problem

The existing lifecycle model treats evaluation as one atomic transition. It cannot represent an evaluation that starts against one candidate/evidence snapshot and completes after the base, candidate, governance, specification or evidence has changed.

## Model

`formal/tla/GovCheckLifecycleAsync.tla` separates:

- `StartEvaluation`: captures the exact current tuple and evidence snapshot, records the candidate author as evaluator, and allocates a non-reusable run identifier;
- `CompleteEvaluation`: accepts the result only if both snapshots still match; otherwise records `LateEvaluationDiscarded` and leaves the lifecycle stale;
- `CancelEvaluation`: prevents a cancelled run from completing later;
- `PublishEvidence` and `ChangeInputs`: can occur while a run is active without rewriting its captured snapshot;
- `Approve`, `Accept` and `Apply`: require a completed, current evaluation and preserve distinct author/evaluator and reviewer roles.

Self-approval is disabled by the checked configuration. The model contains an explicit `SelfApprovalExceptionEnabled` constant so that any future exception must be an explicit model choice, not an implicit fallback.

## Checked properties

The configuration checks type correctness, snapshot binding, rejection of late completion for current review/acceptance, acceptance and application soundness, blocking on unresolved evidence, no implicit application, author/evaluator approval separation, and append-only event history.

## Finite result and bounds

The pinned TLC 1.7.4 workflow passed SANY and TLC on the configured model: **12,844 states generated, 5,858 distinct states explored, no counterexample**.

The configuration deliberately bounds the exploration to one active run, one non-reusable run identifier, one obligation, two candidate identities, one base/governance/specification value, and a six-event history. This is a race-focused witness model, not a production scheduler model.

## Non-claims and next work

This result does not cover multiple concurrent workers/runs, network partitions, clock-based expiry, evidence revocation, concurrent reviewers, concurrent application, or the historical L1/L2/L3/L5 mutation suite. It does not prove refinement to the atomic lifecycle model or implementation conformance.

Next: introduce versioned evidence identities, model multiple in-flight evaluations and stale approvals, add expiry/revocation and application races, then define and kill the targeted mutants with counterexamples attributable to the intended guard.

## Targeted mutation checks

The asynchronous model now preserves a completed evaluation's result as evidence about its captured snapshot when current inputs change. The lifecycle enters `Stale`, clears uncommitted approvals, but retains the old accepted tuple as a historical decision. This makes delayed `Accept` and `Apply` attempts explicit: acceptance must re-check the evaluation snapshot, and application must re-check the accepted tuple against the current tuple.

The CI mutation suite removes one guard at a time and requires TLC to report the corresponding invariant violation:

| Mutant | Removed guard | Expected invariant |
|---|---|---|
| L1 | Pass outcome at acceptance | `AcceptanceSoundness` |
| L2 | Evaluation snapshot match at acceptance | `AcceptanceSoundness` |
| L3 | Reviewer authorization | `ApprovalAuthorization` |
| L5 | Accepted/current tuple match at application | `ApplicationSoundness` |

L3 includes an actor who is not in the authorized-reviewer set, and the type invariant only constrains approvals to be actors. The dedicated authorization invariant is therefore the reason the mutant is killed, not a type error. Each mutation run checks for its named invariant violation; a parse error, tool failure, unrelated invariant failure or surviving mutant fails the job.

These mutation runs test the usefulness of the selected guards in this finite abstraction. They do not prove implementation refinement or production scheduling correctness.
