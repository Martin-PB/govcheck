"""Lossless descriptive RDF projection for candidate semantic-mapping profiles.

This projection encodes GovCheck profile metadata only. It does not activate a
mapping, expand source QNames, assert semantic equivalence, or map source
relations to operative GovCheck relations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

PROJECTION_ID = "govcheck.semantic-mapping-profile-rdf/1"
GC = "urn:govcheck:vocab:semantic-mapping-profile#"
BASE = "urn:govcheck:semantic-mapping-profile:"

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def literal(value: object) -> str:
    # JSON string escaping is compatible with Turtle quoted-string escaping.
    return json.dumps(str(value), ensure_ascii=False)

def iri(value: str) -> str:
    return f"<{value}>"

def render_profile(profile: dict) -> str:
    required = {"profileId", "profileRevision", "status", "sourceRelation",
                "candidateRelation", "mapping", "applicability", "authority",
                "provenance", "proofObligations", "limitations"}
    missing = sorted(required - profile.keys())
    if missing:
        raise ValueError(f"semantic mapping profile is missing fields: {', '.join(missing)}")
    if profile.get("schemaVersion") != 1:
        raise ValueError("unsupported semantic mapping profile schema version")
    if profile["status"] not in {"candidate", "unsupported", "unknown", "conflict", "stale", "rejected"}:
        raise ValueError("profile status is not a non-operative candidate status")
    if profile["authority"].get("adoptionStatus") != "not-adopted":
        raise ValueError("RDF projection accepts only explicitly non-adopted mapping profiles")
    if profile["mapping"].get("sourceNativePayloadPreserved") is not True:
        raise ValueError("source-native payload preservation must be explicit")
    profile_uri = BASE + quote(profile["profileId"], safe=".-_")
    source_uri, candidate_uri = profile_uri + "/source", profile_uri + "/candidate"
    lines = [
        "@prefix gc: <urn:govcheck:vocab:semantic-mapping-profile#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "# These RDFS declarations type the projection's metadata nodes only.",
        "# They make no claim about the semantics of the referenced source relation.",
        "gc:profileId rdfs:domain gc:SemanticMappingProfile ; rdfs:range xsd:string .",
        "gc:sourceRelationId rdfs:domain gc:SourceRelation ; rdfs:range xsd:string .",
        "gc:candidateRelationId rdfs:domain gc:CandidateRelation ; rdfs:range xsd:string .",
        "gc:sourceRelation rdfs:domain gc:SemanticMappingProfile ; rdfs:range gc:SourceRelation .",
        "gc:candidateRelation rdfs:domain gc:SemanticMappingProfile ; rdfs:range gc:CandidateRelation .",
        "",
        f"{iri(profile_uri)} gc:schemaVersion {literal(profile.get('schemaVersion', 1))}^^xsd:integer ;",
        f"    gc:profileId {literal(profile['profileId'])} ;",
        f"    gc:profileRevision {literal(profile['profileRevision'])} ;",
        f"    gc:status {literal(profile['status'])} ;",
        f"    gc:sourceRelation {iri(source_uri)} ;",
        f"    gc:candidateRelation {iri(candidate_uri)} ;",
        f"    gc:semanticPreservation {literal(profile['mapping']['semanticPreservation'])} ;",
        f"    gc:sourceNativePayloadPreserved \"true\"^^xsd:boolean ;",
        f"    gc:applicabilityScope {literal(profile['applicability']['scope'])} ;",
        f"    gc:applicabilityStatus {literal(profile['applicability']['status'])} ;",
        f"    gc:applicabilityRevision {literal(profile['applicability']['revision'])} ;",
        f"    gc:authorityAdoptionStatus {literal(profile['authority']['adoptionStatus'])} ;",
        f"    gc:authorityRequiredDecision {literal(profile['authority']['requiredDecision'])} ;",
        f"    gc:sourceReference {literal(profile['provenance']['sourceReference'])} ;",
        f"    gc:recordedBy {literal(profile['provenance']['recordedBy'])} .",
        f"{iri(source_uri)} gc:sourceRelationId {literal(profile['sourceRelation']['relationId'])} ;",
        f"    gc:sourceStandard {literal(profile['sourceRelation']['standard'])} ;",
        f"    gc:sourceVersion {literal(profile['sourceRelation']['version'])} ;",
        f"    gc:sourceElement {literal(profile['sourceRelation']['element'])} ;",
        f"    gc:sourceDirection {literal(profile['sourceRelation']['direction'])} .",
        f"{iri(candidate_uri)} gc:candidateRelationId {literal(profile['candidateRelation']['relationId'])} ;",
        f"    gc:semanticClass {literal(profile['candidateRelation']['semanticClass'])} ;",
        f"    gc:disposition {literal(profile['candidateRelation']['disposition'])} ;",
        f"    gc:rationale {literal(profile['candidateRelation']['rationale'])} .",
    ]
    for value in profile["sourceRelation"]["domainTypes"]:
        lines.append(f"{iri(source_uri)} gc:sourceDomainType {literal(value)} .")
    for value in profile["sourceRelation"]["rangeTypes"]:
        lines.append(f"{iri(source_uri)} gc:sourceRangeType {literal(value)} .")
    for value in profile["mapping"]["declaredLosses"]:
        lines.append(f"{iri(profile_uri)} gc:declaredLoss {literal(value)} .")
    for value in profile["proofObligations"]:
        lines.append(f"{iri(profile_uri)} gc:proofObligation {literal(value)} .")
    for value in profile["limitations"]:
        lines.append(f"{iri(profile_uri)} gc:limitation {literal(value)} .")
    for cardinality_name, cardinality in (
        ("source", profile["sourceRelation"].get("sourceCardinality")),
        ("target", profile["sourceRelation"].get("targetCardinality")),
    ):
        if cardinality is None:
            continue
        lines.append(f"{iri(source_uri)} gc:{cardinality_name}CardinalityMinimum {literal(cardinality['minimum'])}^^xsd:integer .")
        maximum = cardinality.get("maximum")
        if maximum is None:
            lines.append(f"{iri(source_uri)} gc:{cardinality_name}CardinalityMaximumUnbounded \"true\"^^xsd:boolean .")
        else:
            lines.append(f"{iri(source_uri)} gc:{cardinality_name}CardinalityMaximum {literal(maximum)}^^xsd:integer .")
    provenance = profile["provenance"]
    if provenance.get("sourceFragment"):
        lines.append(f"{iri(profile_uri)} gc:sourceFragment {literal(provenance['sourceFragment'])} .")
    if provenance.get("sourceDigest"):
        lines.append(f"{iri(profile_uri)} gc:sourceDigest {literal(provenance['sourceDigest'])} .")
    if provenance.get("retrievedAt"):
        lines.append(f"{iri(profile_uri)} gc:retrievedAt {literal(provenance['retrievedAt'])}^^xsd:dateTime .")
    return "\n".join(lines) + "\n"

def project_file(source: Path, destination: Path) -> dict:
    source, destination = source.resolve(), destination.resolve()
    profile = json.loads(source.read_text(encoding="utf-8"))
    rendered = render_profile(profile)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(rendered, encoding="utf-8")
    return {
        "projection": PROJECTION_ID,
        "source": str(source),
        "source_sha256": sha256(source),
        "output": str(destination),
        "output_sha256": sha256(destination),
        "profile_id": profile["profileId"],
        "profile_revision": profile["profileRevision"],
        "status": profile["status"],
        "adoption_status": profile["authority"]["adoptionStatus"],
        "semantic_claim": "metadata-only; no operative mapping or source-relation equivalence asserted"
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args(argv)
    manifest = project_file(args.profile, args.out)
    rendered = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(rendered, encoding="utf-8")
    print(rendered, end="")

if __name__ == "__main__":
    main()
