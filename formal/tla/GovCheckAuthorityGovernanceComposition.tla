---------------- MODULE GovCheckAuthorityGovernanceComposition ----------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Principals, RootPrincipal, AuthorityRevisions, InitialAuthorityRevision,
  GovernanceRevisions, InitialGovernanceRevision, Candidates,
  EvaluationIds, DecisionIds, NoActor, NoPrincipal, NoAuthorityRevision,
  NoGovernanceRevision, NoCandidate, NoEvaluation, NoDecision, NoRevision,
  JournalLimit

ASSUME RootPrincipal \in Principals
ASSUME InitialAuthorityRevision \in AuthorityRevisions
ASSUME InitialGovernanceRevision \in GovernanceRevisions
ASSUME NoRevision \notin GovernanceRevisions
ASSUME NoGovernanceRevision \notin GovernanceRevisions
ASSUME NoDecision \notin DecisionIds
ASSUME NoEvaluation \notin EvaluationIds
ASSUME NoCandidate \notin Candidates
ASSUME NoActor \notin Principals
ASSUME NoPrincipal \notin Principals
ASSUME NoAuthorityRevision \notin AuthorityRevisions
ASSUME NoGovernanceRevision \notin GovernanceRevisions
ASSUME JournalLimit >= 4

VARIABLES
  currentAuthority, currentAuthorityRevision, authorityHistory,
  currentGovernance, governanceHistory, position,
  evaluations, decisions, pendingDecision,
  cancelledDecisionIds, publishedDecisionIds, journal

vars == <<currentAuthority, currentAuthorityRevision, authorityHistory,
  currentGovernance, governanceHistory, position,
  evaluations, decisions, pendingDecision,
  cancelledDecisionIds, publishedDecisionIds, journal>>

AuthorityGenesis ==
  [principal |-> RootPrincipal,
   revision |-> InitialAuthorityRevision,
   effectivePosition |-> 0,
   kind |-> "Genesis"]

GovernanceGenesis ==
  [revision |-> InitialGovernanceRevision,
   predecessor |-> NoRevision,
   authority |-> RootPrincipal,
   authorityRevision |-> InitialAuthorityRevision,
   effectivePosition |-> 0,
   decision |-> NoDecision,
   kind |-> "Genesis"]

GenesisEvent ==
  [position |-> 0,
   kind |-> "Genesis",
   actor |-> NoActor,
   authority |-> RootPrincipal,
   authorityRevision |-> InitialAuthorityRevision,
   governanceRevision |-> InitialGovernanceRevision,
   evaluation |-> NoEvaluation,
   candidate |-> NoCandidate,
   decision |-> NoDecision,
   resultingGovernance |-> NoGovernanceRevision]

Init ==
  /\ currentAuthority = RootPrincipal
  /\ currentAuthorityRevision = InitialAuthorityRevision
  /\ authorityHistory = <<AuthorityGenesis>>
  /\ currentGovernance = InitialGovernanceRevision
  /\ governanceHistory = <<GovernanceGenesis>>
  /\ position = 0
  /\ evaluations = <<>>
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

AvailableEvaluationIds ==
  EvaluationIds \ {evaluations[i].id : i \in 1..Len(evaluations)}

AvailableDecisionIds ==
  DecisionIds \ {decisions[i].id : i \in 1..Len(decisions)}

Evaluate(evalId, candidate, resultingRevision) ==
  /\ position < JournalLimit
  /\ pendingDecision = NoDecision
  /\ evalId \in AvailableEvaluationIds
  /\ candidate \in Candidates
  /\ resultingRevision \in GovernanceRevisions \cup {NoRevision}
  /\ (resultingRevision = NoRevision \/
       resultingRevision \notin {governanceHistory[i].revision : i \in 1..Len(governanceHistory)})
  /\ evaluations' = Append(evaluations,
       [id |-> evalId,
        candidate |-> candidate,
        baseGovernance |-> currentGovernance,
        resultingGovernance |-> resultingRevision,
        evaluatedAt |-> position + 1])
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "Evaluated",
        actor |-> NoActor,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance,
        evaluation |-> evalId,
        candidate |-> candidate,
        decision |-> NoDecision,
        resultingGovernance |-> resultingRevision])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, decisions, pendingDecision,
                 cancelledDecisionIds, publishedDecisionIds>>

