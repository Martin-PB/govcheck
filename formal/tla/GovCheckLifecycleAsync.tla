------------------------ MODULE GovCheckLifecycleAsync ------------------------
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS
  Actors, AuthorizedReviewers, CandidateAuthor, SelfApprovalExceptionEnabled,
  Bases, Candidates, Governances, Specs, Obligations, EvaluationIds,
  Pass, Fail, Unknown, Unsupported, NotRun, Incomplete,
  NoTuple, NoEvaluationId, NoActor, RequiredApprovals, HistoryLimit

ASSUME AuthorizedReviewers \subseteq Actors
ASSUME CandidateAuthor \in Actors
ASSUME SelfApprovalExceptionEnabled \in BOOLEAN
ASSUME RequiredApprovals \in Nat
ASSUME RequiredApprovals <= Cardinality(AuthorizedReviewers)
ASSUME HistoryLimit >= 4
ASSUME Pass # Fail
ASSUME Pass # Unknown
ASSUME Fail # Unknown
ASSUME Cardinality({Pass, Fail, Unknown, Unsupported, NotRun, Incomplete}) = 6
ASSUME NoEvaluationId \notin EvaluationIds
ASSUME NoActor \notin Actors
ASSUME NoTuple \notin (Bases \X Candidates \X Governances \X Specs)

Phases ==
  {"Proposed", "Evaluating", "Prepared", "Evaluated", "Reviewable",
   "Accepted", "Applied", "Stale"}

TerminalPhases == {"Applied"}
EvaluationStatuses == {"Idle", "Running", "Completed", "Stale", "Cancelled"}
Outcomes == {Pass, Fail, Unknown, Unsupported, NotRun, Incomplete}

VARIABLES
  baseId, candidateId, governanceId, specId, phase,
  evidence, evidenceOutcomes,
  evaluationStatus, evaluationId, evaluationOwner,
  evaluationTuple, evaluationEvidence, usedEvaluationIds,
  outcomes, approvals, acceptedTuple, appliedTuple,
  selfApprovalExceptionUsed, history

vars ==
  <<baseId, candidateId, governanceId, specId, phase,
    evidence, evidenceOutcomes,
    evaluationStatus, evaluationId, evaluationOwner,
    evaluationTuple, evaluationEvidence, usedEvaluationIds,
    outcomes, approvals, acceptedTuple, appliedTuple,
    selfApprovalExceptionUsed, history>>

CurrentTuple == <<baseId, candidateId, governanceId, specId>>

UnknownOutcomes == [o \in Obligations |-> Unknown]

NoEvidenceSnapshot ==
  [published |-> {}, outcomes |-> UnknownOutcomes]

CurrentEvidenceSnapshot ==
  [published |-> evidence, outcomes |-> evidenceOutcomes]

EvaluationSnapshotMatches ==
  /\ evaluationTuple = CurrentTuple
  /\ evaluationEvidence = CurrentEvidenceSnapshot

EvaluationSnapshotPasses ==
  /\ evaluationEvidence.published = Obligations
  /\ evaluationEvidence.outcomes = [o \in Obligations |-> Pass]

Init ==
  /\ baseId \in Bases
  /\ candidateId \in Candidates
  /\ governanceId \in Governances
  /\ specId \in Specs
  /\ phase = "Proposed"
  /\ evidence = {}
  /\ evidenceOutcomes = UnknownOutcomes
  /\ evaluationStatus = "Idle"
  /\ evaluationId = NoEvaluationId
  /\ evaluationOwner = NoActor
  /\ evaluationTuple = NoTuple
  /\ evaluationEvidence = NoEvidenceSnapshot
  /\ usedEvaluationIds = {}
  /\ outcomes = UnknownOutcomes
  /\ approvals = {}
  /\ acceptedTuple = NoTuple
  /\ appliedTuple = NoTuple
  /\ selfApprovalExceptionUsed = FALSE
  /\ history = <<"Created">>

