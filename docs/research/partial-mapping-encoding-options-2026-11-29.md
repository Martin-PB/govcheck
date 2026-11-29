# Partial semantic-mapping contract: encoding options — 2026-11-29

**Status:** non-normative Lean comparison for issue #210. No option is adopted and the production `SemanticBridge` in `Mapping.lean` is unchanged.

## Why this comparison exists

PR #234 established the precise limitation of the current proposition-indexed bridge: because its source and target indices are `Prop`, proof irrelevance prevents the domain predicate from selecting arbitrary subsets of distinct source instances. The current representation can express a proposition-level partial relation, but not a general instance-level subset.

The isolated Lean candidate is in [PartialMappingInstanceCandidates.lean](../../formal/lean/GovCheckCoherence/Reproductions/PartialMappingInstanceCandidates.lean). It is deliberately not imported into the production coherence root. The workflow compiles its [axiom report](../../formal/lean/GovCheckCoherence/PartialMappingInstanceCandidatesAxiomReport.lean) and rejects any unapproved axiom.

## Three candidate encodings

### A. Type-valued source-instance carrier

`TypeIndexedPartialMapping S T` uses a domain predicate `S → Prop`, a map `S → T`, and a proof that mapped domain members satisfy the target predicate.

- **Benefit:** the domain can distinguish individual source instances. The Bool fixture covers `true` and excludes `false`.
- **Limitation:** a Type-valued carrier alone still permits an empty domain. It is not sufficient for operative use.

### B. Dependent witness attached to the mapping

`WitnessedPartialMapping S T` packages the mapping with a witness `∃ s, domain s`.

- **Benefit:** an empty domain cannot inhabit the witnessed type.
- **Limitation:** coverage is coupled to the mapping record. Independent expiry, revocation, re-evaluation or authority attribution requires additional lifecycle structure.

### C. Separately typed, revision-bound coverage claim

`CoverageClaim mapping` is a separate record containing an inhabited-domain witness and a binding to exact source-model, target-model and mapping-profile revisions. `OperativePartialMapping` requires this claim.

- **Benefit:** mapping description and coverage assertion remain distinct logical acts. The claim can later acquire its own authority, validity, supersession and revocation lifecycle without rewriting the mapping proposal.
- **Limitation:** the model needs an explicit rule for who may issue the claim, what evidence/proof is sufficient, and how the binding is verified. Those rules are not implemented here.

The candidate also keeps `proposed`, `approximate`, `traceabilityOnly`, `unsupported`, `unknown`, `conflict`, `stale` and `revoked` in a separate non-operative proposal type. They cannot be passed as an `OperativePartialMapping`.

## Kernel-checked results

The Lean workflow now checks:

1. an instance-indexed domain can distinguish `true` from `false`;
2. a Type-indexed mapping can still have an empty domain;
3. no `CoverageClaim` can exist for an empty domain;
4. every witnessed or operative mapping exposes an inhabited-domain witness.

The candidate declarations are compiled in isolation and their `#print axioms` output is audited against an empty allow-list. The model introduces no axiom and no `sorry`.

## Provisional engineering assessment (not adoption)

Option A is a necessary representation improvement if GovCheck must describe instance-level subsets, but it does not close the empty-domain gap. Option B is the smallest inhabitedness guard. Option C is the strongest candidate for GovCheck's lifecycle model because coverage is an independently reviewable, revision-bound claim that can become stale or be revoked separately from the mapping.

This assessment is not a maintainer decision. Before any normative adoption, the authority must decide:
- whether an operative mapping requires an inhabited domain or permits a formally declared empty relation;
- which proof/evidence class can establish coverage;
- whether the claim is issued by the mapping author, an evaluator, or a separately delegated authority;
- how claims are invalidated when source, target, mapping profile or assumptions change.

## Explicit non-effects

- `Mapping.lean` and its proposition-indexed `SemanticBridge` are unchanged.
- No canonical metamodel relation is added.
- No approximate, provenance-only or traceability-only relation becomes operative.
- No proof or evidence is inferred from the presence of a mapping record.
- Issue #210 remains open for explicit authority arbitration.
