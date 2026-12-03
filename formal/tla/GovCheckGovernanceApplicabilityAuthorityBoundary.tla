---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBoundary ----------------
EXTENDS GovCheckAuthorityGovernanceComposition

CONSTANTS
  SuccessorPrincipal, SuccessorAuthorityRevision,
  WitnessEvaluationId, WitnessCandidate, WitnessGovernanceRevision, WitnessDecisionId

ASSUME SuccessorPrincipal \in Principals
ASSUME SuccessorAuthorityRevision \in AuthorityRevisions
ASSUME WitnessEvaluationId \in EvaluationIds
ASSUME WitnessCandidate \in Candidates
ASSUME WitnessGovernanceRevision \in GovernanceRevisions
ASSUME WitnessDecisionId \in DecisionIds

VARIABLE witnessPhase
wvars == <<vars, witnessPhase>>

WitnessInit ==
  /\ Init
  /\ witnessPhase = 0

WitnessNext ==
  \/ /\ witnessPhase = 0
     /\ AmendAuthority(RootPrincipal, SuccessorPrincipal, SuccessorAuthorityRevision)
     /\ witnessPhase' = 1
  \/ /\ witnessPhase = 1
     /\ Evaluate(WitnessEvaluationId, WitnessCandidate, WitnessGovernanceRevision)
     /\ witnessPhase' = 2
  \/ /\ witnessPhase = 2
     /\ Authorize(WitnessEvaluationId, SuccessorPrincipal, WitnessDecisionId)
     /\ witnessPhase' = 3
  \/ /\ witnessPhase = 3
     /\ PublishGovernance
     /\ witnessPhase' = 4
  \/ /\ witnessPhase = 4
     /\ UNCHANGED wvars

WitnessSpec ==
  /\ WitnessInit
  /\ [][WitnessNext]_wvars
  /\ WF_wvars(WitnessNext)

LegacyGovernanceAuthorityMismatchReachable ==
  <> (currentAuthority # RootPrincipal
      /\ \E decisionIndex \in 1..Len(decisions) : decisions[decisionIndex].actor # RootPrincipal
      /\ \E publicationIndex \in 2..Len(governanceHistory) :
           governanceHistory[publicationIndex].authority # RootPrincipal)

=============================================================================
