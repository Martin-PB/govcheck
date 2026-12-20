---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBinding ----------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Principals, RootPrincipal, AuthorityRevisions, InitialAuthorityRevision,
  NoActor, NoPrincipal, AuthorityHistoryLimit,
  InitialGovernanceRevision, GovernanceRevisions, Candidates,
  EvaluationIds, DecisionIds, GovernanceHistoryLimit

VARIABLES currentAuthority, currentRevision, history,
  currentGovernance, position, governanceHistory, evaluations, decisions,
  pendingPublication

AuthorityModel == INSTANCE GovCheckAuthority WITH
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
  HistoryLimit <- GovernanceHistoryLimit

vars == <<currentAuthority, currentRevision, history,
  currentGovernance, position, governanceHistory, evaluations, decisions,
  pendingPublication>>

Init ==
  /\ AuthorityModel!Init
  /\ GovernanceModel!Init

Next ==
  /\ GovernanceModel!Next
  /\ UNCHANGED <<currentAuthority, currentRevision, history>>

TypeOK ==
  /\ AuthorityModel!TypeOK
  /\ GovernanceModel!TypeOK

AuthorityFrozen ==
  /\ currentAuthority = RootPrincipal
  /\ currentRevision = InitialAuthorityRevision
  /\ history = <<AuthorityModel!GenesisRecord>>

DecisionAuthorityRevisionBinding ==
  \A i \in 1..Len(decisions) :
    decisions[i].authorityRevision = currentRevision

PublicationAuthorityRevisionBinding ==
  \A i \in 1..Len(governanceHistory) :
    governanceHistory[i].authorityRevision = currentRevision

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AuthorityFrozen
THEOREM Spec => []DecisionAuthorityRevisionBinding
THEOREM Spec => []PublicationAuthorityRevisionBinding

=============================================================================
