---------------- MODULE GovCheckAuthorityGovernanceRefinement ----------------
EXTENDS GovCheckAuthorityGovernanceComposition

BridgeDecisionView ==
  [i \in 1..Len(decisions) |->
    [id |-> decisions[i].id,
     actor |-> decisions[i].actor,
     authorityRevision |-> decisions[i].authorityRevision,
     priorGovernance |-> decisions[i].priorGovernance,
     resultingGovernance |-> decisions[i].resultingGovernance,
     decisionPosition |-> decisions[i].decisionPosition]]

BridgeJournalView ==
  [i \in 1..Len(journal) |->
    [position |-> journal[i].position,
     kind |-> journal[i].kind,
     actor |-> journal[i].actor,
     authority |-> journal[i].authority,
     authorityRevision |-> journal[i].authorityRevision,
     governanceRevision |-> journal[i].governanceRevision,
     decision |-> journal[i].decision]]

BridgeHistoryView ==
  [i \in 1..Len(journal) |-> journal[i].kind]

Bridge ==
  INSTANCE GovCheckAuthorityGovernancePositionBinding WITH
    decisions <- BridgeDecisionView,
    history <- BridgeHistoryView,
    journal <- BridgeJournalView

CompositionRefinesBridge ==
  Spec => Bridge!Spec

THEOREM Spec => CompositionRefinesBridge

=============================================================================
