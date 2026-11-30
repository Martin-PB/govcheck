# 0042 — Typed assurance justification graph profile

**Status:** proposed machine-checkable profile; not normative adoption.  
**Issue:** #69.  
**Date:** 2026-11-30.  
**French:** [0042 — Profil de graphe typé de justification d'assurance](0042-typed-assurance-justification-graph.fr.md).

## 1. Purpose

Specification 0005 and Architecture 0021 define the assurance vocabulary and proposed argument/freshness semantics. PR #229 added worked mixed-chain examples. The missing executable slice was a validator that prevents a declared evidence item from being attached to a claim using an incompatible method or a different subject revision.

This profile adds:
- `formal/schemas/assurance-justification-graph.schema.json`;
- synthetic graph `formal/fixtures/assurance-justification-graph.example.json`;
- semantic auditor `scripts/audit-assurance-justification.py`;
- positive and adversarial unit tests.

It is a deliberately narrow contract, not a new assurance metamodel and not an implementation of the complete argument graph in Architecture 0021.

## 2. Record structure

A graph contains:
- a stable graph ID and repository/candidate context;
- claims with stable ID, kind, proposition, exact artifact revision, scope, admissible method classes, required evidence IDs, structured assumptions and limitations;
- evidence records with method class, exact artifact revision, scope, result, assumptions, limitations, tool and provenance;
- explicit `supports` or `refutes` links, each with a rationale.

Assumptions preserve an ID, statement, source, accountable owner, scope, validity and falsification condition. They are not converted into evidence or silently dropped by a summary.

## 3. Method-to-claim admissibility

The current profile intentionally restricts the mapping:

| Evidence method | Claim kind allowed by this profile | Explicitly not implied |
|---|---|---|
| Empirical execution (unit/integration/property/static analysis) | Scoped implementation-property | Universal correctness, model property, theorem or conformance |
| Model checking | Model-property | Implementation behavior or unbounded theorem |
| Program verification / theorem proving | Model-property, formal theorem or implementation-property, only for the exact subject and declared scope | Normative interpretation or acceptance |
| Implementation conformance | Conformance | Proof of the source model itself |
| Normative fidelity | Normative-fidelity | Authority to adopt the normative source |
| Acceptance | Acceptance-decision | Truth of every technical claim |

The auditor rejects method/claim-kind mismatch, evidence/claim subject-revision mismatch, link/outcome mismatch, unadmissible methods, unknown references and required evidence that is not linked.

A claim's status is reported as `supported-by-declared-evidence`, `refuted`, `conflict`, `unknown` or `incomplete`. This status is a result of the declared graph only; it is not a truth claim, freshness determination or acceptance decision.

## 4. Invariants and negative cases

The test suite includes:
1. a valid mixed graph with separate model-checking and implementation-test claims and an unresolved conformance claim;
2. attempted promotion of unit-test evidence to a model-property claim;
3. evidence bound to a different model revision;
4. a `supports`/`refutes` link that disagrees with the evidence outcome;
5. missing required evidence;
6. simultaneous support and refutation retained as conflict;
7. acceptance method applied to a technical model claim.

The profile does not infer a relation from proximity, narrative order or an aggregate label. A conformance claim with no conformance evidence remains unknown even when its model and implementation each have favorable evidence.

## 5. Validation

Run:

```sh
python3 scripts/validate-formal-fixtures.py --root .
python3 scripts/audit-assurance-justification.py formal/fixtures/assurance-justification-graph.example.json --pretty
python3 -m unittest discover -s tests -p 'test_assurance_justification.py' -v
python3 -m unittest discover -s tests -p 'test_formal_fixture_validation.py' -v
cd formal/tla && java -cp tla2tools.jar tlc2.TLC -config GovCheckAssurance.cfg GovCheckAssurance
```

The schema validator checks Draft 2020-12 structure. The semantic auditor checks typed links and exact subject identity. These tools are complementary and neither proves semantic scope adequacy, evidence truth, authority, freshness, graph completeness, or acceptance.

## 6. Deliberate limits and next decision

- Claim-to-claim decomposition, graph acyclicity, transitive evidence closure and freshness/invalidation remain in Architecture 0021/TLA+; this new auditor does not independently recompute them.
- The TLA+ assurance model now checks the same method-to-claim admissibility mapping for its concrete two-claim fixture. It checks direct evidence attachments, not every ancestor in the transitive closure: a unit test may support an implementation subclaim without being reinterpreted as evidence for its parent model claim. The invariant is deliberately static and does not yet ingest arbitrary JSON graphs or prove that the Python auditor and TLA+ model are extensionally equivalent.
- Method admissibility is a proposed profile. It does not settle whether every repository must use it or whether a maintainer may define additional method classes.
- The package's existing assurance-evaluation schema is not replaced or silently tightened.
- Specification 0005 and this profile remain proposed. No acceptance policy, authority regime, or repository enforcement is adopted by this record.

Issue #69 remains open for maintainer decision on the normative method/claim contract and its integration with the assurance model. The implementation and tests here make the proposal reviewable and falsifiable without pretending that design work itself is adoption.
