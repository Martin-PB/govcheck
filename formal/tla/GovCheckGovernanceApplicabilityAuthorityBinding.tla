---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBinding ----------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Principals, RootPrincipal, AuthorityRevisions, InitialAuthorityRevision,
  NoActor, NoPrincipal, AuthorityHistoryLimit,
  InitialGovernanceRevision, GovernanceRevisions, Candidates,
  EvaluationIds, DecisionIds, GovernanceHistoryLimit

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

vars == <<AuthorityModel!vars, GovernanceModel!vars>>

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
  /\ AuthorityModel!currentAuthority = RootPrincipal
  /\ AuthorityModel!currentRevision = InitialAuthorityRevision
  /\ AuthorityModel!history = <<AuthorityModel!GenesisRecord>>

DecisionAuthorityRevisionBinding ==
  \A i \in 1..Len(GovernanceModel!decisions) :
    GovernanceModel!decisions[i].authorityRevision = AuthorityModel!currentRevision

PublicationAuthorityRevisionBinding ==
  \A i \in 1..Len(GovernanceModel!governanceHistory) :
    GovernanceModel!governanceHistory[i].authorityRevision = AuthorityModel!currentRevision

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AuthorityFrozen
THEOREM Spec => []DecisionAuthorityRevisionBinding
THEOREM Spec => []PublicationAuthorityRevisionBinding

=============================================================================
