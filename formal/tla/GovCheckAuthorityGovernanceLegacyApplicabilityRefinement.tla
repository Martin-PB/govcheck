---------------- MODULE GovCheckAuthorityGovernanceLegacyApplicabilityRefinement ----------------
EXTENDS GovCheckAuthorityGovernanceComposition

LegacyGovernanceHistoryView ==
  [i \in 1..Len(governanceHistory) |->
    [revision |-> governanceHistory[i].revision,
     predecessor |-> governanceHistory[i].predecessor,
     authority |-> governanceHistory[i].authority,
     authorityRevision |-> governanceHistory[i].authorityRevision,
     effectivePosition |-> governanceHistory[i].effectivePosition,
     decision |-> IF governanceHistory[i].decision = NoDecision
                  THEN "NoDecision" ELSE governanceHistory[i].decision,
     kind |-> governanceHistory[i].kind]]

LegacyEvaluationView ==
  [i \in 1..Len(evaluations) |->
    [id |-> evaluations[i].id,
     candidate |-> evaluations[i].candidate,
     baseGovernance |-> evaluations[i].baseGovernance,
     resultingGovernance |-> evaluations[i].resultingGovernance,
     evaluatedAt |-> evaluations[i].evaluatedAt]]

LegacyDecisionView ==
  [i \in 1..Len(decisions) |->
    [id |-> decisions[i].id,
     evaluationId |-> decisions[i].evaluationId,
     candidate |-> decisions[i].candidate,
     governanceAtDecision |-> decisions[i].priorGovernance,
     resultingGovernance |-> decisions[i].resultingGovernance,
     actor |-> decisions[i].actor,
     authorityRevision |-> decisions[i].authorityRevision,
     decisionPosition |-> decisions[i].decisionPosition,
     outcome |-> "Authorized"]]

LegacyPendingPublication ==
  IF pendingDecision = NoDecision THEN "NoDecision" ELSE pendingDecision

LegacyGovernanceApplicability == INSTANCE GovCheckGovernanceApplicability WITH
  InitialAuthorityRevision <- InitialAuthorityRevision,
  HistoryLimit <- JournalLimit,
  governanceHistory <- LegacyGovernanceHistoryView,
  evaluations <- LegacyEvaluationView,
  decisions <- LegacyDecisionView,
  pendingPublication <- LegacyPendingPublication

FrozenNext ==
  \/ \E e \in EvaluationIds, c \in Candidates,
       r \in GovernanceRevisions \cup {NoRevision} : Evaluate(e, c, r)
  \/ \E e \in EvaluationIds, a \in Principals, d \in DecisionIds :
       Authorize(e, a, d)
  \/ PublishGovernance

FrozenSpec == Init /\ [][FrozenNext]_vars

CompositionRefinesLegacyApplicability == LegacyGovernanceApplicability!Spec

THEOREM FrozenSpec => CompositionRefinesLegacyApplicability

=============================================================================
