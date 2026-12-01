---------------- MODULE GovCheckAuthorityGovernancePositionBinding ----------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Principals, RootPrincipal, AuthorityRevisions, InitialAuthorityRevision,
  GovernanceRevisions, InitialGovernanceRevision, DecisionIds,
  NoActor, NoPrincipal, NoAuthorityRevision, NoGovernanceRevision,
  NoDecision, JournalLimit

ASSUME RootPrincipal \in Principals
ASSUME InitialAuthorityRevision \in AuthorityRevisions
ASSUME InitialGovernanceRevision \in GovernanceRevisions
ASSUME JournalLimit >= 3

VARIABLES
  currentAuthority, currentAuthorityRevision, authorityHistory,
  currentGovernance, governanceHistory, position,
  decisions, pendingDecision, cancelledDecisionIds, publishedDecisionIds,
  journal

vars == <<currentAuthority, currentAuthorityRevision, authorityHistory,
  currentGovernance, governanceHistory, position,
  decisions, pendingDecision, cancelledDecisionIds, publishedDecisionIds,
  journal>>

AuthorityGenesis ==
  [ principal |-> RootPrincipal,
    revision |-> InitialAuthorityRevision,
    effectivePosition |-> 0,
    kind |-> "Genesis" ]

GovernanceGenesis ==
  [ revision |-> InitialGovernanceRevision,
    predecessor |-> "NoRevision",
    authority |-> RootPrincipal,
    authorityRevision |-> InitialAuthorityRevision,
    effectivePosition |-> 0,
    decision |-> NoDecision,
    kind |-> "Genesis" ]

GenesisEvent ==
  [ position |-> 0,
    kind |-> "Genesis",
    actor |-> NoActor,
    authority |-> RootPrincipal,
    authorityRevision |-> InitialAuthorityRevision,
    governanceRevision |-> InitialGovernanceRevision,
    decision |-> NoDecision ]

Init ==
  /\ currentAuthority = RootPrincipal
  /\ currentAuthorityRevision = InitialAuthorityRevision
  /\ authorityHistory = <<AuthorityGenesis>>
  /\ currentGovernance = InitialGovernanceRevision
  /\ governanceHistory = <<GovernanceGenesis>>
  /\ position = 0
  /\ decisions = <<>>
  /\ pendingDecision = NoDecision
  /\ cancelledDecisionIds = {}
  /\ publishedDecisionIds = {}
  /\ journal = <<GenesisEvent>>

ApplicableAuthorityIndex(atPosition) ==
  CHOOSE i \in 1..Len(authorityHistory) :
    /\ authorityHistory[i].effectivePosition <= atPosition
    /\ \A j \in 1..Len(authorityHistory) :
         authorityHistory[j].effectivePosition <= atPosition => i >= j

ApplicableAuthority(atPosition) ==
  authorityHistory[ApplicableAuthorityIndex(atPosition)].principal

ApplicableAuthorityRevision(atPosition) ==
  authorityHistory[ApplicableAuthorityIndex(atPosition)].revision

AvailableDecisionIds ==
  DecisionIds \ {decisions[i].id : i \in 1..Len(decisions)}

AppendEvent(event) ==
  journal' = Append(journal, event)

RecordEvaluation ==
  /\ position < JournalLimit
  /\ history' = Append(history, "Evaluated")
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "Evaluated",
        actor |-> NoActor,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance,
        decision |-> NoDecision])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, decisions, pendingDecision,
                 cancelledDecisionIds, publishedDecisionIds>>

