-------------------- MODULE GovCheckIntermodelContract --------------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Subjects, Authorities, AuthorityRevisions, AssuranceStatuses,
  InitialSubject, InitialAuthority, InitialAuthorityRevision,
  InitialAssuranceStatus, NoSubject, NoAuthority, NoRevision, HistoryLimit

ASSUME Subjects # {}
ASSUME Authorities # {}
ASSUME AuthorityRevisions # {}
ASSUME NoSubject \notin Subjects
ASSUME NoAuthority \notin Authorities
ASSUME NoRevision \notin AuthorityRevisions
ASSUME "Supported" \in AssuranceStatuses
ASSUME "Unknown" \in AssuranceStatuses
ASSUME InitialSubject \in Subjects
ASSUME InitialAuthority \in Authorities
ASSUME InitialAuthorityRevision \in AuthorityRevisions
ASSUME InitialAssuranceStatus \in AssuranceStatuses
ASSUME HistoryLimit \in Nat
ASSUME HistoryLimit >= 2

Phases ==
  {"Proposed", "Evaluated", "Reviewable", "Authorized", "Accepted",
   "Applied", "Stale"}

DecisionStates == {"None", "Authorized", "Revoked"}

EventKinds ==
  {"Genesis", "Evaluated", "Authorized", "Accepted", "Applied",
   "SubjectChanged", "AuthorityChanged", "DecisionRevoked"}

EventRecord ==
  [kind : EventKinds,
   subject : Subjects \cup {NoSubject},
   actor : Authorities \cup {NoAuthority},
   authorityRevision : AuthorityRevisions \cup {NoRevision},
   assuranceStatus : AssuranceStatuses]

Event(kind, subject, actor, authorityRevision, assuranceStatus) ==
  [kind |-> kind,
   subject |-> subject,
   actor |-> actor,
   authorityRevision |-> authorityRevision,
   assuranceStatus |-> assuranceStatus]

GenesisRecord ==
  Event("Genesis", InitialSubject, InitialAuthority,
        InitialAuthorityRevision, InitialAssuranceStatus)

VARIABLES
  currentSubject, currentAuthority, currentAuthorityRevision,
  assuranceStatus, assuranceSubject,
  decisionStatus, decisionSubject, decisionAuthority, decisionAuthorityRevision,
  phase, acceptedSubject, appliedSubject, history

vars ==
  <<currentSubject, currentAuthority, currentAuthorityRevision,
    assuranceStatus, assuranceSubject,
    decisionStatus, decisionSubject, decisionAuthority, decisionAuthorityRevision,
    phase, acceptedSubject, appliedSubject, history>>

Init ==
  /\ currentSubject = InitialSubject
  /\ currentAuthority = InitialAuthority
  /\ currentAuthorityRevision = InitialAuthorityRevision
  /\ assuranceStatus = InitialAssuranceStatus
  /\ assuranceSubject =
       IF InitialAssuranceStatus = "Supported" THEN InitialSubject ELSE NoSubject
  /\ decisionStatus = "None"
  /\ decisionSubject = NoSubject
  /\ decisionAuthority = NoAuthority
  /\ decisionAuthorityRevision = NoRevision
  /\ phase = IF InitialAssuranceStatus = "Supported" THEN "Reviewable" ELSE "Proposed"
  /\ acceptedSubject = NoSubject
  /\ appliedSubject = NoSubject
  /\ history = <<GenesisRecord>>

Evaluate(status) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ status \in AssuranceStatuses
  /\ assuranceStatus' = status
  /\ assuranceSubject' = currentSubject
  /\ decisionStatus' = "None"
  /\ decisionSubject' = NoSubject
  /\ decisionAuthority' = NoAuthority
  /\ decisionAuthorityRevision' = NoRevision
  /\ acceptedSubject' = NoSubject
  /\ appliedSubject' = NoSubject
  /\ phase' = IF status = "Supported" THEN "Reviewable" ELSE "Evaluated"
  /\ history' = Append(history,
       Event("Evaluated", currentSubject, NoAuthority, NoRevision, status))
  /\ UNCHANGED <<currentSubject, currentAuthority, currentAuthorityRevision>>

