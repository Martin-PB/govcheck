# Integrating the authority/governance bridge into the component models

**Status:** proposed integration sequence; not yet adopted and not a refinement proof.  
**Date:** 2026-12-01  
**Related model:** [R-270](../references.md#r-270), the bounded position-bound bridge.

## 1. Problem statement

The bridge model now checks a shared logical journal, authority succession, immutable governance decisions, publication binding, cancellation, and correspondence between histories and journal events. The existing component models do not yet share those semantics:

- `GovCheckAuthority` has an append-only amendment history but no shared logical position.
- `GovCheckGovernanceApplicability` has its own `position` and governance history, but its `currentAuthority` is fixed at genesis.
- Governance decisions store the actor and governance revision, but not the authority revision.
- Authority and governance events are not represented in one common journal.

The bridge is therefore a candidate interface specification only. The following steps describe the smallest controlled integration path.

## 2. Required data additions

### 2.1 Authority amendment records

Add an explicit logical position to each Authority history record:

- `effectivePosition`;
- `revision`;
- `priorAuthority` and `nextAuthority`;
- `actor`;
- event identity or journal reference.

The genesis authority record occupies logical position 0. Every amendment consumes exactly one next journal position. Revision uniqueness and authority-chain continuity remain unchanged.

### 2.2 Governance decision records

Extend each governance decision with:

- `authorityAtDecision`;
- `authorityRevisionAtDecision`;
- `decisionPosition`;
- `governanceAtDecision`;
- `resultingGovernance`;
- candidate/evaluation and decision IDs already present.

The decision is immutable once appended. A decision's authority revision must be derived from the authority applicable at its recorded position, not copied from an unconstrained current variable.

### 2.3 Shared journal envelope

Define a common event record with:

- unique event ID and kind;
- contiguous logical position or explicit predecessor;
- actor;
- authority principal and revision when relevant;
- governance revision when relevant;
- decision ID when relevant;
- source-local event ID for traceability.

Git commit IDs may be retained as provenance/transport metadata, but they must not silently determine normative event order.

## 3. Synchronized transition semantics

### Authority amendment

The amendment action must atomically:

1. verify that the actor is the current authority;
2. allocate a fresh authority revision;
3. append the Authority history record;
4. append the journal event at the next logical position;
5. advance the shared position.

It must not rewrite earlier governance decisions or publication records.

### Governance authorization

Authorization must:

1. select the authority principal and revision applicable at the current logical position;
2. verify that the actor equals that principal;
3. verify the evaluated governance base is still current;
4. append an immutable decision with the authority and governance snapshots;
5. append the matching journal event at the same decision position.

The decision must not be retroactively rebound if the authority changes.

### Governance publication

Publication must require all of the following to remain current:

- decision actor/principal;
- authority revision;
- prior governance revision;
- authorized evaluation and resulting governance revision.

Publication appends the governance history and journal event at a later logical position. It does not become applicable at authorization time.

### Pending decision after authority succession

If authority changes after authorization but before publication, publication is disabled by the mismatch. The pending decision must be explicitly cancelled or superseded by a new decision. Cancellation is a new journal event; the original decision remains in history.

## 4. Position semantics

The existing GovernanceApplicability `position` increments for evaluation, authorization and publication. The integration must decide whether this variable becomes the shared journal position or whether a distinct `logicalPosition` is introduced.

Do not simply equate Authority history length with GovernanceApplicability position: the latter includes governance events that do not amend authority. Do not equate Git commit order with logical position.

A shared position must advance once per normative journal event. Each component may retain local sequence numbers, but every cross-model decision/publication must refer to the common logical position.

## 5. Cross-model invariants

The composed specification should check at least:

1. current authority/principal and revision equal the last Authority history record;
2. authority revisions are unique and the authority chain is continuous;
3. every authority amendment has exactly one matching journal event at the same position;
4. every governance decision has exactly one matching authorization journal event;
5. decision actor and authority revision equal the Authority projection at decision position;
6. every governance publication has exactly one matching journal event;
7. published governance is linked to its decision and prior revision;
8. the decision's authority/principal/revision remains identical at publication;
9. cancellation and publication outcomes are disjoint and correspond to journal events;
10. all component histories and the journal are append-only;
11. unknown/conflicting authority or position data blocks authorization/publication;
12. no publication is effective before its publication event.

## 6. Implementation order

1. Preserve the existing standalone Authority and GovernanceApplicability models as regression fixtures.
2. Introduce common event and position types in a new composition module; do not silently alter the semantics of either component.
3. Add authority revision and decision-position binding to the governance decision schema.
4. Implement authority succession as a synchronized transition in the composition.
5. Connect governance authorization/publication to the authority history projection.
6. Add the journal/history correspondence invariants.
7. Run TLC with succession-before-authorization, authorization-before-succession, cancellation, publication, revision reuse and stale governance cases.
8. Define the refinement mapping from the composed model to the adapter only after the component-to-composition relation is explicit.

## 7. Acceptance boundary

A successful TLC run on the bridge establishes only the properties of that finite bridge configuration. Integration is not complete until:

- the composition model actually uses or refines the component transition relations;
- each projection and synchronization assumption is explicit;
- TLC explores the composed model;
- the refinement mapping and its proof obligations are stated separately.

No current model or PR claims these conditions have already been met.

Related model: [R-270](../references.md#r-270). [French version](authority-governance-integration-migration-2026-12-01.fr.md).