AmendAuthority(actor, nextPrincipal, nextRevision) ==
  /\ position < JournalLimit
  /\ actor = currentAuthority
  /\ nextPrincipal \in Principals
  /\ nextRevision \in AuthorityRevisions
  /\ nextRevision \notin {authorityHistory[i].revision : i \in 1..Len(authorityHistory)}
  /\ <<nextPrincipal, nextRevision>> # <<currentAuthority, currentAuthorityRevision>>
  /\ currentAuthority' = nextPrincipal
  /\ currentAuthorityRevision' = nextRevision
  /\ authorityHistory' = Append(authorityHistory,
       [principal |-> nextPrincipal,
        revision |-> nextRevision,
        effectivePosition |-> position + 1,
        kind |-> "Amendment"])
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "AuthorityAmended",
        actor |-> actor,
        authority |-> nextPrincipal,
        authorityRevision |-> nextRevision,
        governanceRevision |-> currentGovernance,
        decision |-> NoDecision])
  /\ UNCHANGED <<currentGovernance, governanceHistory, decisions,
                 pendingDecision, cancelledDecisionIds, publishedDecisionIds>>

AuthorizeGovernance(actor, id, nextGovernance) ==
  /\ position < JournalLimit
  /\ pendingDecision = NoDecision
  /\ AvailableDecisionIds # {}
  /\ id \in AvailableDecisionIds
  /\ actor = currentAuthority
  /\ nextGovernance \in GovernanceRevisions
  /\ nextGovernance # currentGovernance
  /\ nextGovernance \notin {governanceHistory[i].revision : i \in 1..Len(governanceHistory)}
  /\ decisions' = Append(decisions,
       [id |-> id,
        actor |-> actor,
        authorityRevision |-> currentAuthorityRevision,
        priorGovernance |-> currentGovernance,
        resultingGovernance |-> nextGovernance,
        decisionPosition |-> position + 1])
  /\ pendingDecision' = id
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "GovernanceAuthorized",
        actor |-> actor,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance,
        decision |-> id])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, cancelledDecisionIds,
                 publishedDecisionIds>>

PublishGovernance ==
  /\ position < JournalLimit
  /\ pendingDecision # NoDecision
  /\ pendingDecision \in {decisions[i].id : i \in 1..Len(decisions)}
  /\ pendingDecision \notin cancelledDecisionIds
  /\ pendingDecision \notin publishedDecisionIds
  /\ LET d == decisions[CHOOSE i \in 1..Len(decisions) : decisions[i].id = pendingDecision]
     IN
       /\ d.actor = currentAuthority
       /\ d.authorityRevision = currentAuthorityRevision
       /\ d.priorGovernance = currentGovernance
       /\ d.decisionPosition < position + 1
       /\ governanceHistory' = Append(governanceHistory,
            [revision |-> d.resultingGovernance,
             predecessor |-> currentGovernance,
             authority |-> currentAuthority,
             authorityRevision |-> currentAuthorityRevision,
             effectivePosition |-> position + 1,
             decision |-> d.id,
             kind |-> "Amendment"])
       /\ currentGovernance' = d.resultingGovernance
       /\ publishedDecisionIds' = publishedDecisionIds \cup {d.id}
  /\ pendingDecision' = NoDecision
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "GovernancePublished",
        actor |-> currentAuthority,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance',
        decision |-> pendingDecision])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 decisions, cancelledDecisionIds>>

CancelPendingDecision ==
  /\ position < JournalLimit
  /\ pendingDecision # NoDecision
  /\ pendingDecision \notin publishedDecisionIds
  /\ cancelledDecisionIds' = cancelledDecisionIds \cup {pendingDecision}
  /\ pendingDecision' = NoDecision
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "GovernanceDecisionCancelled",
        actor |-> currentAuthority,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance,
        decision |-> pendingDecision])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, decisions,
                 publishedDecisionIds>>

Next ==
  \/ RecordEvaluation
  \/ \E actor \in Principals, principal \in Principals,
        revision \in AuthorityRevisions :
       AmendAuthority(actor, principal, revision)
  \/ \E actor \in Principals, id \in DecisionIds,
        revision \in GovernanceRevisions :
       AuthorizeGovernance(actor, id, revision)
  \/ PublishGovernance
  \/ CancelPendingDecision

