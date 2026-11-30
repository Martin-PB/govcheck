---------------------- MODULE GovCheckIntermodelAdapter ----------------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Subjects, Principals, AuthorityRevisions, GovernanceRevisions,
  DecisionIds, AssuranceStatuses,
  InitialSubject, InitialPrincipal, InitialAuthorityRevision,
  InitialGovernanceRevision, InitialAssuranceStatus,
  NoSubject, NoPrincipal, NoAuthorityRevision, NoGovernanceRevision,
  NoDecisionId, HistoryLimit

ASSUME Subjects # {}
ASSUME Principals # {}
ASSUME AuthorityRevisions # {}
ASSUME GovernanceRevisions # {}
ASSUME AuthorityRevisions \cap GovernanceRevisions = {}
ASSUME DecisionIds # {}
ASSUME NoSubject \notin Subjects
ASSUME NoPrincipal \notin Principals
ASSUME NoAuthorityRevision \notin AuthorityRevisions
ASSUME NoGovernanceRevision \notin GovernanceRevisions
ASSUME NoDecisionId \notin DecisionIds
ASSUME "Supported" \in AssuranceStatuses
ASSUME "Unknown" \in AssuranceStatuses
ASSUME InitialSubject \in Subjects
ASSUME InitialPrincipal \in Principals
ASSUME InitialAuthorityRevision \in AuthorityRevisions
ASSUME InitialGovernanceRevision \in GovernanceRevisions
ASSUME InitialAssuranceStatus \in AssuranceStatuses
ASSUME HistoryLimit \in Nat
ASSUME HistoryLimit >= 2

Phases == {"Proposed", "Reviewable", "Authorized", "Accepted", "Applied", "Stale"}
DecisionStates == {"None", "Authorized", "Revoked"}

VARIABLES
  subject, assuranceStatus, assuranceSubject,
  authorityPrincipal, authorityRevision, governanceRevision,
  decisionStatus, decisionId, decisionSubject, decisionPrincipal,
  decisionAuthorityRevision, decisionGovernanceRevision, usedDecisionIds,
  acceptedSubject, acceptedDecisionId, appliedSubject, appliedDecisionId,
  phase, history

vars == <<subject, assuranceStatus, assuranceSubject,
  authorityPrincipal, authorityRevision, governanceRevision,
  decisionStatus, decisionId, decisionSubject, decisionPrincipal,
  decisionAuthorityRevision, decisionGovernanceRevision, usedDecisionIds,
  acceptedSubject, acceptedDecisionId, appliedSubject, appliedDecisionId,
  phase, history>>

ClearAuthorization ==
  /\ decisionStatus' = "None"
  /\ decisionId' = NoDecisionId
  /\ decisionSubject' = NoSubject
  /\ decisionPrincipal' = NoPrincipal
  /\ decisionAuthorityRevision' = NoAuthorityRevision
  /\ decisionGovernanceRevision' = NoGovernanceRevision
  /\ acceptedSubject' = NoSubject
  /\ acceptedDecisionId' = NoDecisionId
  /\ appliedSubject' = NoSubject
  /\ appliedDecisionId' = NoDecisionId

Init ==
  /\ subject = InitialSubject
  /\ assuranceStatus = InitialAssuranceStatus
  /\ assuranceSubject = IF InitialAssuranceStatus = "Supported" THEN InitialSubject ELSE NoSubject
  /\ authorityPrincipal = InitialPrincipal
  /\ authorityRevision = InitialAuthorityRevision
  /\ governanceRevision = InitialGovernanceRevision
  /\ decisionStatus = "None"
  /\ decisionId = NoDecisionId
  /\ decisionSubject = NoSubject
  /\ decisionPrincipal = NoPrincipal
  /\ decisionAuthorityRevision = NoAuthorityRevision
  /\ decisionGovernanceRevision = NoGovernanceRevision
  /\ usedDecisionIds = {}
  /\ acceptedSubject = NoSubject
  /\ acceptedDecisionId = NoDecisionId
  /\ appliedSubject = NoSubject
  /\ appliedDecisionId = NoDecisionId
  /\ phase = IF InitialAssuranceStatus = "Supported" THEN "Reviewable" ELSE "Proposed"
  /\ history = <<"Genesis">>

PublishAssurance(status) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ status \in AssuranceStatuses
  /\ assuranceStatus' = status
  /\ assuranceSubject' = subject
  /\ ClearAuthorization
  /\ phase' = IF status = "Supported" THEN "Reviewable" ELSE "Stale"
  /\ history' = Append(history, "AssurancePublished")
  /\ UNCHANGED <<subject, authorityPrincipal, authorityRevision, governanceRevision, usedDecisionIds>>

