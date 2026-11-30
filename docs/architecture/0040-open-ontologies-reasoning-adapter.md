# Architecture 0040 — Open Ontologies reasoning-engine adapter

**Status:** implemented as an optional adapter. The v2.1.0 Linux engine/checker path is exercised by live CI with release-digest verification and both valid and forged certificate cases.\n\n**External reference:** [R-259](../references.md#r-259) in the reference catalogue. This record does not adopt Open Ontologies as GovCheck's normative metamodel, policy authority, or mandatory dependency.

## 1. Decision boundary

GovCheck may invoke [Open Ontologies](https://github.com/fabio-rovai/open-ontologies) as an optional local RDF/OWL reasoning engine through a narrow subprocess adapter. The engine is not embedded, vendored, hosted, or exposed as a required MCP service. The upstream release baseline is 2.1.0 (MIT); the adapter pins that expected CLI version and records the executable digest.

The adapter consumes an explicit RDF/OWL document. It does not yet translate GovCheck's canonical governance records or SACM into RDF. Such a translation requires a separately justified, versioned semantic mapping and must preserve source-native artefacts.

## 2. Execution contract

1. The caller supplies one RDF/OWL input document and chooses an explicitly supported rule profile: rdfs, owl-rl, or owl-rl-ext.
2. The adapter runs the local engine in a temporary data directory using its batch CLI.
3. It requests a derivation certificate and requires the engine to declare a complete scope.
4. It invokes the separate oo-cert executable on the emitted asserted and derivation files.
5. It emits a machine-readable GovCheck evaluation with input digest, engine/checker identity and digest, version, profile, scope, counts, checker output, assumptions and limitations.
6. Exit status is 0 only for an accepted certificate, 1 for an explicit certificate refusal, and 2 for unavailable, incomplete, mismatched or otherwise unknown execution.

The adapter defaults to Open Ontologies 2.1.0 and pins both the engine and `oo-cert` Linux x86_64 release executables by the SHA-256 digests published for v2.1.0. The v2.1.0 release also publishes macOS/Windows engine binaries, but its `oo-cert` release asset is Linux-only; this live CI path therefore establishes Linux x86_64 support only. Other platforms require a separately built/obtained checker and explicit digest overrides, plus their own live validation. The upstream CLI does not expose a `--version` option, so the adapter establishes release identity by exact binary digest rather than relying on a guessed version command. A version or build change requires review and explicit digest overrides (`--expected-engine-sha256`, `--expected-checker-sha256`); an absent or mismatched digest remains unknown. The checker is independently installed/configured (OO_CERT or --checker); it is not silently downloaded or built during a governance check.

## 3. Assurance semantics

The result pass means only that oo-cert accepted the derivation certificate under the checker theorem and the reported scope was explicitly complete. It does not mean asserted triples are true, authorized, or complete; that conceptual relations are justified; that the selected profile covers all OWL semantics; that the engine faithfully represented every external source; or that a GovCheck requirement, risk, exception, release or governance decision is satisfied.

Fail means the independent checker explicitly refused the certificate. Unknown is fail-closed and includes missing tools, version mismatch, engine failure, missing files, incomplete scope and malformed checker output. SHACL validation, satisfiability opinions, model checking and theorem proof remain separate methods and result types.

## 4. Trust boundary and residual risks

The adapter uses a temporary working directory and does not accept a certificate supplied by an untrusted caller: the engine creates the files and the configured checker evaluates them in the same invocation. The checker executable itself remains a trust anchor; the adapter now compares its SHA-256 to the pinned upstream release digest and records both expected and observed values. This establishes byte identity with the published asset, not the soundness of the release pipeline or the Lean source/build provenance. Deployment must still govern the trust in that upstream release.

The adapter currently handles one explicit RDF/OWL file. It does not infer a complete graph from a directory, network endpoint, SACM XMI, or GovCheck JSON. It does not yet bind a certificate to a GovCheck lifecycle subject, governance revision, repository tree, authority context or journal position. It is therefore an analysis adapter, not an acceptance gate.

## 5. Reproduction

Install the upstream open-ontologies 2.1.0 binary and build/install the matching Lean checker as documented upstream. Then run:

    python3 -m govcheck.open_ontologies path/to/ontology.ttl --profile owl-rl --out evaluation.json

Set OPEN_ONTOLOGIES and OO_CERT to explicit executable paths where needed. The ordinary unit tests mock both executables. A separate path-filtered GitHub Actions workflow downloads the v2.1.0 Linux assets, verifies their published SHA-256 digests, runs a real RDFS derivation through the adapter, and checks both acceptance and deliberate certificate forgery refusal.

## 6. Candidate semantic-mapping profile projection

`govcheck/semantic_mapping_rdf.py` and the versioned vocabulary `govcheck/formal/ontologies/semantic-mapping-profile-v1.ttl` provide a deliberately narrow bridge for the current research-stage semantic-mapping profile format. The projection manifest binds the source JSON, vocabulary and generated RDF with separate SHA-256 digests. It serializes profile metadata into a GovCheck-owned RDF vocabulary while preserving source relation identifiers, source versions, endpoint type names and cardinalities, candidate relation identifiers, applicability, authority status, provenance digests/timestamps, proof obligations and limitations. Source QNames remain literals: the projection does not expand them into external IRIs, assert `owl:sameAs`/`owl:equivalentProperty`, or activate a candidate correspondence.

The projection refuses profiles not explicitly marked `not-adopted` or not explicitly preserving the source-native payload. It emits a manifest binding the JSON source digest to the generated RDF digest. The RDFS domain/range declarations classify only the projection's metadata nodes (`SemanticMappingProfile`, `SourceRelation`, `CandidateRelation`). They do not assert anything about the truth or semantics of the source relation.

Reproduce the projection:

    python3 -m govcheck.semantic_mapping_rdf formal/fixtures/semantic-mapping-profile.example.json --out profile.ttl --manifest projection.json

The live integration workflow now runs this GovCheck-generated RDF through Open Ontologies and checks the resulting certificate. This demonstrates that a real GovCheck research artefact can enter the engine without silently promoting its candidate semantics.

## 7. Next obligations

- Define and justify a GovCheck-to-RDF mapping without collapsing SACM source identity or normative authority.
- Bind graph digest, scope and certificate to the exact lifecycle subject and governance context.
- Review upstream release provenance and the trust placed in the upstream binary publication pipeline.
- Add negative fixtures for malformed RDF, wrong-profile semantics, scope substitution and certificate/input mismatch.
- Decide separately whether the adapter belongs in the reusable package and which projects opt in.