Authorize(evalId, actor, decisionId) ==
  /\ position < JournalLimit
  /\ pendingDecision = NoDecision
  /\ AvailableDecisionIds # {}
  /\ evalId \in {evaluations[i].id : i \in 1..Len(evaluations)}
  /\ actor = currentAuthority
  /\ decisionId \in AvailableDecisionIds
  /\ LET e == evaluations[CHOOSE i \in 1..Len(evaluations) : evaluations[i].id = evalId]
     IN
       /\ e.baseGovernance = currentGovernance
       /\ e.resultingGovernance # NoRevision
       /\ e.resultingGovernance \notin {governanceHistory[i].revision : i \in 1..Len(governanceHistory)}
       /\ evalId \notin {decisions[i].evaluationId : i \in 1..Len(decisions)}
       /\ decisions' = Append(decisions,
            [id |-> decisionId,
             evaluationId |-> e.id,
             candidate |-> e.candidate,
             actor |-> actor,
             authorityRevision |-> currentAuthorityRevision,
             priorGovernance |-> currentGovernance,
             resultingGovernance |-> e.resultingGovernance,
             decisionPosition |-> position + 1])
  /\ pendingDecision' = decisionId
  /\ position' = position + 1
  /\ journal' = Append(journal,
       [position |-> position + 1,
        kind |-> "GovernanceAuthorized",
        actor |-> actor,
        authority |-> currentAuthority,
        authorityRevision |-> currentAuthorityRevision,
        governanceRevision |-> currentGovernance,
        evaluation |-> evalId,
        candidate |-> evaluations[CHOOSE i \in 1..Len(evaluations) : evaluations[i].id = evalId].candidate,
        decision |-> decisionId,
        resultingGovernance |-> evaluations[CHOOSE i \in 1..Len(evaluations) : evaluations[i].id = evalId].resultingGovernance])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, evaluations,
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
        evaluation |-> NoEvaluation,
        candidate |-> NoCandidate,
        decision |-> NoDecision,
        resultingGovernance |-> NoGovernanceRevision])
  /\ UNCHANGED <<currentGovernance, governanceHistory, evaluations, decisions,
                 pendingDecision, cancelledDecisionIds, publishedDecisionIds>>

PublishGovernance ==
  /\ position < JournalLimit
  /\ pendingDecision # NoDecision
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
        evaluation |-> NoEvaluation,
        candidate |-> NoCandidate,
        decision |-> pendingDecision,
        resultingGovernance |-> currentGovernance'])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 evaluations, decisions, cancelledDecisionIds>>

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
        evaluation |-> NoEvaluation,
        candidate |-> NoCandidate,
        decision |-> pendingDecision,
        resultingGovernance |-> NoGovernanceRevision])
  /\ UNCHANGED <<currentAuthority, currentAuthorityRevision, authorityHistory,
                 currentGovernance, governanceHistory, evaluations, decisions,
                 publishedDecisionIds>>

Next ==
  \/ \E e \in EvaluationIds, c \in Candidates,
        r \in GovernanceRevisions \cup {NoRevision} : Evaluate(e, c, r)
  \/ \E e \in EvaluationIds, a \in Principals, d \in DecisionIds : Authorize(e, a, d)
  \/ \E a \in Principals, p \in Principals, r \in AuthorityRevisions : AmendAuthority(a, p, r)
  \/ PublishGovernance
  \/ CancelPendingDecision

TypeOK ==
  /\ currentAuthority \in Principals
  /\ currentAuthorityRevision \in AuthorityRevisions
  /\ authorityHistory \in Seq([principal : Principals, revision : AuthorityRevisions,
       effectivePosition : Nat, kind : {"Genesis", "Amendment"}])
  /\ Len(authorityHistory) >= 1
  /\ currentGovernance \in GovernanceRevisions
  /\ governanceHistory \in Seq([revision : GovernanceRevisions,
       predecessor : GovernanceRevisions \cup {NoRevision},
       authority : Principals, authorityRevision : AuthorityRevisions,
       effectivePosition : Nat, decision : DecisionIds \cup {NoDecision},
       kind : {"Genesis", "Amendment"}])
  /\ Len(governanceHistory) >= 1
  /\ position \in Nat
  /\ evaluations \in Seq([id : EvaluationIds, candidate : Candidates,
       baseGovernance : GovernanceRevisions,
       resultingGovernance : GovernanceRevisions \cup {NoRevision}, evaluatedAt : Nat])
  /\ decisions \in Seq([id : DecisionIds, evaluationId : EvaluationIds,
       candidate : Candidates, actor : Principals,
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
       evaluation : EvaluationIds \cup {NoEvaluation},
       candidate : Candidates \cup {NoCandidate},
       decision : DecisionIds \cup {NoDecision},
       resultingGovernance : GovernanceRevisions \cup {NoGovernanceRevision, NoRevision}])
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

