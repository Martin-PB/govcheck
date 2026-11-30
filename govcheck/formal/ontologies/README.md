# GovCheck semantic-mapping profile RDF vocabulary v1

**Status:** implemented descriptive vocabulary; non-operative. It serializes the metadata of candidate mapping profiles. It is not the canonical GovCheck ontology and does not adopt any source-to-GovCheck relation mapping.

## Vocabulary boundary

The vocabulary defines only three metadata node classes:

- `gc:SemanticMappingProfile`
- `gc:SourceRelation`
- `gc:CandidateRelation`

Its RDFS domain/range declarations classify these metadata nodes from their descriptive identifiers and links. They do not define the meaning of SACM, PROV-O, GSN, SysML, ReqIF or OSLC relations. Source relation identifiers, QNames, endpoint type names and candidate relation identifiers remain literals.

No `owl:sameAs`, `owl:equivalentProperty`, semantic refinement, entailment, satisfaction, proof or authorization is asserted. The projection accepts only schema version 1 profiles explicitly marked `not-adopted` with source-native payload preservation set to true.

## Use

The projection module concatenates this vocabulary with the descriptive profile data and emits a manifest containing source JSON, vocabulary and output RDF SHA-256 digests:

    python3 -m govcheck.semantic_mapping_rdf formal/fixtures/semantic-mapping-profile.example.json --out profile.ttl --manifest projection.json

The actual v2.1.0 Open Ontologies engine and `oo-cert` checker execute this projection in the live integration workflow. See [Architecture 0040](../../../docs/architecture/0040-open-ontologies-reasoning-adapter.md).

A change to this vocabulary changes the meaning or classification of projection metadata and must therefore be reviewed as a versioned formal artefact. Do not silently edit v1 to introduce operative source mappings.