StartEvaluation(runId) ==
  /\ Len(history) < HistoryLimit
  /\ phase \in {"Proposed", "Prepared", "Evaluated", "Reviewable", "Stale"}
  /\ evaluationStatus \in {"Idle", "Completed", "Stale", "Cancelled"}
  /\ runId \in EvaluationIds \ usedEvaluationIds
  /\ evaluationStatus' = "Running"
  /\ evaluationId' = runId
  /\ evaluationOwner' = CandidateAuthor
  /\ evaluationTuple' = CurrentTuple
  /\ evaluationEvidence' = CurrentEvidenceSnapshot
  /\ usedEvaluationIds' = usedEvaluationIds \cup {runId}
  /\ phase' = "Evaluating"
  /\ outcomes' = UnknownOutcomes
  /\ approvals' = {}
  /\ acceptedTuple' = NoTuple
  /\ appliedTuple' = NoTuple
  /\ selfApprovalExceptionUsed' = FALSE
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evidence, evidenceOutcomes>>
  /\ history' = Append(history, "EvaluationStarted")

PublishEvidence(obligation, outcome) ==
  /\ Len(history) < HistoryLimit
  /\ phase \notin {"Accepted", "Applied"}
  /\ obligation \in Obligations
  /\ outcome \in Outcomes
  /\ evidence' = evidence \cup {obligation}
  /\ evidenceOutcomes' = [evidenceOutcomes EXCEPT ![obligation] = outcome]
  /\ phase' = IF evaluationStatus = "Running" THEN "Stale" ELSE "Prepared"
  /\ evaluationStatus' = IF evaluationStatus = "Completed"
                           THEN "Stale" ELSE evaluationStatus
  /\ outcomes' = UnknownOutcomes
  /\ approvals' = {}
  /\ acceptedTuple' = NoTuple
  /\ appliedTuple' = NoTuple
  /\ selfApprovalExceptionUsed' = FALSE
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evaluationId, evaluationOwner, evaluationTuple,
                 evaluationEvidence, usedEvaluationIds>>
  /\ history' = Append(history, "EvidencePublished")

ChangeInputs(newBase, newCandidate, newGovernance, newSpec) ==
  /\ Len(history) < HistoryLimit
  /\ phase \notin TerminalPhases
  /\ newBase \in Bases
  /\ newCandidate \in Candidates
  /\ newGovernance \in Governances
  /\ newSpec \in Specs
  /\ <<newBase, newCandidate, newGovernance, newSpec>> # CurrentTuple
  /\ baseId' = newBase
  /\ candidateId' = newCandidate
  /\ governanceId' = newGovernance
  /\ specId' = newSpec
  /\ phase' = "Stale"
  /\ evaluationStatus' = IF evaluationStatus = "Completed"
                           THEN "Stale" ELSE evaluationStatus
  /\ evidence' = {}
  /\ evidenceOutcomes' = UnknownOutcomes
  /\ outcomes' = UnknownOutcomes
  /\ approvals' = {}
  /\ acceptedTuple' = NoTuple
  /\ appliedTuple' = NoTuple
  /\ selfApprovalExceptionUsed' = FALSE
  /\ UNCHANGED <<evaluationId, evaluationOwner, evaluationTuple,
                 evaluationEvidence, usedEvaluationIds>>
  /\ history' = Append(history, "InputsChanged")

CompleteEvaluation(runId) ==
  /\ Len(history) < HistoryLimit
  /\ phase \notin TerminalPhases
  /\ evaluationStatus = "Running"
  /\ runId = evaluationId
  /\ evaluationStatus' = IF EvaluationSnapshotMatches
                           THEN "Completed" ELSE "Stale"
  /\ phase' = IF EvaluationSnapshotMatches
                THEN IF EvaluationSnapshotPasses
                     THEN "Reviewable" ELSE "Evaluated"
                ELSE "Stale"
  /\ outcomes' = IF EvaluationSnapshotMatches
                   THEN evaluationEvidence.outcomes ELSE UnknownOutcomes
  /\ approvals' = {}
  /\ acceptedTuple' = NoTuple
  /\ appliedTuple' = NoTuple
  /\ selfApprovalExceptionUsed' = FALSE
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evidence, evidenceOutcomes, evaluationId, evaluationOwner,
                 evaluationTuple, evaluationEvidence, usedEvaluationIds>>
  /\ history' = Append(history,
       IF EvaluationSnapshotMatches
       THEN "EvaluationCompleted" ELSE "LateEvaluationDiscarded")