Authorize(actor) ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Reviewable"
  /\ assuranceStatus = "Supported"
  /\ assuranceSubject = currentSubject
  /\ actor = currentAuthority
  /\ decisionStatus \in {"None", "Revoked"}
  /\ decisionStatus' = "Authorized"
  /\ decisionSubject' = currentSubject
  /\ decisionAuthority' = currentAuthority
  /\ decisionAuthorityRevision' = currentAuthorityRevision
  /\ acceptedSubject' = NoSubject
  /\ appliedSubject' = NoSubject
  /\ phase' = "Authorized"
  /\ history' = Append(history,
       Event("Authorized", currentSubject, actor,
             currentAuthorityRevision, assuranceStatus))
  /\ UNCHANGED <<currentSubject, currentAuthority, currentAuthorityRevision,
                 assuranceStatus, assuranceSubject>>

Accept ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Authorized"
  /\ decisionStatus = "Authorized"
  /\ decisionSubject = currentSubject
  /\ decisionAuthority = currentAuthority
  /\ decisionAuthorityRevision = currentAuthorityRevision
  /\ assuranceStatus = "Supported"
  /\ assuranceSubject = currentSubject
  /\ phase' = "Accepted"
  /\ acceptedSubject' = currentSubject
  /\ UNCHANGED <<currentSubject, currentAuthority, currentAuthorityRevision,
                 assuranceStatus, assuranceSubject, decisionStatus,
                 decisionSubject, decisionAuthority, decisionAuthorityRevision,
                 appliedSubject>>
  /\ history' = Append(history,
       Event("Accepted", currentSubject, decisionAuthority,
             decisionAuthorityRevision, assuranceStatus))

Apply ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Accepted"
  /\ acceptedSubject = currentSubject
  /\ decisionStatus = "Authorized"
  /\ decisionSubject = currentSubject
  /\ assuranceStatus = "Supported"
  /\ assuranceSubject = currentSubject
  /\ phase' = "Applied"
  /\ appliedSubject' = currentSubject
  /\ UNCHANGED <<currentSubject, currentAuthority, currentAuthorityRevision,
                 assuranceStatus, assuranceSubject, decisionStatus,
                 decisionSubject, decisionAuthority, decisionAuthorityRevision,
                 acceptedSubject>>
  /\ history' = Append(history,
       Event("Applied", currentSubject, decisionAuthority,
             decisionAuthorityRevision, assuranceStatus))

ChangeSubject(newSubject) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ newSubject \in Subjects
  /\ newSubject # currentSubject
  /\ currentSubject' = newSubject
  /\ assuranceStatus' = "Unknown"
  /\ assuranceSubject' = NoSubject
  /\ decisionStatus' = "None"
  /\ decisionSubject' = NoSubject
  /\ decisionAuthority' = NoAuthority
  /\ decisionAuthorityRevision' = NoRevision
  /\ phase' = "Stale"
  /\ acceptedSubject' = NoSubject
  /\ appliedSubject' = NoSubject
  /\ history' = Append(history,
       Event("SubjectChanged", newSubject, currentAuthority,
             currentAuthorityRevision, "Unknown"))
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision>>

ChangeAuthority(newAuthority, newRevision) ==
  /\ Len(history) < HistoryLimit
  /\ phase # "Applied"
  /\ newAuthority \in Authorities
  /\ newRevision \in AuthorityRevisions
  /\ <<newAuthority, newRevision>> # <<currentAuthority, currentAuthorityRevision>>
  /\ currentAuthority' = newAuthority
  /\ currentAuthorityRevision' = newRevision
  /\ decisionStatus' =
       IF decisionStatus = "Authorized" THEN "Revoked" ELSE decisionStatus
  /\ decisionSubject' =
       IF decisionStatus = "Authorized" THEN NoSubject ELSE decisionSubject
  /\ decisionAuthority' =
       IF decisionStatus = "Authorized" THEN NoAuthority ELSE decisionAuthority
  /\ decisionAuthorityRevision' =
       IF decisionStatus = "Authorized" THEN NoRevision ELSE decisionAuthorityRevision
  /\ acceptedSubject' = NoSubject
  /\ appliedSubject' = NoSubject
  /\ phase' =
       IF assuranceStatus = "Supported" /\ assuranceSubject = currentSubject
       THEN "Reviewable" ELSE "Evaluated"
  /\ history' = Append(history,
       Event("AuthorityChanged", currentSubject, newAuthority,
             newRevision, assuranceStatus))
  /\ UNCHANGED <<currentSubject, assuranceStatus, assuranceSubject>>