Authorize(actor, id) ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Reviewable"
  /\ assuranceStatus = "Supported"
  /\ assuranceSubject = subject
  /\ actor = authorityPrincipal
  /\ id \in DecisionIds \ usedDecisionIds
  /\ decisionStatus \in {"None", "Revoked"}
  /\ decisionStatus' = "Authorized"
  /\ decisionId' = id
  /\ decisionSubject' = subject
  /\ decisionPrincipal' = actor
  /\ decisionAuthorityRevision' = authorityRevision
  /\ decisionGovernanceRevision' = governanceRevision
  /\ acceptedSubject' = NoSubject
  /\ acceptedDecisionId' = NoDecisionId
  /\ appliedSubject' = NoSubject
  /\ appliedDecisionId' = NoDecisionId
  /\ usedDecisionIds' = usedDecisionIds \cup {id}
  /\ phase' = "Authorized"
  /\ history' = Append(history, "Authorized")
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject,
                  authorityPrincipal, authorityRevision, governanceRevision>>

Accept ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Authorized"
  /\ decisionStatus = "Authorized"
  /\ decisionId \in DecisionIds
  /\ decisionSubject = subject
  /\ decisionPrincipal = authorityPrincipal
  /\ decisionAuthorityRevision = authorityRevision
  /\ decisionGovernanceRevision = governanceRevision
  /\ assuranceStatus = "Supported"
  /\ assuranceSubject = subject
  /\ acceptedSubject' = subject
  /\ acceptedDecisionId' = decisionId
  /\ phase' = "Accepted"
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject,
                  authorityPrincipal, authorityRevision, governanceRevision,
                  decisionStatus, decisionId, decisionSubject, decisionPrincipal,
                  decisionAuthorityRevision, decisionGovernanceRevision,
                  usedDecisionIds, appliedSubject, appliedDecisionId>>
  /\ history' = Append(history, "Accepted")

Apply ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Accepted"
  /\ acceptedSubject = subject
  /\ acceptedDecisionId = decisionId
  /\ decisionStatus = "Authorized"
  /\ decisionAuthorityRevision = authorityRevision
  /\ decisionGovernanceRevision = governanceRevision
  /\ appliedSubject' = acceptedSubject
  /\ appliedDecisionId' = acceptedDecisionId
  /\ phase' = "Applied"
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject,
                  authorityPrincipal, authorityRevision, governanceRevision,
                  decisionStatus, decisionId, decisionSubject, decisionPrincipal,
                  decisionAuthorityRevision, decisionGovernanceRevision,
                  usedDecisionIds, acceptedSubject, acceptedDecisionId>>
  /\ history' = Append(history, "Applied")

ChangeSubject(newSubject) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ newSubject \in Subjects
  /\ newSubject # subject
  /\ subject' = newSubject
  /\ assuranceStatus' = "Unknown"
  /\ assuranceSubject' = NoSubject
  /\ ClearAuthorization
  /\ phase' = "Stale"
  /\ history' = Append(history, "SubjectChanged")
  /\ UNCHANGED <<authorityPrincipal, authorityRevision, governanceRevision, usedDecisionIds>>

ChangeAuthority(newPrincipal, newRevision) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ newPrincipal \in Principals
  /\ newRevision \in AuthorityRevisions
  /\ <<newPrincipal, newRevision>> # <<authorityPrincipal, authorityRevision>>
  /\ authorityPrincipal' = newPrincipal
  /\ authorityRevision' = newRevision
  /\ ClearAuthorization
  /\ phase' = IF assuranceStatus = "Supported" /\ assuranceSubject = subject
               THEN "Reviewable" ELSE "Stale"
  /\ history' = Append(history, "AuthorityChanged")
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject, governanceRevision, usedDecisionIds>>

ChangeGovernance(newRevision) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ newRevision \in GovernanceRevisions
  /\ newRevision # governanceRevision
  /\ governanceRevision' = newRevision
  /\ ClearAuthorization
  /\ phase' = IF assuranceStatus = "Supported" /\ assuranceSubject = subject
               THEN "Reviewable" ELSE "Stale"
  /\ history' = Append(history, "GovernanceChanged")
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject,
                  authorityPrincipal, authorityRevision, usedDecisionIds>>

RevokeDecision ==
  /\ Len(history) < HistoryLimit
  /\ decisionStatus = "Authorized"
  /\ phase \in {"Authorized", "Accepted"}
  /\ decisionStatus' = "Revoked"
  /\ decisionId' = NoDecisionId
  /\ decisionSubject' = NoSubject
  /\ decisionPrincipal' = NoPrincipal
  /\ decisionAuthorityRevision' = NoAuthorityRevision
  /\ decisionGovernanceRevision' = NoGovernanceRevision
  /\ acceptedSubject' = NoSubject
  /\ acceptedDecisionId' = NoDecisionId
  /\ appliedSubject' = NoSubject
  /\ appliedDecisionId' = NoDecisionId
  /\ phase' = IF assuranceStatus = "Supported" /\ assuranceSubject = subject
               THEN "Reviewable" ELSE "Stale"
  /\ history' = Append(history, "DecisionRevoked")
  /\ UNCHANGED <<subject, assuranceStatus, assuranceSubject,
                  authorityPrincipal, authorityRevision, governanceRevision, usedDecisionIds>>

