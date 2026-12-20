# Concrete inter-model composition: mapping and proof obligations

**Status:** research dossier; no composition or refinement theorem is claimed.  
**Date:** 2026-12-01  
**Scope:** `GovCheckLifecycle`, `GovCheckAssurance`, `GovCheckAuthority`, `GovCheckGovernanceApplicability`, and `GovCheckIntermodelAdapter`.

## 1. Purpose and boundary

The adapter model defines a typed inter-model contract. This dossier identifies what the existing concrete TLA+ models can supply to that contract, what they cannot yet supply, and which relations must be made explicit before a composed specification or refinement theorem is justified.

The models are separate specifications with separate constants, state spaces, and transition relations. Similar names or compatible-looking values do not establish identity, synchronization, simulation, or refinement. In particular, this dossier does not assert that the current models compose.

## 2. Adapter contract

The adapter's externally relevant tuple is:

`(subject, assuranceStatus, assuranceSubject, authorityPrincipal,
authorityRevision, governanceRevision, decisionStatus, decisionId,
decisionSubject, decisionPrincipal, decisionAuthorityRevision,
decisionGovernanceRevision, acceptedSubject, acceptedDecisionId,
appliedSubject, appliedDecisionId, phase)`.

The contract requires exact subject binding, a currently supported assurance result, authorization by the current authority principal, exact authority/governance revision binding at authorization and acceptance, explicit acceptance before application, and append-only event history. Authority and governance revision domains are explicitly disjoint in the adapter.

## 3. Candidate source mappings

| Adapter concept | Concrete source | Candidate mapping | Current limitation |
|---|---|---|---|
| `subject` | Lifecycle | Candidate identity, with base/spec context | Lifecycle's `candidateId` alone omits `baseId`, `governanceId`, and `specId`; a canonical subject constructor is needed. |
| `assuranceStatus` | Assurance | `ClaimStatus(RootClaim)` | Assurance has a richer status domain: Supported, Refuted, Conflict, Stale, Incomplete, Unsupported, NotRun, Unknown, NotIndependentlyReviewed. An explicit total abstraction is required. |
| `assuranceSubject` | Assurance + Lifecycle | Snapshot of candidate and relevant dependency versions | Assurance tracks dependency versions, not the Lifecycle tuple. A cross-model snapshot relation is missing. |
| `authorityPrincipal` | Authority | `currentAuthority` | A state projection is plausible, but must be synchronized with GovernanceApplicability's `currentAuthority`. |
| `authorityRevision` | Authority | `currentRevision` | Distinct from governance revisions; the adapter's disjointness assumption must be preserved in the composition. |
| `governanceRevision` | GovernanceApplicability | `currentGovernance` | Plausible direct projection; applicability is position-indexed and therefore needs a defined observation position. |
| `decisionStatus`, `decisionId` | GovernanceApplicability | Last authorized decision and its ID | Governance decisions are append-only records; the adapter has a current/revocable decision slot. A projection must specify how revocation and supersession are represented. |
| `decisionPrincipal` | GovernanceApplicability + Authority | Decision actor, checked against authority history at decision position | Governance currently checks its own authority history, not the separate Authority model's history. |
| `decisionAuthorityRevision` | Authority + GovernanceApplicability | Authority revision applicable at decision position | Governance decision records currently store the principal and governance revision, but no authority revision. |
| `decisionGovernanceRevision` | GovernanceApplicability | `governanceAtDecision` | Strong candidate mapping, provided the same logical position is used. |
| `Accepted` / `Applied` | Lifecycle | `phase` and accepted/applied tuple | Lifecycle has candidate application, while adapter application binds a subject and decision ID. A subject/decision projection is required. |
| `history` | All models | Product or tagged union of histories | The histories use different event schemas and clocks/positions. Concatenation is not justified; define a common event envelope and ordering relation. |

## 4. Model-specific observations

### 4.1 Lifecycle

Lifecycle has a four-component `CurrentTuple = <<baseId, candidateId, governanceId, specId>>`. Its evaluation and acceptance are bound to that tuple. Evidence publication invalidates the previous evaluation and approvals; input changes mark the evaluation stale and clear prior evidence and acceptance. Application is a separate transition and records the candidate ID.

This gives a useful lifecycle-side subject snapshot, but it does not identify a unique adapter `subject` without a canonical encoding of the full tuple. Lifecycle approvals are a set of authorized actors; they are not themselves an authority revision or governance authorization decision.

### 4.2 Assurance

Assurance's root claim status is derived from evidence freshness, revocation, outcomes, dependency versions, and independent review. `AcceptRoot` snapshots dependency versions, and changes, revocations, or expiry can invalidate acceptance.

The adapter's binary-friendly gate must not collapse adverse or unresolved assurance states into support. A conservative abstraction is:

- `Supported` only when `ClaimStatus(RootClaim) = "Supported"`;
- all other statuses map to a blocking status (at minimum `Unknown`, or a richer adapter status domain).

The assurance model's `accepted` boolean is a separate acceptance fact about the root claim, not proof that a Lifecycle candidate has been accepted or applied.

### 4.3 Authority

Authority maintains `currentAuthority`, `currentRevision`, and an append-only amendment history. Only the current authority can amend; revision identifiers are never reused; the chain is continuous.

This can supply the adapter's authority principal and revision. However, the composition must ensure that the authority visible to GovernanceApplicability at every decision position is derived from this same history, not from an independent unconstrained state variable.

### 4.4 Governance applicability

GovernanceApplicability maintains a position-indexed governance history, evaluations, decisions, and a pending publication. Authorization records the authority principal and governance revision at decision time; publication is a later transition and becomes effective at a later position.

