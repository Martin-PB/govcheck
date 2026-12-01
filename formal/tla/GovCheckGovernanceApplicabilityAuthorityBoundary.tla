---------------- MODULE GovCheckGovernanceApplicabilityAuthorityBoundary ----------------
EXTENDS GovCheckAuthorityGovernanceComposition

VARIABLE witnessPhase
wvars == <<vars, witnessPhase>>

WitnessInit ==
  /\ Init
  /\ witnessPhase = 0

WitnessNext ==
  \/ /\ witnessPhase = 0
     /\ AmendAuthority(RootPrincipal, bob, authority1)
     /\ witnessPhase' = 1
  \/ /\ witnessPhase = 1
     /\ Evaluate(eval0, candidate0, governance1)
     /\ witnessPhase' = 2
  \/ /\ witnessPhase = 2
     /\ Authorize(eval0, bob, decision0)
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
      /\ \E i \in 1..Len(decisions) : decisions[i].actor # RootPrincipal
      /\ \E i \in 2..Len(governanceHistory) :
           governanceHistory[i].authority # RootPrincipal)

=============================================================================