AuthorityGovernanceRevisionDomainsDisjoint == AuthorityRevisions \cap GovernanceRevisions = {}

GovernanceRevisionUnique ==
  \A i, j \in 1..Len(governanceHistory) :
    i # j => governanceHistory[i].revision # governanceHistory[j].revision

DecisionAuthorityBoundAtPosition ==
  \A i \in 1..Len(decisions) :
    /\ decisions[i].actor = ApplicableAuthority(decisions[i].decisionPosition)
    /\ decisions[i].authorityRevision = ApplicableAuthorityRevision(decisions[i].decisionPosition)

EvaluationDecisionBinding ==
  \A i \in 1..Len(decisions) :
    \E j \in 1..Len(evaluations) :
      /\ evaluations[j].id = decisions[i].evaluationId
      /\ evaluations[j].candidate = decisions[i].candidate
      /\ evaluations[j].baseGovernance = decisions[i].priorGovernance
      /\ evaluations[j].resultingGovernance = decisions[i].resultingGovernance
      /\ evaluations[j].evaluatedAt < decisions[i].decisionPosition

PublishedDecisionBinding ==
  \A i \in 2..Len(governanceHistory) :
    \E j \in 1..Len(decisions) :
      /\ decisions[j].id = governanceHistory[i].decision
      /\ decisions[j].actor = governanceHistory[i].authority
      /\ decisions[j].authorityRevision = governanceHistory[i].authorityRevision
      /\ decisions[j].resultingGovernance = governanceHistory[i].revision
      /\ decisions[j].priorGovernance = governanceHistory[i].predecessor
      /\ governanceHistory[i].authority = ApplicableAuthority(governanceHistory[i].effectivePosition - 1)
      /\ governanceHistory[i].authorityRevision = ApplicableAuthorityRevision(governanceHistory[i].effectivePosition - 1)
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
      /\ journal[j].resultingGovernance = decisions[i].resultingGovernance

EvaluationJournalBinding ==
  \A i \in 1..Len(evaluations) :
    \E j \in 1..Len(journal) :
      /\ journal[j].kind = "Evaluated"
      /\ journal[j].position = evaluations[i].evaluatedAt
      /\ journal[j].evaluation = evaluations[i].id
      /\ journal[j].candidate = evaluations[i].candidate
      /\ journal[j].governanceRevision = evaluations[i].baseGovernance
      /\ journal[j].resultingGovernance = evaluations[i].resultingGovernance

PublicationOutcomeBinding ==
  publishedDecisionIds =
    {governanceHistory[i].decision : i \in 2..Len(governanceHistory)}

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

JournalPositionsContinuous ==
  \A i \in 1..Len(journal) : journal[i].position = i - 1

HistoriesAppendOnly ==
  /\ Len(authorityHistory') >= Len(authorityHistory)
  /\ SubSeq(authorityHistory', 1, Len(authorityHistory)) = authorityHistory
  /\ Len(governanceHistory') >= Len(governanceHistory)
  /\ SubSeq(governanceHistory', 1, Len(governanceHistory)) = governanceHistory
  /\ Len(evaluations') >= Len(evaluations)
  /\ SubSeq(evaluations', 1, Len(evaluations)) = evaluations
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
THEOREM Spec => []AuthorityGovernanceRevisionDomainsDisjoint
THEOREM Spec => []DecisionAuthorityBoundAtPosition
THEOREM Spec => []EvaluationDecisionBinding
THEOREM Spec => []PublishedDecisionBinding
THEOREM Spec => []AuthorityHistoryJournalBinding
THEOREM Spec => []GovernanceHistoryJournalBinding
THEOREM Spec => []DecisionJournalBinding
THEOREM Spec => []EvaluationJournalBinding
THEOREM Spec => []PublicationOutcomeBinding
THEOREM Spec => []CancellationOutcomeBinding
THEOREM Spec => []PendingDecisionIsCurrent
THEOREM Spec => []JournalPositionsContinuous
THEOREM Spec => AppendOnly

=============================================================================
