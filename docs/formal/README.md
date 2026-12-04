# Formal models

GovCheck's formal work is developed incrementally and remains separate from implementation claims. It draws on [R-05 — TLA+ and TLC](../references.md#r-05) and [R-22 — Native Git and Pijul semantics](../references.md#r-22).

## Adversarial acceptance corpus

- [Version 1.1.0 corpus catalogue](../research/adversarial-candidate-corpus-v1.md) · [French](../research/adversarial-candidate-corpus-v1.fr.md)
- [Machine-readable corpus manifest](../../formal/adversarial-candidate-corpus-v1.json)
- [Corpus manifest/evidence integrity test](../../tests/test_adversarial_candidate_corpus.py)

The catalogue distinguishes executable unit/integration tests, model-only cases, planned cases and real enforcement that has not been demonstrated. It is repository-level assurance evidence, not part of the generated project package and not an enforcement policy.

## Lifecycle

- [Lifecycle model — English](lifecycle-model.md)
- [Modèle du cycle de vie — français](lifecycle-model.fr.md)
- [Generated lifecycle state diagram](lifecycle-diagram.mmd)
- [Transition registry](../../formal/lifecycle-transitions.json)
- [Diagram generator and drift check](../../scripts/render-lifecycle-diagram.py)
- [TLA+ module](../../formal/tla/GovCheckLifecycle.tla)
- [TLC configuration](../../formal/tla/GovCheckLifecycle.cfg)

## Assurance

- [Assurance claims and freshness — English](../architecture/0021-assurance-claims-and-freshness.md)
- [Affirmations, arguments et fraîcheur — français](../architecture/0021-assurance-claims-and-freshness.fr.md)
- [TLA+ module](../../formal/tla/GovCheckAssurance.tla)
- [TLC configuration](../../formal/tla/GovCheckAssurance.cfg)

The assurance model is a separate, composable formal artifact with stable logical identifier govcheck.assurance. It models a finite acyclic claim graph, the transitive closure of required evidence, versioned evidence dependencies, expiry, revocation, independent review and an acceptance snapshot. A dependency change makes affected evidence stale; the computed claim status propagates that result through the closure. Revalidation publishes a new result bound to current dependency versions.

The model records independent reviews with ReviewClaim; evidence republication, dependency changes, revocation and expiry invalidate affected reviews. The root claim can be supported only after all claims in its closure have been reviewed by authorized actors distinct from their producers.

The closure is an explicit model input and is checked against the child-claim graph. The first model uses conjunctive arguments only. It does not model external truth, cryptographic provenance, assumption discharge, distributed clocks, concurrency or implementation refinement.

## Governance authority

- [Bootstrap authority decision — English](../architecture/0023-bootstrap-governance-authority.md)
- [Décision d'amorçage de l'autorité — français](../architecture/0023-bootstrap-governance-authority.fr.md)
- [TLA+ authority-transition model](../../formal/tla/GovCheckAuthority.tla)
- [TLC configuration](../../formal/tla/GovCheckAuthority.cfg)

The authority model is a bounded transition model for the initial single-root regime. It checks historical amendment attribution to the immediately preceding authority, continuity of the authority/revision chain, consistency of current state with the last record, and the temporal append-only property (the previous history remains an exact prefix after every transition). The model does not encode effective-time positions, so it does not verify prospective effect or preservation of prior decision validity. It also abstracts principal identity, and does not model delegation records, cryptographic identity, wall-clock validity, exception lifecycles, or integration with the version-governance validator. Its finite TLC fixture is not evidence of production enforcement.

## Governance revision applicability

- [First TLC execution record — Architecture 0031](../architecture/0031-first-tlc-governance-applicability.md) · [French](../architecture/0031-first-tlc-governance-applicability.fr.md)

- [Specification 0006 — Governance revision applicability](../specifications/0006-governance-revision-applicability.md) · [French](../specifications/0006-governance-revision-applicability.fr.md)
- [TLA+ module](../../formal/tla/GovCheckGovernanceApplicability.tla)
- [TLC configuration](../../formal/tla/GovCheckGovernanceApplicability.cfg)

This separate bounded model links each evaluation to the governance revision effective at its event position, requires authorization by the authority recorded for that position, and permits publication only at a later position. It preserves historical decision bindings and rejects stale evaluations at authorization. The component's authority is intentionally immutable (`AuthorityIsImmutable` is checked by TLC); authority succession/delegation is outside this model and must be composed through a separately specified authority-history contract. It also does not model distributed consensus, cryptographic identity, full multi-writer concurrency or implementation refinement. Its TLC run is evidence about this finite abstraction only.