TypeOK ==
  /\ currentAuthority \in Principals
  /\ currentAuthorityRevision \in AuthorityRevisions
  /\ authorityHistory \in Seq([principal : Principals,
       revision : AuthorityRevisions, effectivePosition : Nat,
       kind : {"Genesis", "Amendment"}])
  /\ Len(authorityHistory) >= 1
  /\ currentGovernance \in GovernanceRevisions
  /\ governanceHistory \in Seq([revision : GovernanceRevisions,
       predecessor : GovernanceRevisions \cup {"NoRevision"},
       authority : Principals, authorityRevision : AuthorityRevisions,
       effectivePosition : Nat, decision : DecisionIds \cup {NoDecision},
       kind : {"Genesis", "Amendment"}])
  /\ Len(governanceHistory) >= 1
  /\ position \in Nat
  /\ decisions \in Seq([id : DecisionIds, actor : Principals,
       authorityRevision : AuthorityRevisions,
       priorGovernance : GovernanceRevisions,
       resultingGovernance : GovernanceRevisions,
       decisionPosition : Nat])
  /\ pendingDecision \in DecisionIds \cup {NoDecision}
  /\ cancelledDecisionIds \subseteq DecisionIds
  /\ publishedDecisionIds \subseteq DecisionIds
  /\ cancelledDecisionIds \cap publishedDecisionIds = {}
  /\ journal \in Seq([position : Nat,
       kind : {"Genesis", "Evaluated", "AuthorityAmended", "GovernanceAuthorized",
               "GovernancePublished", "GovernanceDecisionCancelled"},
       actor : {NoActor} \cup Principals,
       authority : Principals,
       authorityRevision : AuthorityRevisions,
       governanceRevision : GovernanceRevisions,
       decision : DecisionIds \cup {NoDecision}])
  /\ Len(journal) = position + 1
  /\ Len(journal) <= JournalLimit + 1

AuthorityHistoryCurrent ==
  /\ authorityHistory[Len(authorityHistory)].principal = currentAuthority
  /\ authorityHistory[Len(authorityHistory)].revision = currentAuthorityRevision

GovernanceHistoryCurrent ==
  governanceHistory[Len(governanceHistory)].revision = currentGovernance

AuthorityRevisionUnique ==
  \A i, j \in 1..Len(authorityHistory) :
    i # j => authorityHistory[i].revision # authorityHistory[j].revision

GovernanceRevisionUnique ==
  \A i, j \in 1..Len(governanceHistory) :
    i # j => governanceHistory[i].revision # governanceHistory[j].revision

AuthorityHistoryContinuous ==
  \A i \in 2..Len(authorityHistory) :
    authorityHistory[i].effectivePosition > authorityHistory[i-1].effectivePosition

GovernanceHistoryContinuous ==
  \A i \in 2..Len(governanceHistory) :
    /\ governanceHistory[i].predecessor = governanceHistory[i-1].revision
    /\ governanceHistory[i].effectivePosition > governanceHistory[i-1].effectivePosition

DecisionAuthorityBoundAtPosition ==
  \A i \in 1..Len(decisions) :
    /\ decisions[i].actor = ApplicableAuthority(decisions[i].decisionPosition)
    /\ decisions[i].authorityRevision = ApplicableAuthorityRevision(decisions[i].decisionPosition)

PublishedDecisionBoundToAuthority ==
  \A i \in 1..Len(governanceHistory) :
    governanceHistory[i].kind = "Amendment" =>
      /\ governanceHistory[i].authority = ApplicableAuthority(governanceHistory[i].effectivePosition - 1)
      /\ governanceHistory[i].authorityRevision = ApplicableAuthorityRevision(governanceHistory[i].effectivePosition - 1)
      /\ \E j \in 1..Len(decisions) :
           /\ decisions[j].id = governanceHistory[i].decision
           /\ decisions[j].actor = governanceHistory[i].authority
           /\ decisions[j].authorityRevision = governanceHistory[i].authorityRevision
           /\ decisions[j].resultingGovernance = governanceHistory[i].revision
           /\ decisions[j].decisionPosition < governanceHistory[i].effectivePosition