Its `currentAuthority` is initialized from `RootPrincipal` and is not changed by any transition in this model. Consequently it does not currently model authority succession. The separate Authority model does. A composition must either:
1. make GovernanceApplicability's authority a derived projection of Authority history at each position; or
2. add a synchronized authority-amendment transition with a proven correspondence to Authority's amendment history.

Simply equating the two initial values is insufficient.

## 5. Required cross-model invariants

The following are candidate obligations, not established properties:

1. **Authority projection:** GovernanceApplicability's authority at every decision position equals the authority principal selected from the Authority history at that same logical position.
2. **Authority revision binding:** every governance decision is bound to the authority revision applicable at its decision position; the current decision record must expose or derive that revision.
3. **Governance projection:** the adapter's current governance revision equals the governance revision applicable at its observation position.
4. **Assurance subject binding:** an assurance result can be projected as supported only if its evidence snapshot covers the exact candidate subject and all required dependencies.
5. **Lifecycle subject binding:** Lifecycle evaluation/acceptance/application tuples map injectively to adapter subjects, or the loss of information is explicitly justified.
6. **Decision binding:** an adapter authorization refers to exactly one GovernanceApplicability decision, with matching candidate, principal, authority revision, and governance revision.
7. **Acceptance/application correspondence:** Lifecycle acceptance and application correspond to the adapter's acceptance and application events without conflating them.
8. **History correspondence:** each projected event preserves source identity, logical position, and predecessor relation; no event is silently reordered or discarded.
9. **Revision-domain separation:** authority revision identifiers and governance revision identifiers remain disjoint after serialization and projection.
10. **Failure-closed abstraction:** Conflict, Refuted, Stale, Incomplete, Unsupported, NotRun, Unknown, and NotIndependentlyReviewed cannot become a positive authorization input.

## 6. Position and history are the central unresolved interface

GovernanceApplicability has a logical `position`; Authority has an ordered append-only sequence but no explicit shared position; Lifecycle and Assurance use histories/time variables with different semantics. Git commit order must not be silently substituted for normative event order.

Before composition, define a logical journal envelope, at minimum:

- event identity and event kind;
- source model and source-local event identity;
- subject (when applicable);
- logical position or predecessor reference;
- authority principal and authority revision (when applicable);
- governance revision (when applicable);
- evidence/assurance snapshot identity (when applicable).

Then define a single transition relation that atomically or explicitly synchronizes the component transitions. The envelope must preserve each source model's local history and must not invent a total order where only a partial order is justified.

## 7. Recommended proof sequence

1. Define canonical subject and version/snapshot types without changing component semantics.
2. Define explicit total abstraction functions for Assurance statuses and component histories.
3. Resolve authority synchronization between Authority and GovernanceApplicability.
4. Add authority revision to governance decision records or define a proven derivation from Authority history.
5. Define the shared logical position/journal relation.
6. Construct the product state and synchronized transition relation.
7. Prove type correctness and the cross-model invariants above.
8. Only then state and check a refinement mapping from the product model to the adapter contract.
9. Retain counterexample exploration for mismatched positions, stale evidence, authority succession, governance publication, revocation, and attempted early application.

## 8. Non-claims

This dossier does not claim:
- that any existing component refines the adapter;
- that the four component models currently share one authority or journal;
- that a Cartesian product of their states is a valid composition;
- that the adapter is a theorem about the concrete repository implementation;
- that a successful TLC run on an isolated model proves cross-model correspondence.

## 9. Current bounded result and remaining gap

The first implementation slice now makes the legacy component's immutable authority principal and revision explicit. It also checks two deliberately restricted correspondences:

- the legacy GovernanceApplicability transition relation with the actual Authority component's genesis state, while authority amendments are frozen;
- the integrated authority/governance candidate, restricted to evaluation, authorization and publication traces with no authority amendment or decision cancellation, mapped to the legacy applicability specification.

The second check is a bounded refinement result for the configured finite abstraction, not a full component composition. See §10 for its exact restrictions and result.

The remaining structural gap is succession: a successor-capable product must synchronize Authority amendments with GovernanceApplicability's authority state and preserve the common logical position. It must not infer that relation from equal initial values or from the frozen-authority result.

## 10. Bounded refinement to legacy GovernanceApplicability

`formal/tla/GovCheckAuthorityGovernanceLegacyApplicabilityRefinement.tla` defines projections for governance history, evaluations, decisions and pending publication from the integrated Authority/Governance model into the legacy `GovCheckGovernanceApplicability` state. The checked sub-specification retains only `Evaluate`, `Authorize` and `PublishGovernance`; it excludes `AmendAuthority` and `CancelPendingDecision`.

The finite configuration uses a singleton decision-ID set. This is necessary because the legacy component chooses its decision ID with deterministic TLA+ `CHOOSE`, whereas the integrated candidate exposes the decision ID as a nondeterministic action parameter. The result therefore does not establish equivalence for arbitrary ID allocation or for cancellation.

On the configured run, SANY and TLC succeeded: 10,273 states generated, 8,947 distinct states explored, no counterexample. TLC checked the temporal refinement property only for this finite configuration. The result does not cover authority succession, cancellation, the standalone Authority transition relation, Assurance/Lifecycle composition, an implementation adapter or repository enforcement.

A separate `GovCheckGovernanceApplicabilityAuthorityBinding` product check uses the standalone Authority model's genesis state with the legacy GovernanceApplicability transitions frozen to that authority revision; it explored 453 distinct states without a counterexample. That result checks the revision binding under the same immutable-authority boundary, not succession.

## Related dossier

- [Version française](concrete-intermodel-composition-2026-12-01.fr.md)