## Canonical governance publication

- [Governance applicability arbitration record — English](../decisions/0008-governance-applicability-arbitration-session.md) · [French](../decisions/0008-governance-applicability-arbitration-session.fr.md)
- [Canonical publication TLA+ module](../../formal/tla/GovCheckCanonicalPublication.tla)
- [TLC configuration](../../formal/tla/GovCheckCanonicalPublication.cfg)
- [Recorded TLC result — Architecture 0032](../architecture/0032-canonical-publication-model-checking.md)
- [Stable artifact catalogue entry](../../formal/artifacts.json) — `govcheck.canonical-publication`

This bounded design model separates candidate evaluation, authorization and publication. Authorization is bound to the evaluated head revision and position; publication appends only while that base remains current. It expresses revision-identity uniqueness, predecessor continuity, one publication per canonical predecessor, authorization/evaluation binding, publication authorization and stale-base exclusion. The TLC configuration also requests the append-only temporal property. **Verification status corrected:** the exact model/configuration passed TLC; see Architecture 0032 for the checked revision and finite result. Remaining implementation gaps are not covered by that model.


## Governance evaluator and exception controls

- [TLA+ module](../../formal/tla/GovCheckGovernanceControls.tla)
- [TLC configuration](../../formal/tla/GovCheckGovernanceControls.cfg)
- [Stable artifact catalogue](../../formal/artifacts.json) — `govcheck.governance-controls`

This bounded control model makes the prior evaluator the sole authoritative evaluator while a proposed replacement is represented only by comparative/shadow results. It distinguishes `Pass`, `Fail`, `Unknown` and `Conflict`; only a pass or a fail covered by a currently valid, explicitly granted exception for a waivable requirement can be authorized. Non-derogable requirements cannot be excepted, and exception validity is checked again at publication. Authority revocation is recorded at a later logical position and blocks subsequent publication; prior decisions remain append-only and can receive separate requalification records. The model is a finite abstraction and does not establish durable journal storage, distributed consensus, VCS adapter correctness, crash recovery or implementation refinement.  SANY 2.1 and TLC 2.19 passed on checked PR head `86713a99574c085ee5a41a71e70f93ab7ce4a831` (CI merge checkout `1f387b8f6019db545ccd50d55fd9c7cc0d704d80`): 2,826,117 states generated, 1,026,484 distinct, zero remaining, graph depth 12; all nine invariants and `AppendOnly` passed. See [Architecture 0033](../architecture/0033-governance-evaluator-exception-revocation-model.md) for exact identities and abstraction limits.

## Acceptance boundary

- [TLA+ module](../../formal/tla/GovCheckAcceptanceBoundary.tla)
- [Enforced-boundary configuration](../../formal/tla/GovCheckAcceptanceBoundary.cfg)
- [Advisory-boundary configuration](../../formal/tla/GovCheckAcceptanceBoundaryAdvisory.cfg)
- [Administrator-bypass configuration](../../formal/tla/GovCheckAcceptanceBoundaryAdminBypass.cfg)
- [Architecture 0037 — proposal](../architecture/0037-acceptance-boundary-and-enforcement-adapters.md) · [French](../architecture/0037-acceptance-boundary-and-enforcement-adapters.fr.md)
- [Platform research and Git pre-receive prototype](../research/acceptance-boundary-enforcement-2026-11.md) · [French](../research/acceptance-boundary-enforcement-2026-11.fr.md)
- [Stable artifact catalogue entry](../../formal/artifacts.json) — govcheck.acceptance-boundary

The bounded model separates evaluation, a valid PASS decision, explicit accepted-with-risk, publication and uncontrolled bypass. It binds each decision to the exact candidate, base, governance policy and verifier; base/policy/verifier changes stale the previous decision. FAIL, UNKNOWN and CONFLICT cannot become PASS. An accepted-with-risk decision preserves the underlying result and is scoped to a root-authorized, expiring record. Enforced mode excludes uncontrolled publication; advisory and administrator-bypass modes make an uncontrolled publication reachable and require an explicit bypass record.

The model assumes that the verifier-trust input and root-authority action are valid; it does not prove real-world identity, executable integrity, signature validity, policy legitimacy, forge configuration, Git/Pijul semantic equivalence, durable journal storage or implementation refinement. The three TLC configurations are separate finite scenarios, not deployment profiles or assurance levels. The current source/configurations are registered but their TLC validation is pending.

