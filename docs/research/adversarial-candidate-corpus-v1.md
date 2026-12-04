# Adversarial candidate corpus — version 1.9.0

**Status:** version 1.9.0 corpus catalogue with executable-test pointers; not a claim that every attack has a runnable fixture or that the acceptance boundary is deployed.  
**Snapshot:** corpus v1.9.0 audited against source revision `ecb415c1838e1490a587a3b416e7138e1a78ef90`; this refresh adds duplicate job-timeout-key rejection to AC-025.  
**Parent:** [Issue #72](https://github.com/Martin-PB/govcheck/issues/72).  
**French:** [Corpus de candidats adversariaux](adversarial-candidate-corpus-v1.fr.md).  
**Machine-readable manifest:** [`formal/adversarial-candidate-corpus-v1.json`](../../formal/adversarial-candidate-corpus-v1.json).

## 1. Purpose and interpretation

This corpus records positive, adversarial, boundary and currently untested scenarios for the evaluator and acceptance adapters. It is intentionally not a single generic "attack score". Each case states:

- the attack or boundary condition;
- the expected outcome;
- how the candidate and base/policy context are bound;
- the existing test/model/document that supplies evidence;
- the coverage status and residual limitation.

The corpus distinguishes `tested-unit`, `tested-integration`, `model-only`, `planned` and `not-demonstrated`. A test pointer is not a claim that the test was rerun in this change. A model-only case is not an implementation test. A configuration audit is not proof that a forge rejects a real update.

## 2. Binding and provenance

The manifest pins the source snapshot from which its initial test pointers were audited. Unit tests may use deterministic synthetic candidate/base values or generate ephemeral signing keys and policies. The local Git integration tests create exact temporary commit IDs and bind decisions to the old/new/ref tuple at runtime. In each case, the test itself must exercise the exact values it generated or declared; a test result must not be generalized to another candidate or policy.

There is deliberately no shared production trust-policy digest in this corpus. Ephemeral keys and test policies are test material, not GovCheck trust roots. All current entries declare `deploymentStatus: not-demonstrated`: even an isolated Git integration test does not show that the same gate is installed on a production forge.

## 3. Initial coverage map

| Case range | Area | Existing evidence | Current status |
|---|---|---|---|
| AC-001–AC-003 | Acceptance decision, report digest, candidate binding, PASS/risk distinction | `tests/test_acceptance_decision.py` | Unit-tested |
| AC-004–AC-005 | DSSE signature, signer role/principal, key expiry/revocation | `tests/test_attestation_verify.py` | Unit-tested with synthetic keys |
| AC-006–AC-009 | Gate result handling, exact tuple/pins, protected refs and explicit risk path | `tests/test_govcheck_git_pre_receive.py` | Unit-tested |
| AC-010–AC-011 | Stale decision and real local bare-Git receive behavior | `tests/test_pre_receive_acceptance_integration.py`, `tests/test_govcheck_git_pre_receive_integration.py` | Isolated integration-tested |
| AC-012–AC-013 | Forge ruleset configuration and non-applicable refs | `tests/test_govcheck_forge.py`, `tests/test_govcheck_git_pre_receive.py` | Unit-tested; configuration only |
| AC-014–AC-015 | Journal concurrency and canonical JSON parsing | `tests/test_journal.py` | Unit-tested |
| AC-016 | Enforced/advisory/admin-bypass acceptance-boundary abstraction | `formal/tla/GovCheckAcceptanceBoundary.tla` and configurations | Model-only |
| AC-017 | Workflow path-filter symmetry, reusable-workflow routing, unsupported path syntax and model-input routing | `tests/test_ci_workflow_routing_audit.py` | Unit-tested on synthetic repository fixtures; not a forge gate |
| AC-018 | Stale TLC report replay across model/config/workflow/report revisions | `tests/test_tlc_run_manifest.py` | Unit-tested on synthetic Git repositories; unsigned manifest, not hosted-run attestation |
| AC-019 | Lean `sorry`/unapproved-axiom injection and explicit report inventory completeness | Isolated Lean fixture, axiom report auditor and report-inventory auditor/tests | Integration-tested in CI; synthetic hostile fixture; inventory complete relative to explicit directives |
| AC-020 | Real GitHub protected-ref rejection and bypass | Acceptance-boundary research and live configuration still need verification | Not demonstrated; tracked by #45 |
| AC-023 | Report-only workflow is not a mandatory acceptance check under the live ruleset | Synthetic live-shape ruleset fixture; read-only audit test | Unit-tested configuration finding; deployment gate not demonstrated; tracked by #45 |
| AC-024 | Omitted, duplicate or unrequested Lean axiom-report declaration | `scripts/audit-lean-axiom-inventory.py`, `tests/test_lean_axiom_inventory.py` | Unit-tested report completeness relative to explicit directives |\n| AC-025 | Duplicate `timeout-minutes` YAML keys in a hosted job, including a safe first value followed by an excessive value | `scripts/audit-ci-workflow-routing.py`, `tests/test_ci_workflow_routing_audit.py` | Unit-tested ambiguity rejection; no sandbox or trusted CI claim |
| AC-021 | Pijul remote/Nest enforcement bypass | Local observer rejects remote-acceptance claims (`test_remote_acceptance_claim_is_not_a_supported_observation_kind`) | Unit-tested unsupported boundary; actual remote enforcement not demonstrated |
| AC-022 | Malicious repository-controlled check execution, secret exfiltration and resource exhaustion | Architecture 0006; candidate issue #218 | Planned; no sandbox selected |

The machine-readable manifest is the source of the case IDs and exact evidence pointers. Version 1.5.0 refreshes the source snapshot and records AC-021 as unit-tested: the local Pijul provenance observer rejects a `remote-accepted` observation kind and leaves the journal unchanged. This establishes only that the observer does not overclaim remote acceptance; it does not enforce Pijul/Nest remote pushes. Version 1.4.0 recorded AC-023 as unit-tested: the ruleset audit rejects an empty required-status-check list and reports the acceptance gate as not established. The test uses a synthetic payload shaped like the observed live ruleset; it does not exercise a real protected-ref update. Version 1.3.0 recorded AC-019 as tested: the pinned Lean workflow compiles an isolated fixture containing `sorryAx` and an unapproved named axiom, then requires the report auditor to reject both. The hostile fixture is not imported into the production proof library. The manifest records checkout/run metadata, model/config/reusable-workflow Git blobs, a discoverable caller-workflow blob, and report digests; tests reject drift and replay. It is unsigned and does not bind governance revision/evaluator identity or authenticate GitHub's hosted execution. It is not proof of a mandatory check. AC-017 now maps the existing synthetic workflow-routing tests: asymmetric PR/push path filters, missing or unrouted reusable workflows, unsupported path syntax, unjustified globs and model-input routing. These tests do not prove a live GitHub required-check gate. AC-023 records the distinct live gap: the report-only workflow is not a mandatory check under the current ruleset. `tests/test_adversarial_candidate_corpus.py` checks manifest identity/versioning, unique IDs, required semantics, evidence-file existence and referenced Python test-method names. This integrity test does not itself execute the underlying attacks.

## 4. Important limits

1. **No production enforcement claim.** The current local Git hook prototype is not a GitHub App or a live hosted-merge gate.
2. **No synthesized independent reviewer.** Test keys and fixture principals do not establish an independent human reviewer.
3. **No general Pijul enforcement.** A local hook is not a mandatory remote acceptance boundary.
4. **No arbitrary project-code sandbox.** Execution isolation, secret minimization and resource budgets remain candidate work in #218.
5. **Partial AC-018 coverage only.** Synthetic tests now reject stale model/config/workflow/report inputs. The unsigned manifest does not authenticate the hosted run or bind governance revision/evaluator identity; AC-019's Lean `sorry`/axiom injection is integration-tested in the pinned workflow; broader automatic declaration discovery and full transitive dependency coverage remain open as described below.

## 5. Next increments

- AC-019 now checks report completeness against explicit `#print axioms` directives in the selected report sources. Automatic discovery of all production/imported declarations and full transitive dependency coverage remain open; they are distinct from completeness of the captured report. Expand AC-017 only for workflow-tampering paths not covered by the routing audit.
- Extend the corpus with the specific attack paths and trust assumptions from Architecture 0006.
- Bind any new test report to the corpus revision, test/tool version, exact candidate/base, applicable policy and verifier identity.
- Add a real forge-boundary experiment only when its required configuration and test environment are explicitly authorized and available.

This catalogue does not adopt a new normative rule, modify the branch-protection configuration or claim that a planned case is already tested.


## 6. Version 1.6.0 update — Lean axiom report completeness

The pinned Lean workflow now captures and audits the output of the main prototype, evidence-mapping composition, risk-semantics and bridge-composition axiom reports, as well as the instance-indexed mapping candidate report and the isolated hostile proof fixture. The new `audit-lean-axiom-inventory.py` compares every explicit `#print axioms` directive in each report source with the captured output and rejects missing, ambiguous, duplicate or unrequested declarations. Unit tests cover each failure mode; AC-024 records this boundary.

This closes the gap between a report source and its captured report, not the broader question of automatic inventory of every declaration in every imported production module. The separate axiom auditor still uses an explicit allow-list for standard Lean axioms and rejects unapproved dependencies. The hosted workflow remains candidate-controlled and is not independently authenticated; no deployment or mandatory forge gate is claimed.


## 7. Version 1.7.0 update — AC-022 request-envelope contract

AC-022 now has unit-level coverage for the proposed declarative execution envelope: [schema](../../formal/schemas/candidate-execution-request.schema.json), P0 no-execution fixture, and [semantic auditor](../../scripts/audit-candidate-execution-request.py). The tests reject secret exposure, unrestricted network destinations, host mounts/runtime sockets, missing resource budgets, silent profile downgrade, non-ephemeral P2 workers, and commands attached to P0. A synthetic P2 envelope is accepted as a **valid request shape only**; the auditor explicitly returns `executionPerformed=false` and `executionAuthorizedByAuditor=false`.

This changes AC-022 from planned to `tested-unit`, not to sandbox-tested. No hostile command is executed, no backend is selected, and deployment remains `not-demonstrated`. Architecture 0043 remains proposed and issue #218 remains open for authority/profile adoption and platform-specific containment tests.


## 8. Version 1.8.0 update — malformed execution-envelope inputs

AC-022 now also records negative tests for non-string/list/object/boolean/null profile values and boolean scratch-size limits. The auditor returns structured findings for malformed profile types rather than raising a Python type error, and does not treat `true` as a positive integer budget. These tests improve robustness of the declarative request auditor only; they do not execute candidate code or demonstrate a sandbox/backend. The corpus source snapshot is pinned to `9a519db4a65bea115994435898ea70296984900a`.


## 9. Version 1.9.0 update — duplicate hosted-job timeout keys

AC-025 records a parser-ambiguity case discovered while reviewing the new wall-clock timeout audit. A job that declared `timeout-minutes: 30` followed by `timeout-minutes: 999` was not rejected: the audit selected only the first matching key. The audit now reports duplicate timeout declarations even when the first value is within bounds, and a regression test exercises that exact adversarial shape. This closes only the duplicate-key blind spot in the constrained text audit; it does not make candidate-controlled CI an independent trust boundary or provide OS-level resource isolation.
