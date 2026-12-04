---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBinding ----------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Principals, RootPrincipal, AuthorityRevisions, InitialAuthorityRevision,
  NoActor, NoPrincipal, AuthorityHistoryLimit,
  InitialGovernanceRevision, GovernanceRevisions, Candidates,
  EvaluationIds, DecisionIds, GovernanceHistoryLimit

VARIABLES authorityCurrent, authorityCurrentRevision, authorityHistory,
  governanceCurrentAuthority, governanceCurrentRevision, governancePosition,
  governanceHistory, governanceEvaluations, governanceDecisions, governancePendingPublication

AuthorityModel == INSTANCE GovCheckAuthority WITH
  currentAuthority <- authorityCurrent,
  currentRevision <- authorityCurrentRevision,
  history <- authorityHistory,
  Principals <- Principals,
  RootPrincipal <- RootPrincipal,
  InitialRevision <- InitialAuthorityRevision,
  Revisions <- AuthorityRevisions,
  NoActor <- NoActor,
  NoPrincipal <- NoPrincipal,
  HistoryLimit <- AuthorityHistoryLimit

GovernanceModel == INSTANCE GovCheckGovernanceApplicability WITH
  Principals <- Principals,
  RootPrincipal <- RootPrincipal,
  InitialGovernanceRevision <- InitialGovernanceRevision,
  GovernanceRevisions <- GovernanceRevisions,
  Candidates <- Candidates,
  EvaluationIds <- EvaluationIds,
  DecisionIds <- DecisionIds,
  InitialAuthorityRevision <- InitialAuthorityRevision,
  HistoryLimit <- GovernanceHistoryLimit,
  currentAuthority <- governanceCurrentAuthority,
  currentGovernance <- governanceCurrentRevision,
  position <- governancePosition,
  governanceHistory <- governanceHistory,
  evaluations <- governanceEvaluations,
  decisions <- governanceDecisions,
  pendingPublication <- governancePendingPublication

vars == <<authorityCurrent, authorityCurrentRevision, authorityHistory,
  governanceCurrentAuthority, governanceCurrentRevision, governancePosition,
  governanceHistory, governanceEvaluations, governanceDecisions, governancePendingPublication>>

Init ==
  /\ AuthorityModel!Init
  /\ GovernanceModel!Init

Next ==
  /\ GovernanceModel!Next
  /\ UNCHANGED AuthorityModel!vars

TypeOK ==
  /\ AuthorityModel!TypeOK
  /\ GovernanceModel!TypeOK

AuthorityFrozen ==
  /\ authorityCurrent = RootPrincipal
  /\ authorityCurrentRevision = InitialAuthorityRevision
  /\ authorityHistory = <<AuthorityModel!GenesisRecord>>

DecisionAuthorityRevisionBinding ==
  \A i \in 1..Len(governanceDecisions) :
    GovernanceModel!decisions[i].authorityRevision = AuthorityModel!currentRevision

PublicationAuthorityRevisionBinding ==
  \A i \in 1..Len(governanceHistory) :
    GovernanceModel!governanceHistory[i].authorityRevision = AuthorityModel!currentRevision

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AuthorityFrozen
THEOREM Spec => []DecisionAuthorityRevisionBinding
THEOREM Spec => []PublicationAuthorityRevisionBinding

=============================================================================