AuthorityHistoryJournalBinding ==
  \A i \in 2..Len(authorityHistory) :
    \E j \in 1..Len(journal) :
      /\ journal[j].kind = "AuthorityAmended"
      /\ journal[j].position = authorityHistory[i].effectivePosition
      /\ journal[j].authority = authorityHistory[i].principal
      /\ journal[j].authorityRevision = authorityHistory[i].revision
      /\ journal[j].actor = authorityHistory[i-1].principal

GovernanceHistoryJournalBinding ==
  \A i \in 2..Len(governanceHistory) :
    \E j \in 1..Len(journal) :
      /\ journal[j].kind = "GovernancePublished"
      /\ journal[j].position = governanceHistory[i].effectivePosition
      /\ journal[j].authority = governanceHistory[i].authority
      /\ journal[j].authorityRevision = governanceHistory[i].authorityRevision
      /\ journal[j].governanceRevision = governanceHistory[i].revision
      /\ journal[j].decision = governanceHistory[i].decision

DecisionJournalBinding ==
  \A i \in 1..Len(decisions) :
    \E j \in 1..Len(journal) :
      /\ journal[j].kind = "GovernanceAuthorized"
      /\ journal[j].position = decisions[i].decisionPosition
      /\ journal[j].decision = decisions[i].id
      /\ journal[j].actor = decisions[i].actor
      /\ journal[j].authorityRevision = decisions[i].authorityRevision
      /\ journal[j].governanceRevision = decisions[i].priorGovernance

PublicationOutcomeBinding ==
  publishedDecisionIds =
    {governanceHistory[i].decision :
      i \in 2..Len(governanceHistory)}

CancellationOutcomeBinding ==
  cancelledDecisionIds =
    {IF journal[i].kind = "GovernanceDecisionCancelled"
       THEN journal[i].decision ELSE NoDecision : i \in 1..Len(journal)}
      \ {NoDecision}

PendingDecisionIsCurrent ==
  pendingDecision # NoDecision =>
    /\ pendingDecision \in {decisions[i].id : i \in 1..Len(decisions)}
    /\ pendingDecision \notin cancelledDecisionIds
    /\ pendingDecision \notin publishedDecisionIds

DecisionOutcomeDisjoint ==
  cancelledDecisionIds \cap publishedDecisionIds = {}

JournalPositionsContinuous ==
  \A i \in 1..Len(journal) : journal[i].position = i - 1

HistoriesAppendOnly ==
  /\ Len(authorityHistory') >= Len(authorityHistory)
  /\ SubSeq(authorityHistory', 1, Len(authorityHistory)) = authorityHistory
  /\ Len(governanceHistory') >= Len(governanceHistory)
  /\ SubSeq(governanceHistory', 1, Len(governanceHistory)) = governanceHistory
  /\ Len(decisions') >= Len(decisions)
  /\ SubSeq(decisions', 1, Len(decisions)) = decisions
  /\ Len(journal') >= Len(journal)
  /\ SubSeq(journal', 1, Len(journal)) = journal

AppendOnly == [][HistoriesAppendOnly]_vars

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AuthorityHistoryCurrent
THEOREM Spec => []GovernanceHistoryCurrent
THEOREM Spec => []AuthorityRevisionUnique
THEOREM Spec => []GovernanceRevisionUnique
THEOREM Spec => []AuthorityHistoryContinuous
THEOREM Spec => []GovernanceHistoryContinuous
THEOREM Spec => []DecisionAuthorityBoundAtPosition
THEOREM Spec => []PublishedDecisionBoundToAuthority
THEOREM Spec => []PendingDecisionIsCurrent
THEOREM Spec => []AuthorityHistoryJournalBinding
THEOREM Spec => []GovernanceHistoryJournalBinding
THEOREM Spec => []DecisionJournalBinding
THEOREM Spec => []PublicationOutcomeBinding
THEOREM Spec => []CancellationOutcomeBinding
THEOREM Spec => []DecisionOutcomeDisjoint
THEOREM Spec => []JournalPositionsContinuous
THEOREM Spec => AppendOnly

=============================================================================