RevokeDecision ==
  /\ Len(history) < HistoryLimit
  /\ decisionStatus = "Authorized"
  /\ phase \in {"Authorized", "Accepted"}
  /\ decisionStatus' = "Revoked"
  /\ decisionSubject' = NoSubject
  /\ decisionAuthority' = NoAuthority
  /\ decisionAuthorityRevision' = NoRevision
  /\ acceptedSubject' = NoSubject
  /\ appliedSubject' = NoSubject
  /\ phase' =
       IF assuranceStatus = "Supported" /\ assuranceSubject = currentSubject
       THEN "Reviewable" ELSE "Evaluated"
  /\ history' = Append(history,
       Event("DecisionRevoked", currentSubject, currentAuthority,
             currentAuthorityRevision, assuranceStatus))
  /\ UNCHANGED <<currentSubject, currentAuthority, currentAuthorityRevision,
                 assuranceStatus, assuranceSubject>>

Next ==
  \/ \E status \in AssuranceStatuses : Evaluate(status)
  \/ \E actor \in Authorities : Authorize(actor)
  \/ Accept
  \/ Apply
  \/ \E subject \in Subjects : ChangeSubject(subject)
  \/ \E actor \in Authorities, revision \in AuthorityRevisions :
       ChangeAuthority(actor, revision)
  \/ RevokeDecision

TypeOK ==
  /\ currentSubject \in Subjects
  /\ currentAuthority \in Authorities
  /\ currentAuthorityRevision \in AuthorityRevisions
  /\ assuranceStatus \in AssuranceStatuses
  /\ assuranceSubject \in Subjects \cup {NoSubject}
  /\ decisionStatus \in DecisionStates
  /\ decisionSubject \in Subjects \cup {NoSubject}
  /\ decisionAuthority \in Authorities \cup {NoAuthority}
  /\ decisionAuthorityRevision \in AuthorityRevisions \cup {NoRevision}
  /\ phase \in Phases
  /\ acceptedSubject \in Subjects \cup {NoSubject}
  /\ appliedSubject \in Subjects \cup {NoSubject}
  /\ history \in Seq(EventRecord)
  /\ Len(history) \in 1..HistoryLimit
  /\ history[1] = GenesisRecord

AssuranceBinding ==
  phase \in {"Reviewable", "Authorized", "Accepted", "Applied"} =>
    /\ assuranceStatus = "Supported"
    /\ assuranceSubject = currentSubject

DecisionBinding ==
  decisionStatus = "Authorized" =>
    /\ phase \in {"Authorized", "Accepted", "Applied"}
    /\ decisionSubject = currentSubject
    /\ decisionAuthority = currentAuthority
    /\ decisionAuthorityRevision = currentAuthorityRevision
    /\ assuranceStatus = "Supported"
    /\ assuranceSubject = currentSubject

AcceptedSoundness ==
  phase \in {"Accepted", "Applied"} =>
    /\ acceptedSubject = currentSubject
    /\ decisionStatus = "Authorized"
    /\ decisionSubject = currentSubject
    /\ decisionAuthority = currentAuthority
    /\ decisionAuthorityRevision = currentAuthorityRevision
    /\ assuranceStatus = "Supported"
    /\ assuranceSubject = currentSubject

ApplicationSoundness ==
  phase = "Applied" =>
    /\ appliedSubject = currentSubject
    /\ appliedSubject = acceptedSubject

NoImplicitApplication ==
  phase # "Applied" => appliedSubject = NoSubject

UnresolvedAssuranceBlocksAuthorization ==
  assuranceStatus # "Supported" =>
    /\ decisionStatus # "Authorized"
    /\ phase \notin {"Accepted", "Applied"}

NoStaleDecision ==
  decisionStatus = "Authorized" =>
    /\ decisionSubject = currentSubject
    /\ assuranceSubject = currentSubject

HistoryExtendsPrevious ==
  /\ Len(history') >= Len(history)
  /\ SubSeq(history', 1, Len(history)) = history

HistoryAppendOnly == [][HistoryExtendsPrevious]_vars

NoUnexpectedNonterminalDeadlock ==
  Len(history) < HistoryLimit /\ phase # "Applied" => ENABLED Next

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AssuranceBinding
THEOREM Spec => []DecisionBinding
THEOREM Spec => []AcceptedSoundness
THEOREM Spec => []ApplicationSoundness
THEOREM Spec => []NoImplicitApplication
THEOREM Spec => []UnresolvedAssuranceBlocksAuthorization
THEOREM Spec => []NoStaleDecision
THEOREM Spec => HistoryAppendOnly
THEOREM Spec => []NoUnexpectedNonterminalDeadlock

=============================================================================
