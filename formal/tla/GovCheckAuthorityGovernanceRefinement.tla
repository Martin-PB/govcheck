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

Bridge ==
  INSTANCE GovCheckAuthorityGovernancePositionBinding WITH
    decisions <- BridgeDecisionView,
    journal <- BridgeJournalView

CompositionRefinesBridge == Bridge!Spec

=============================================================================


AuthorityHistoryView ==
  [i \in 1..Len(authorityHistory) |->
    IF i = 1
    THEN [actor |-> NoActor,
          priorAuthority |-> NoPrincipal,
          nextAuthority |-> authorityHistory[i].principal,
          revision |-> authorityHistory[i].revision,
          kind |-> "Genesis"]
    ELSE LET event == journal[authorityHistory[i].effectivePosition + 1]
         IN [actor |-> event.actor,
             priorAuthority |-> authorityHistory[i-1].principal,
             nextAuthority |-> authorityHistory[i].principal,
             revision |-> authorityHistory[i].revision,
             kind |-> "Amendment"]]

Authority ==
  INSTANCE GovCheckAuthority WITH
    InitialRevision <- InitialAuthorityRevision,
    Revisions <- AuthorityRevisions,
    HistoryLimit <- JournalLimit + 1,
    currentRevision <- currentAuthorityRevision,
    history <- AuthorityHistoryView

CompositionRefinesAuthority == Authority!Spec

