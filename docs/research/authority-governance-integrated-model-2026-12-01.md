# Integrated authority/governance transition model

**Status:** integrated specification candidate; not a product/refinement of the existing component modules.  
**Date:** 2026-12-01  
**Model:** `formal/tla/GovCheckAuthorityGovernanceComposition.tla`.

## Purpose

The position-bound bridge ([R-270](../references.md#r-270)) models authority succession and governance decision binding but abstracts away the evaluation record. This model adds a bounded governance evaluation/authorization/publication lifecycle to the same synchronized authority/journal semantics.

It is intended to expose the complete authority-to-governance decision path in one transition system before attempting a formal product of the existing modules.

## Included state and transitions

The model includes:

- append-only authority principal/revision history;
- append-only governance revision history;
- evaluation records bound to candidate, base governance and resulting governance;
- immutable authorization records bound to the evaluation, actor, authority revision, governance revisions and decision position;
- a single logical journal with continuous positions;
- authority amendment, evaluation, authorization, publication and cancellation transitions.

Authority amendments and governance events consume the same logical position. Publication requires the authorized actor and authority revision to remain current, as well as the prior governance revision. If authority changes after authorization, publication is disabled; the pending decision must be explicitly cancelled.

## Checked invariants

The TLC configuration checks type correctness, current/history correspondence, uniqueness of authority and governance revisions, separation of revision domains, decision-time authority projection, evaluation/decision binding, publication binding to the same authority and predecessor governance revision, and correspondence between each evaluation/decision/history record and its journal event. It also checks continuous journal positions, mutually exclusive publication/cancellation outcomes and append-only histories.

## Scope boundary

This module is a standalone integrated specification candidate. It does **not** import or instantiate `GovCheckAuthority` or `GovCheckGovernanceApplicability`, and does not prove that their existing transition relations refine this model. The evaluation model is simplified: evidence freshness, assurance status, revocation, conflict/unknown semantics and Lifecycle application are not included.

A successful TLC run applies only to the finite configuration. A candidate state projection from this integrated model to the position-bound bridge is defined in [R-272](../references.md#r-272), with a TLC temporal-property check configured. This does not relate the existing standalone component modules to this integrated model. The next step remains a synchronized product that reuses or refines the actual component transition relations, with standalone component models retained as regression checks.

Catalogue entry: [R-271](../references.md#r-271). [French version](authority-governance-integrated-model-2026-12-01.fr.md).
