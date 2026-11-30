# Concrete abstraction map: lifecycle, assurance and authority

**Status:** non-normative refinement design and gap analysis; no concrete refinement theorem is claimed.  
**Issue:** [#73](https://github.com/Martin-PB/govcheck/issues/73).  
**Prerequisite interface slice:** [inter-model contract](intermodel-assurance-authority-contract-2026-11-30.md).  
**French:** [Carte d'abstraction concrète](intermodel-refinement-map-2026-11-30.fr.md).

## 1. Purpose and rule

The abstract contract is model-checked, but its variables are not yet a refinement map from the existing lifecycle, assurance, authority-history and governance-applicability models. This document makes the missing mapping decisions visible before any combined model is built.

A row marked **candidate** is a design hypothesis, not a proved function. No model result may be transferred across a row until its function, domain, assumptions and preservation obligation are implemented and checked.

## 2. State correspondence

| Abstract contract | Concrete source | Candidate abstraction | Status / gap |
|---|---|---|---|
| `currentSubject` | Lifecycle `CurrentTuple = <<baseId, candidateId, governanceId, specId>>` | Exact tuple, not candidate ID alone | **Candidate.** Concrete subject must additionally bind native VCS identities and immutable source revisions; the finite abstract `Subjects` constants do not prove serialization fidelity. |
| `assuranceStatus` | Assurance `ClaimStatus(RootClaim)` | Map the exact root claim status vocabulary | **Partial.** Lifecycle per-obligation `Pass` is not equivalent to assurance `Supported`; the latter also requires current evidence, admissible method and independent review. |
| `assuranceSubject` | Assurance `currentVersions`, evidence snapshots and root claim closure | Exact dependency-version snapshot plus claim/evidence identity | **Missing.** Assurance currently snapshots dependency versions, not the full lifecycle tuple; an adapter binding is needed. |
| `decisionStatus` | Governance applicability `decisions` and `pendingPublication` | Authorized decision record with exact decision ID | **Partial.** Governance applicability has an authorization/publication protocol; the abstract contract has no decision ID or publication position. |
| `currentAuthority` | Authority `currentAuthority`; governance applicability `ApplicableAuthority(position)` | Principal applicable at the decision's logical position | **Candidate.** Must use the same journal position/authority view as the decision, not merely the latest authority value. |
| `currentAuthorityRevision` | Authority `currentRevision` and governance applicability history | Bind the authority revision and applicable governance revision separately | **Mismatch.** One abstract revision currently conflates two distinct revision domains. |
| `acceptedSubject` | Lifecycle `acceptedTuple` | Exact accepted tuple | **Candidate.** Existing lifecycle acceptance requires all obligations Pass and enough authorized actor approvals; it does not record an external authority decision. |
| `appliedSubject` | Lifecycle `appliedCandidateId` and `phase = Applied` | Exact accepted tuple recorded at application | **Insufficient concrete field.** Lifecycle currently records candidate ID only; a full application event/adapter must bind base, governance and spec too. |

## 3. Phase correspondence is not one-to-one

The abstract contract uses `Proposed, Evaluated, Reviewable, Authorized, Accepted, Applied, Stale`. The lifecycle model uses `Proposed, Prepared, Evaluated, Reviewable, Accepted, Applied, Rejected, Withdrawn, Superseded, Stale`.

Important differences:

1. **No lifecycle Authorized phase.** Lifecycle moves from Reviewable to Accepted after evidence outcomes and approval-count requirements. The abstract contract separates authority authorization from lifecycle acceptance. The combined state must therefore include a separate governance decision; it must not insert a fictitious lifecycle phase.
2. **Prepared has no abstract counterpart.** Map it to a non-reviewable abstract state (or extend the abstract phase vocabulary) only after defining the exact relation.
3. **Rejected/Withdrawn/Superseded are terminal lifecycle outcomes.** They are not interchangeable with Stale or Unknown. The abstract contract currently omits them and needs an explicit terminal extension or a refinement domain restriction.
4. **Lifecycle approval count is not authority authorization.** `RequiredApprovals` and `AuthorizedActors` establish a lifecycle approval predicate; they do not prove that the current governance authority issued a decision.
5. **Application identity is stronger abstractly.** Abstract `appliedSubject = acceptedSubject` requires the full subject identity. The current lifecycle model checks `acceptedTuple` but stores `appliedCandidateId` only.

## 4. Assurance status relation

The lifecycle's obligation outcomes are `Pass, Fail, Unknown, Unsupported, NotRun, Incomplete`. Assurance evidence outcomes are `Supports, Refutes, Unknown, Unsupported, NotRun, Incomplete, Conflict`; root `ClaimStatus` additionally derives `Supported, Refuted, Conflict, Stale, NotIndependentlyReviewed`.

A safe adapter cannot map `Pass` directly to `Supported`. The minimum candidate rule is:

- `Supported` only when the root claim is Supported for the exact subject/dependency snapshot and the required lifecycle obligations are all Pass;
- `Conflict`, `Refuted`, `Stale`, `Incomplete`, `Unsupported`, `NotRun`, `Unknown` and `NotIndependentlyReviewed` remain blocking;
- missing, mismatched or unrecognized values map to `Unknown` (failure-closed);
- the mapping itself must be versioned and included in the evaluation identity.

This rule is still a proposed conservative adapter contract, not an adopted policy.

## 5. Authority and publication relation

The authority-history model records a principal and a unique revision per amendment. Governance applicability records evaluations, decisions and publication at logical positions, binding the decision to the prior governance revision and the applicable authority.

The abstract contract should not compress these into one unqualified revision. A concrete refinement should bind at least:

`<authorityPrincipal, authorityRevision, governanceRevision, decisionId, decisionPosition>`

A decision is current only if:
- its actor equals the authority applicable at its decision position;
- its prior governance revision equals the governance applicable at that position;
- its candidate/resulting revision and subject match the evaluated tuple;
- its publication/applicability state is explicitly recorded;
- no later applicable authority or subject change invalidates the pending acceptance.

The exact invalidation rule is a governance choice. The conservative abstract model's blanket invalidation on any authority change is not yet proven to match the repository's governance-applicability semantics.

## 6. Refinement obligations before composition

| ID | Obligation | Evidence needed |
|---|---|---|
| RM-1 | Exact lifecycle tuple maps injectively to contract subject for the declared scope | Typed abstraction function and identity collision tests |
| RM-2 | Assurance root status and subject snapshot map without promoting testimony or stale evidence | Status adapter plus invariants over evidence/version binding |
| RM-3 | Lifecycle Accepted implies current assurance and a separate valid governance decision | Combined-state invariant; counterexample search |
| RM-4 | Governance decision actor/revisions map to contract authority binding | Position-aware abstraction function |
| RM-5 | Lifecycle application binds the same full subject as acceptance | Concrete application record or adapter state, not candidate ID alone |
| RM-6 | Every concrete transition simulates an abstract transition, or is stuttering | TLA+ refinement mapping and `Next` simulation proof/check |
| RM-7 | Terminal/rejection states are preserved | Abstract terminal vocabulary or explicit restricted domain |
| RM-8 | History order and event identity are preserved across the journal adapter | Prefix-preservation invariant and event-ID binding |

## 7. Recommended implementation sequence

1. **Do not compose the existing modules directly yet.** First introduce a typed adapter state that retains the four lifecycle tuple components, assurance dependency snapshot, authority revision, governance revision, decision ID and logical position.
2. Add explicit status/phase conversion functions with conservative defaults and negative fixtures.
3. Extend the abstract contract with lifecycle terminal outcomes and decision identity, or explicitly restrict its refinement domain.
4. Model the adapter alongside the source models and check the correspondence invariants.
5. Only then state and verify a refinement theorem. TLC simulation checking is evidence for the finite instance; a general theorem requires a proof in the chosen proof system and explicit assumptions.

## 8. Non-claims

This map does not prove that the existing models compose, that an adapter is implemented, that lifecycle approvals are governance authorization, or that a model-checked finite configuration is a general theorem. It does not adopt a normative phase/status mapping or change issue #41 decisions.

## 9. Related work

- [Abstract inter-model contract](intermodel-assurance-authority-contract-2026-11-30.md)
- [Metamodel semantic coverage audit](metamodel-semantic-coverage-audit.md)
- [R-269 — Refinement mappings and simulation](../references.md#r-269)

## 10. Executable adapter slice (candidate)

`formal/tla/GovCheckIntermodelAdapter.tla` and its finite configuration now check a typed bridge-state contract: the exact subject, assurance subject/status, authority principal/revision, governance revision, unique decision ID, and the decision snapshots bound into acceptance and application.

The adapter explicitly keeps authority revision and governance revision as separate domains, consumes decision IDs once within the bounded instance, and invalidates authorization/acceptance/application when the subject, authority, governance revision, assurance result, or decision is changed. The TLC workflow checks type correctness, decision binding, acceptance/application soundness, unresolved-assurance blocking, and append-only history.

**Scope limit:** this is an executable adapter contract, not yet a composition of the repository's Lifecycle, Assurance, Authority and GovernanceApplicability modules. It does not show that the concrete source models emit these typed values, nor that their transition systems simulate this adapter. In particular, governance publication position and lifecycle terminal outcomes remain unresolved RM-4/RM-6/RM-7 obligations. No general refinement theorem or policy adoption is claimed.

## 11. CI routing for the adapter

The adapter's TLC job is routed through the already-established lifecycle workflow rather than relying on a newly introduced `pull_request` workflow. Its model and configuration paths are included in both pull-request and main-push filters. The CI-routing policy model and category registry now classify these paths and assert adapter coverage; the lifecycle workflow change intentionally runs both lifecycle and adapter checks. This avoids treating the mere presence of a new workflow file in the PR as evidence that GitHub will execute it before merge.
