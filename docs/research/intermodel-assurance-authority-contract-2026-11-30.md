# Inter-model contract: lifecycle, assurance and authority

**Status:** abstract, model-checked interface contract; not an adopted governance rule and not a refinement proof of the existing submodels.  
**Issue:** [#73](https://github.com/Martin-PB/govcheck/issues/73).  
**Date:** 2026-11-30.  
**French:** [Contrat intermodèles : cycle de vie, assurance et autorité](intermodel-assurance-authority-contract-2026-11-30.fr.md).

## 1. Purpose

The repository has separate TLA+ models for lifecycle, assurance, authority history and governance applicability. They deliberately answer different questions, but there was no executable contract spelling out the minimum conditions under which their results may compose.

This first vertical slice defines a small interface contract between:
- **Lifecycle:** the exact subject under consideration and its Proposed/Evaluated/Reviewable/Authorized/Accepted/Applied progression;
- **Assurance:** the root claim status and the exact subject to which that status applies;
- **Authority:** the currently applicable principal and authority revision;
- **Publication/application:** the separate act that applies only the exact accepted subject.

The model is deliberately abstract. It is intended to make interface assumptions falsifiable before attempting a formal refinement between the existing TLA+ modules.

## 2. Interface mapping

| Contract symbol | Existing model concept | Meaning in this slice |
|---|---|---|
| `currentSubject` | Lifecycle `CurrentTuple = <<baseId, candidateId, governanceId, specId>>` | Opaque identity for the complete evaluated subject tuple |
| `assuranceStatus` | Assurance `ClaimStatus(RootClaim)` | One of Supported, Refuted, Conflict, Stale, Incomplete, Unsupported, NotRun, Unknown or NotIndependentlyReviewed |
| `assuranceSubject` | Assurance evidence/claim subject binding | Exact subject for which the root status was computed |
| `currentAuthority` | Authority/governance-applicability current principal | Principal currently permitted to issue the decision |
| `currentAuthorityRevision` | Authority model's current revision | Exact authority state under which a decision is issued |
| `decisionSubject` | Governance applicability decision candidate and prior governance context | Exact subject authorized by the current decision |
| `acceptedSubject` | Lifecycle accepted tuple | Immutable subject snapshot accepted by the lifecycle |
| `appliedSubject` | Lifecycle applied candidate identity | Subject whose publication/application occurred |

The `Subjects` constants are opaque identifiers in the finite model. In a concrete adapter they must resolve to the full lifecycle tuple and native VCS identities; the model does not replace those identities with a cross-VCS digest.

## 3. Contract obligations

The TLA+ model checks these obligations:

1. **Assurance binding:** Reviewable, Authorized, Accepted and Applied states require a Supported assurance result for the exact current subject.
2. **Method/authority separation:** a Supported result does not itself authorize anything. A separate decision must be issued by the current authority.
3. **Decision binding:** an Authorized decision binds the exact subject, current principal and current authority revision.
4. **Acceptance soundness:** Accepted and Applied imply a still-current Supported result and an Authorized decision over the same subject and authority revision.
5. **Application soundness:** Applied implies that the exact accepted subject is the one applied.
6. **Unknown/conflict blocking:** Unknown, Conflict, Stale, Refuted, Incomplete, Unsupported, NotRun and NotIndependentlyReviewed cannot coexist with an Authorized, Accepted or Applied state.
7. **Subject-change invalidation:** changing the subject resets assurance to Unknown and clears the decision, acceptance and application snapshots.
8. **Authority-change invalidation:** changing the authority principal/revision revokes any current decision and clears acceptance/application snapshots; fresh authorization is required.
9. **Explicit revocation:** revoking an authorized decision invalidates a not-yet-applied acceptance.
10. **Append-only history:** model events extend history without rewriting prior records.

The model permits an assurance result to be re-evaluated. A new Supported result is not sufficient by itself: authorization and acceptance must occur again after the new evaluation.

## 4. Positive and negative scenarios

| Scenario | Expected result |
|---|---|
| Exact subject has Supported assurance; current authority authorizes; lifecycle accepts and applies | Allowed |
| Assurance is Unknown, Conflict, Stale, Refuted, Incomplete, Unsupported, NotRun or NotIndependentlyReviewed | Authorization/acceptance/application blocked |
| Evidence is re-evaluated against a different subject | Old decision/acceptance cleared; new subject must be reviewed |
| Subject tuple changes | Assurance becomes Unknown; old decision cannot be replayed |
| Authority principal or authority revision changes | Old decision is revoked; acceptance/application snapshots cleared |
| Authorized decision is explicitly revoked before application | Acceptance cleared; new authorization required |
| Application is attempted without an exact Accepted snapshot | No transition is enabled |

## 5. Validation

The model is checked by the pinned reusable TLC workflow:

```sh
cd formal/tla
java -cp tla2tools.jar tla2sany.SANY GovCheckIntermodelContract.tla
java -cp tla2tools.jar tlc2.TLC -config GovCheckIntermodelContract.cfg GovCheckIntermodelContract.tla
```

The CI workflow downloads the official upstream TLA+ Tools v1.7.4 release from GitHub, verifies both the upstream SHA-1 and GovCheck-pinned SHA-256, then runs SANY/TLC. See [R-268](../references.md#r-268). The configuration uses two subjects, two authorities, two authority revisions, the assurance status vocabulary above and a history bound of six.

**Reproducibility record:** each PR run emits a self-verifying manifest binding the exact PR head and synthetic merge commit to the TLA source tree, configuration, caller/reusable workflows, TLC tool version and digest, SANY/TLC outcomes, and report hashes. The manifest and model-checking report are retained as a CI artifact linked from [PR #259](https://github.com/Martin-PB/govcheck/pull/259). A result is reusable only for the exact source identities recorded in that manifest; a later source revision requires a new run. This is bounded model-checking evidence, not a refinement proof.

## 6. Deliberate limits

- This is an **abstract interface contract**, not an `INSTANCE` composition or refinement proof of `GovCheckLifecycle`, `GovCheckAssurance`, `GovCheckAuthority` or `GovCheckGovernanceApplicability`.
- The opaque subject identifier stands for the complete lifecycle tuple; no theorem yet proves that an adapter serializes/resolves the tuple correctly.
- The model's `assuranceStatus` is an abstract input corresponding to the assurance root status. It does not import the assurance model's evidence graph, freshness calculation or method admissibility.
- The authority revision is an abstract binding. The model does not prove that the Authority history adapter supplies the correct revision or that every revocation event is observed.
- The model does not select the normative policy for whether every authority change invalidates every pending acceptance. That conservative rule is a candidate contract requiring review.
- Sentinel values `NoSubject`, `NoAuthority` and `NoRevision` are required to be outside their respective domains; `Supported` and `Unknown` must be members of the assurance-status set; the history bound is a natural number of at least two. These assumptions are explicit in the model rather than left implicit in one configuration.
- This is a **single-subject, single-application slice**: `Applied` is terminal, and subject/authority changes after application are not modelled. A subsequent repository revision must be represented by a new lifecycle instance or a higher-level sequence that preserves the already-applied snapshot; this model does not yet prove that composition.
- TLC checks a finite transition system under the stated constants. It does not prove the implementation, an external ontology mapping, or the semantic adequacy of the abstract interface.

## 7. Next proof obligation

A future refinement must define explicit abstraction functions from the concrete lifecycle tuple, assurance root evaluation and authority history to this interface state, then prove that each concrete transition simulates an allowed abstract transition. Until that is done, GovCheck must not claim that the existing models are formally integrated.

No canonical metamodel relation, acceptance policy, authority regime or repository enforcement setting is adopted by this research slice.