CancelEvaluation(runId) ==
  /\ Len(history) < HistoryLimit
  /\ phase \notin TerminalPhases
  /\ evaluationStatus = "Running"
  /\ runId = evaluationId
  /\ evaluationStatus' = "Cancelled"
  /\ phase' = "Stale"
  /\ outcomes' = UnknownOutcomes
  /\ approvals' = {}
  /\ acceptedTuple' = NoTuple
  /\ appliedTuple' = NoTuple
  /\ selfApprovalExceptionUsed' = FALSE
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evidence, evidenceOutcomes, evaluationId, evaluationOwner,
                 evaluationTuple, evaluationEvidence, usedEvaluationIds>>
  /\ history' = Append(history, "EvaluationCancelled")

Approve(actor) ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Reviewable"
  /\ evaluationStatus = "Completed"
  /\ EvaluationSnapshotMatches
  /\ actor \in AuthorizedReviewers
  /\ (actor # CandidateAuthor \/ SelfApprovalExceptionEnabled)
  /\ (actor # evaluationOwner \/ SelfApprovalExceptionEnabled)
  /\ approvals' = approvals \cup {actor}
  /\ selfApprovalExceptionUsed' =
       selfApprovalExceptionUsed \/ (actor = CandidateAuthor)
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId, phase,
                 evidence, evidenceOutcomes, evaluationStatus, evaluationId,
                 evaluationOwner, evaluationTuple, evaluationEvidence,
                 usedEvaluationIds, outcomes, acceptedTuple, appliedTuple>>
  /\ history' = Append(history, "Approved")

Accept ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Reviewable"
  /\ evaluationStatus = "Completed"
  /\ EvaluationSnapshotMatches
  /\ EvaluationSnapshotPasses
  /\ outcomes = [o \in Obligations |-> Pass]
  /\ Cardinality(approvals) >= RequiredApprovals
  /\ (CandidateAuthor \notin approvals \/
       (SelfApprovalExceptionEnabled /\ selfApprovalExceptionUsed))
  /\ phase' = "Accepted"
  /\ acceptedTuple' = CurrentTuple
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evaluationStatus, evaluationId, evaluationOwner,
                 evaluationTuple, evaluationEvidence, usedEvaluationIds,
                 outcomes, evidence, evidenceOutcomes, approvals,
                 appliedTuple, selfApprovalExceptionUsed>>
  /\ history' = Append(history, "Accepted")

Apply ==
  /\ Len(history) < HistoryLimit
  /\ phase = "Accepted"
  /\ acceptedTuple = CurrentTuple
  /\ evaluationStatus = "Completed"
  /\ EvaluationSnapshotMatches
  /\ phase' = "Applied"
  /\ appliedTuple' = CurrentTuple
  /\ UNCHANGED <<baseId, candidateId, governanceId, specId,
                 evaluationStatus, evaluationId, evaluationOwner,
                 evaluationTuple, evaluationEvidence, usedEvaluationIds,
                 outcomes, evidence, evidenceOutcomes, approvals,
                 acceptedTuple, selfApprovalExceptionUsed>>
  /\ history' = Append(history, "Applied")

Next ==
  \/ \E runId \in EvaluationIds : StartEvaluation(runId)
  \/ \E obligation \in Obligations, outcome \in Outcomes :
       PublishEvidence(obligation, outcome)
  \/ \E b \in Bases, c \in Candidates, g \in Governances, s \in Specs :
       ChangeInputs(b, c, g, s)
  \/ \E runId \in EvaluationIds : CompleteEvaluation(runId)
  \/ \E runId \in EvaluationIds : CancelEvaluation(runId)
  \/ \E actor \in AuthorizedReviewers : Approve(actor)
  \/ Accept
  \/ Apply

TypeOK ==
  /\ baseId \in Bases
  /\ candidateId \in Candidates
  /\ governanceId \in Governances
  /\ specId \in Specs
  /\ phase \in Phases
  /\ evidence \subseteq Obligations
  /\ evidenceOutcomes \in [Obligations -> Outcomes]
  /\ evaluationStatus \in EvaluationStatuses
  /\ evaluationId \in EvaluationIds \cup {NoEvaluationId}
  /\ evaluationOwner \in Actors \cup {NoActor}
  /\ evaluationTuple \in {NoTuple} \cup
       (Bases \X Candidates \X Governances \X Specs)
  /\ evaluationEvidence \in {NoEvidenceSnapshot} \cup
       [published : SUBSET Obligations, outcomes : [Obligations -> Outcomes]]
  /\ usedEvaluationIds \subseteq EvaluationIds
  /\ outcomes \in [Obligations -> Outcomes]
  /\ approvals \subseteq AuthorizedReviewers
  /\ acceptedTuple \in {NoTuple} \cup
       (Bases \X Candidates \X Governances \X Specs)
  /\ appliedTuple \in {NoTuple} \cup
       (Bases \X Candidates \X Governances \X Specs)
  /\ selfApprovalExceptionUsed \in BOOLEAN
  /\ history \in Seq(STRING)
  /\ Len(history) <= HistoryLimit

EvaluationRunSnapshotSoundness ==
  evaluationStatus \in {"Running", "Completed", "Stale", "Cancelled"} =>
    /\ evaluationId \in usedEvaluationIds
    /\ evaluationTuple # NoTuple
    /\ evaluationEvidence # NoEvidenceSnapshot

NoLateEvaluationAcceptance ==
  phase \in {"Reviewable", "Accepted", "Applied"} =>
    /\ evaluationStatus = "Completed"
    /\ EvaluationSnapshotMatches

AcceptanceSoundness ==
  phase \in {"Accepted", "Applied"} =>
    /\ acceptedTuple = CurrentTuple
    /\ evaluationStatus = "Completed"
    /\ EvaluationSnapshotMatches
    /\ EvaluationSnapshotPasses
    /\ outcomes = [o \in Obligations |-> Pass]
    /\ Cardinality(approvals) >= RequiredApprovals

ApplicationSoundness ==
  phase = "Applied" =>
    /\ acceptedTuple = CurrentTuple
    /\ appliedTuple = acceptedTuple

NoImplicitApplication ==
  phase # "Applied" => appliedTuple = NoTuple

UnresolvedEvidenceBlocksAcceptance ==
  (\E o \in Obligations : outcomes[o] # Pass) =>
    phase \notin {"Accepted", "Applied"}

NoSelfApproval ==
  CandidateAuthor \in approvals =>
    SelfApprovalExceptionEnabled /\ selfApprovalExceptionUsed

NoEvaluatorApproval ==
  evaluationOwner \in approvals =>
    SelfApprovalExceptionEnabled /\ selfApprovalExceptionUsed

NoApprovalWithoutCurrentEvaluation ==
  approvals # {} =>
    /\ evaluationStatus = "Completed"
    /\ EvaluationSnapshotMatches

HistoryExtendsPrevious ==
  /\ Len(history') >= Len(history)
  /\ SubSeq(history', 1, Len(history)) = history

HistoryAppendOnly == [][HistoryExtendsPrevious]_vars

NoUnexpectedNonterminalDeadlock ==
  Len(history) < HistoryLimit /\ phase # "Applied" => ENABLED Next

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []EvaluationRunSnapshotSoundness
THEOREM Spec => []NoLateEvaluationAcceptance
THEOREM Spec => []AcceptanceSoundness
THEOREM Spec => []ApplicationSoundness
THEOREM Spec => []NoImplicitApplication
THEOREM Spec => []UnresolvedEvidenceBlocksAcceptance
THEOREM Spec => []NoSelfApproval
THEOREM Spec => []NoEvaluatorApproval
THEOREM Spec => []NoApprovalWithoutCurrentEvaluation
THEOREM Spec => []NoUnexpectedNonterminalDeadlock
THEOREM Spec => HistoryAppendOnly

=============================================================================
