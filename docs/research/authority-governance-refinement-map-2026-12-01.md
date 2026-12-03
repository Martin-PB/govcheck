# Refinement mapping: integrated authority/governance model to position-bound bridge

**Status:** explicit candidate refinement mapping; its temporal property is configured for TLC validation. Scope is limited to the two GovCheck specifications named here.  
**Date:** 2026-12-01  
**Source model:** [R-272](../references.md#r-272).

## 1. Abstract target

The target is [R-270](../references.md#r-270), `GovCheckAuthorityGovernancePositionBinding`, extended with an abstract `RecordEvaluation` event. Evaluation details are intentionally abstracted away, but the event consumes one shared journal position and preserves the event kind.

The concrete source is [R-271](../references.md#r-271), `GovCheckAuthorityGovernanceComposition`, which adds evaluation identity, candidate, base/resulting governance revisions and the evaluation-to-decision binding.

## 2. State projection

The refinement module uses an explicit projection:

- authority principal, authority revision, authority history, governance revision/history, position, pending decision, cancelled/published decision IDs are identity projections;
- each concrete decision is projected to the bridge record `<<id, actor, authorityRevision, priorGovernance, resultingGovernance, decisionPosition>>`;
- each concrete journal event is projected to the bridge event envelope `<<position, kind, actor, authority, authorityRevision, governanceRevision, decision>>`;
- bridge `history` is projected from the ordered journal event kinds;
- evaluation records are hidden state.

The projection preserves logical positions and does not use Git commit order.

## 3. Simulation correspondence

The concrete evaluation transition maps to bridge `RecordEvaluation`. Authority amendment, governance authorization, publication and cancellation map to their bridge transitions. Additional evaluation fields are hidden; the decision and journal projections retain the fields required by the abstract contract.

The refinement module defines `CompositionRefinesBridge == Bridge!Spec`, and the TLC configuration checks that property while the concrete composition `Spec` is the model being explored. TLC therefore checks that every explored concrete behavior, after projection, satisfies the bridge specification including its transition relation and stuttering allowance. The implication is supplied by the model-checking setup (`Spec` as the checked specification), rather than written as a temporal implication containing an action formula.

## 4. Limits

This refinement is only from the integrated candidate model to the position-bound bridge model. It does not prove that the existing standalone `GovCheckAuthority` or `GovCheckGovernanceApplicability` modules refine the integrated candidate. It also does not establish a refinement to the inter-model adapter or repository implementation.

The mapping and its finite TLC check are not an unbounded theorem. The concrete component-to-composition relation remains a separate obligation.

Catalogue entry: [R-272](../references.md#r-272). [French version](authority-governance-refinement-map-2026-12-01.fr.md).

## 5. Additional component mapping: Authority

The same refinement module projects the integrated authority history to the existing `GovCheckAuthority` component:

- the current principal is identity-mapped;
- `currentAuthorityRevision` maps to the component's `currentRevision`;
- each genesis/amendment history entry is reconstructed into the component record shape;
- the amendment actor is taken from the matching shared-journal event, and the prior principal from the previous authority-history entry.

The property `CompositionRefinesAuthority == Authority!Spec` is configured alongside the bridge property. This checks that governance/evaluation events stutter in the Authority abstraction and authority amendments preserve the component's transition semantics.

This is still a bounded model check. It does not yet relate the existing GovernanceApplicability component to the integrated model.