Next ==
  \/ \E status \in AssuranceStatuses : PublishAssurance(status)
  \/ \E actor \in Principals, id \in DecisionIds : Authorize(actor, id)
  \/ Accept
  \/ Apply
  \/ \E s \in Subjects : ChangeSubject(s)
  \/ \E p \in Principals, r \in AuthorityRevisions : ChangeAuthority(p, r)
  \/ \E r \in GovernanceRevisions : ChangeGovernance(r)
  \/ RevokeDecision

TypeOK ==
  /\ subject \in Subjects
  /\ assuranceStatus \in AssuranceStatuses
  /\ assuranceSubject \in Subjects \cup {NoSubject}
  /\ authorityPrincipal \in Principals
  /\ authorityRevision \in AuthorityRevisions
  /\ governanceRevision \in GovernanceRevisions
  /\ decisionStatus \in DecisionStates
  /\ decisionId \in DecisionIds \cup {NoDecisionId}
  /\ decisionSubject \in Subjects \cup {NoSubject}
  /\ decisionPrincipal \in Principals \cup {NoPrincipal}
  /\ decisionAuthorityRevision \in AuthorityRevisions \cup {NoAuthorityRevision}
  /\ decisionGovernanceRevision \in GovernanceRevisions \cup {NoGovernanceRevision}
  /\ usedDecisionIds \subseteq DecisionIds
  /\ acceptedSubject \in Subjects \cup {NoSubject}
  /\ acceptedDecisionId \in DecisionIds \cup {NoDecisionId}
  /\ appliedSubject \in Subjects \cup {NoSubject}
  /\ appliedDecisionId \in DecisionIds \cup {NoDecisionId}
  /\ phase \in Phases
  /\ history \in Seq(STRING)
  /\ Len(history) \in 1..HistoryLimit

RevisionDomainsDisjoint == AuthorityRevisions \cap GovernanceRevisions = {}

DecisionBinding ==
  decisionStatus = "Authorized" =>
    /\ decisionId \in DecisionIds
    /\ decisionId \in usedDecisionIds
    /\ decisionSubject = subject
    /\ decisionPrincipal = authorityPrincipal
    /\ decisionAuthorityRevision = authorityRevision
    /\ decisionGovernanceRevision = governanceRevision
    /\ assuranceStatus = "Supported"
    /\ assuranceSubject = subject

AcceptanceSoundness ==
  phase \in {"Accepted", "Applied"} =>
    /\ acceptedSubject = subject
    /\ acceptedDecisionId = decisionId
    /\ decisionStatus = "Authorized"
    /\ decisionAuthorityRevision = authorityRevision
    /\ decisionGovernanceRevision = governanceRevision

ApplicationSoundness ==
  phase = "Applied" =>
    /\ appliedSubject = acceptedSubject
    /\ appliedDecisionId = acceptedDecisionId

NoImplicitApplication ==
  phase # "Applied" =>
    /\ appliedSubject = NoSubject
    /\ appliedDecisionId = NoDecisionId

UnresolvedAssuranceBlocksAuthorization ==
  assuranceStatus # "Supported" =>
    /\ decisionStatus # "Authorized"
    /\ phase \notin {"Accepted", "Applied"}

NoStaleDecision ==
  decisionStatus = "Authorized" =>
    /\ decisionSubject = subject
    /\ decisionAuthorityRevision = authorityRevision
    /\ decisionGovernanceRevision = governanceRevision

HistoryExtendsPrevious ==
  /\ Len(history') >= Len(history)
  /\ SubSeq(history', 1, Len(history)) = history

HistoryAppendOnly == [][HistoryExtendsPrevious]_vars
NoUnexpectedNonterminalDeadlock ==
  Len(history) < HistoryLimit /\ phase # "Applied" => ENABLED Next

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []DecisionBinding
THEOREM Spec => []AcceptanceSoundness
THEOREM Spec => []ApplicationSoundness
THEOREM Spec => []NoImplicitApplication
THEOREM Spec => []UnresolvedAssuranceBlocksAuthorization
THEOREM Spec => []NoStaleDecision
THEOREM Spec => HistoryAppendOnly
THEOREM Spec => []NoUnexpectedNonterminalDeadlock

=============================================================================
