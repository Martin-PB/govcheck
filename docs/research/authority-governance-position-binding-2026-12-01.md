# Position-bound authority and governance decision model

**Status:** bounded executable bridge model; not a composition or refinement of the existing component models.  
**Date:** 2026-12-01

## Motivation

The Authority model represents authority succession through an append-only history of principal/revision pairs. GovernanceApplicability independently records the authority principal at governance publication, but its `currentAuthority` does not change and its decisions do not record an Authority revision. Equal genesis principals do not establish synchronization after succession.

This model makes the missing interface explicit: a shared logical journal position, an authority history indexed by effective position, and immutable governance decision records that capture the authority principal and revision at decision time.

## State and transitions

The model includes:

- an append-only authority history with unique revisions and effective positions;
- an append-only governance history with predecessor, effective position, authority principal/revision and decision ID;
- immutable authorization records binding actor, authority revision, prior governance revision, resulting revision and decision position;
- a single bounded journal whose event positions are continuous;
- explicit publication and cancellation of pending governance decisions.

Authority amendments require the current authority principal and a fresh authority revision. Governance authorization requires the current principal and records the current authority revision. Publication is permitted only while the decision's principal, authority revision and prior governance revision remain current. If authority changes between authorization and publication, publication is blocked and the pending decision may be cancelled; it cannot be silently rebound.

## Properties checked

The TLC configuration checks type correctness, current-state/history correspondence, unique authority and governance revisions, continuous histories, decision-time authority binding, publication binding, pending-decision consistency, disjoint cancellation/publication outcomes, continuous journal positions and append-only histories.

## Scope and limitations

This is a deliberately small bridge model to test the proposed synchronization semantics. It is not a product of the existing `GovCheckAuthority` and `GovCheckGovernanceApplicability` modules, and does not import or refine either module. It abstracts away evaluation, evidence, candidate identity, Lifecycle, Assurance, adapters, and concrete repository implementation.

The bounded TLC run explores only the constants in the accompanying configuration. A successful run establishes the checked properties for this finite model, not an unbounded theorem or a concrete implementation guarantee.

## Next refinement

If the model checks successfully, the next step is to compare each transition and record field with the existing component specifications and define a relation between this bridge state and their states. Only after that relation is explicit should a product specification or refinement theorem be attempted.

## Related dossier

- [Version française](authority-governance-position-binding-2026-12-01.fr.md)

Catalogue entry: [R-270](../references.md#r-270).


The model also checks bidirectional correspondence between the common journal and each authority amendment, governance authorization, governance publication, and cancellation outcome. Each history record must have a matching journal event at the same logical position, with the relevant actor, authority/governance revision and decision identity. The sets of published and cancelled decision IDs are derived consistently from the histories/journal.
