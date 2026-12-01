---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBoundary ----------------
EXTENDS GovCheckAuthorityGovernanceComposition

LegacyComponentAuthority == RootPrincipal

CurrentAuthorityMismatch ==
  currentAuthority # LegacyComponentAuthority

DecisionActorMismatch ==
  \E i \in 1..Len(decisions) :
    decisions[i].actor # LegacyComponentAuthority

PublishedAuthorityMismatch ==
  \E i \in 2..Len(governanceHistory) :
    governanceHistory[i].authority # LegacyComponentAuthority

CancelledOutcomeReachable ==
  cancelledDecisionIds # {}

SuccessorPublicationWitness ==
  <> (CurrentAuthorityMismatch /\ DecisionActorMismatch /\ PublishedAuthorityMismatch)

SuccessorCancellationWitness ==
  <> (CurrentAuthorityMismatch /\ CancelledOutcomeReachable)

=============================================================================