## Shared release evidence

- [Stable artifact catalogue](../../formal/artifacts.json)
- [Release evidence manifest schema](../../formal/schemas/release-manifest.schema.json)

The lifecycle model is a source artifact with stable identifier govcheck.lifecycle; the assurance model uses govcheck.assurance. Their revisions are tracked by Git. A release tag binds the exact source tree and commit; generated verification reports and their manifest belong to the corresponding GitHub Release.

The lifecycle diagram is generated from formal/lifecycle-transitions.json. The checker verifies operator-name coverage and generated-file freshness; it does not parse TLA+ semantics or prove that explanatory guards/effects faithfully describe operators.

**Verification status:** the lifecycle and assurance modules, and the authority-transition module, are source artifacts checked by the formal workflow. Their TLC results establish properties only within their respective finite configurations; they do not prove implementation refinement or production enforcement. See each model document and its CI report for exact scope, state-space bounds, abstraction limits and required refinements.


## CI verification boundaries

The repository-level verification partition and its formal routing model are documented in [Architecture 0029](../architecture/0029-concern-scoped-ci-and-formal-verification-boundaries.md) ([French](../architecture/0029-concern-scoped-ci-and-formal-verification-boundaries.fr.md)). The CI routing model is `formal/tla/CICheckRouting.tla`; it is checked only when its own policy inputs change. Ordinary documentation changes do not trigger it or the product TLC models unless they are explicitly declared semantic inputs to a model.

## Reference register

For the academic and industrial foundations, including the limitations of model checking and the distinction between provenance, proof and policy authority, see the [governance and assurance reference register](../references.md) and its [French version](../references.fr.md).


## Canonical journal durability and recovery

- [Architecture 0035 — model and limits](../architecture/0035-canonical-journal-recovery-model.md) · [French](../architecture/0035-canonical-journal-recovery-model.fr.md)
- [TLA+ module](../../formal/tla/GovCheckJournalRecovery.tla)
- [TLC configuration](../../formal/tla/GovCheckJournalRecovery.cfg)
- [Stable artifact catalogue](../../formal/artifacts.json) — `govcheck.journal-recovery`

The model separates volatile pending state from the durable append-only journal. Durable append is the commit point; recovery replays to the durable head. Rollback appends a new event/revision whose content is restored from an earlier position. Git/Pijul replica observations are passive provenance/replication positions and cannot establish normative ordering. The model is bounded and does not specify a storage engine or prove crash safety of an implementation. The exact module/configuration passed SANY 2.1 and TLC 2.19 on PR #99 head `a5c9845b1df7a36c9b1f23af0a28bdabdd4300f3`: 178,549 states generated, 38,434 distinct, zero remaining, graph depth 9. All six configured invariants and `AppendOnly` passed. See [Architecture 0035](../architecture/0035-canonical-journal-recovery-model.md) and [workflow run 42848709804](https://github.com/Martin-PB/govcheck/actions/runs/42848709804). This is bounded model-checking evidence only; the model abstracts upstream authorization and does not prove implementation durability or eventual recovery.


## Pijul remote boundary model

The new bounded TLA+ model `GovCheckPijulRemoteBoundary` treats the Pijul channel version and native change-set identity as distinct model values. It checks that an applied channel update is bound to the exact candidate/base/policy and an authenticated accepted decision in enforced mode; accepted risk remains distinct from PASS; advisory/admin bypasses are explicitly marked; and post-receive receipt failure cannot undo an already-applied update.

Three TLC configurations (enforced, advisory, administrator-bypassable) are wired into the dedicated workflow. This is a design model only, not a Nest/server implementation or proof of transport interception. See [R-226](../references.md#r-226) and formal artifact catalogue entry `govcheck.pijul-remote-acceptance-boundary`.

## Governance applicability and authority boundary

- [Governance applicability model](../../formal/tla/GovCheckGovernanceApplicability.tla)
- [Authority-binding product model](../../formal/tla/GovCheckGovernanceApplicabilityAuthorityBinding.tla)

The legacy applicability component records an immutable authority principal and revision. The product model composes its real transition relation with the `GovCheckAuthority` initial state while deliberately freezing authority amendments. It checks decision/publication revision binding only under that restricted scope; it is not a refinement for authority succession.
