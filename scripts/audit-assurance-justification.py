#!/usr/bin/env python3
"""Audit typed assurance-claim/evidence links without inferring truth or acceptance."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

METHODS = {
    "empirical-execution",
    "model-checking",
    "program-verification",
    "theorem-proving",
    "implementation-conformance",
    "normative-fidelity",
    "acceptance",
}
METHOD_CLAIM_KINDS = {
    "empirical-execution": {"implementation-property"},
    "model-checking": {"model-property"},
    "program-verification": {"model-property", "formal-theorem", "implementation-property"},
    "theorem-proving": {"model-property", "formal-theorem", "implementation-property"},
    "implementation-conformance": {"conformance"},
    "normative-fidelity": {"normative-fidelity"},
    "acceptance": {"acceptance-decision"},
}


def audit(graph: Any) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    def add(code: str, location: str, message: str) -> None:
        findings.append({"code": code, "location": location, "message": message})

    if not isinstance(graph, dict):
        return {"status": "invalid", "findings": [{"code": "root-type", "location": "/", "message": "graph root must be an object"}], "claimStatuses": {}}
    claims = graph.get("claims", [])
    evidence = graph.get("evidence", [])
    links = graph.get("links", [])
    if not isinstance(claims, list) or not isinstance(evidence, list) or not isinstance(links, list):
        return {"status": "invalid", "findings": [{"code": "collection-type", "location": "/", "message": "claims, evidence and links must be arrays"}], "claimStatuses": {}}

    claim_by_id: dict[str, dict] = {}
    evidence_by_id: dict[str, dict] = {}
    for i, claim in enumerate(claims):
        loc = f"/claims/{i}"
        if not isinstance(claim, dict):
            add("claim-type", loc, "claim must be an object")
            continue
        cid = claim.get("claimId")
        if not isinstance(cid, str) or not cid:
            add("claim-id", loc, "claimId must be a non-empty string")
        elif cid in claim_by_id:
            add("duplicate-claim", loc, f"duplicate claimId: {cid}")
        else:
            claim_by_id[cid] = claim
    for i, item in enumerate(evidence):
        loc = f"/evidence/{i}"
        if not isinstance(item, dict):
            add("evidence-type", loc, "evidence must be an object")
            continue
        eid = item.get("evidenceId")
        if not isinstance(eid, str) or not eid:
            add("evidence-id", loc, "evidenceId must be a non-empty string")
        elif eid in evidence_by_id:
            add("duplicate-evidence", loc, f"duplicate evidenceId: {eid}")
        else:
            evidence_by_id[eid] = item

    linked_by_claim: dict[str, set[str]] = {cid: set() for cid in claim_by_id}
    linked_evidence: set[str] = set()
    for i, link in enumerate(links):
        loc = f"/links/{i}"
        if not isinstance(link, dict):
            add("link-type", loc, "link must be an object")
            continue
        cid, eid, relation = link.get("claimId"), link.get("evidenceId"), link.get("relation")
        claim, item = claim_by_id.get(cid), evidence_by_id.get(eid)
        if claim is None:
            add("unknown-claim", loc, f"link references unknown claimId: {cid}")
            continue
        if item is None:
            add("unknown-evidence", loc, f"link references unknown evidenceId: {eid}")
            continue
        linked_by_claim[cid].add(eid)
        linked_evidence.add(eid)
        if relation not in {"supports", "refutes"}:
            add("link-relation", loc, "relation must be supports or refutes")
        expected_result = relation
        if item.get("result") != expected_result:
            add("result-relation-mismatch", loc, f"{relation} link requires evidence result {expected_result!r}; got {item.get('result')!r}")
        method = item.get("methodClass")
        allowed = claim.get("admissibleMethods", [])
        if method not in allowed:
            add("method-not-admissible", loc, f"method {method!r} is not declared admissible by claim {cid}")
        if method not in METHOD_CLAIM_KINDS or claim.get("kind") not in METHOD_CLAIM_KINDS.get(method, set()):
            add("method-claim-kind-mismatch", loc, f"method {method!r} cannot establish claim kind {claim.get('kind')!r} in this profile")
        if item.get("subject") != claim.get("subject"):
            add("subject-revision-mismatch", loc, "evidence and claim must bind the exact same artifactId and revision")
        if not isinstance(link.get("rationale"), str) or not link.get("rationale", "").strip():
            add("missing-link-rationale", loc, "each evidence-to-claim relation needs a non-empty rationale")

    claim_statuses: dict[str, str] = {}
    for cid, claim in claim_by_id.items():
        required = claim.get("requiredEvidenceIds", [])
        if not isinstance(required, list):
            add("required-evidence-type", f"/claims/{cid}/requiredEvidenceIds", "requiredEvidenceIds must be an array")
            required = []
        missing = sorted(set(required) - linked_by_claim.get(cid, set()))
        if missing:
            add("required-evidence-unlinked", f"/claims/{cid}/requiredEvidenceIds", "required evidence has no relation to this claim: " + ", ".join(missing))
        relevant = [evidence_by_id[eid] for eid in linked_by_claim.get(cid, set()) if eid in evidence_by_id]
        outcomes = {item.get("result") for item in relevant}
        if "conflict" in outcomes or ("supports" in outcomes and "refutes" in outcomes):
            status = "conflict"
        elif "refutes" in outcomes:
            status = "refuted"
        elif required and not missing and relevant and all(item.get("result") == "supports" for item in relevant):
            status = "supported-by-declared-evidence"
        elif not relevant or any(value in outcomes for value in {"unknown", "not-run", "unsupported", "incomplete", "inconclusive"}):
            status = "unknown"
        else:
            status = "incomplete"
        claim_statuses[cid] = status

    return {
        "status": "invalid" if findings else "valid",
        "findingCount": len(findings),
        "findings": findings,
        "claimStatuses": claim_statuses,
        "limits": [
            "This audit checks declared link typing and exact subject identity only.",
            "It does not establish semantic scope adequacy, evidence truth, authority, freshness, graph completeness, or acceptance.",
            "A supported-by-declared-evidence status is not a truth claim or an acceptance decision."
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path, help="path to a JSON justification graph")
    parser.add_argument("--pretty", action="store_true", help="pretty-print the JSON report")
    args = parser.parse_args()
    try:
        graph = json.loads(args.graph.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "setup-error", "message": str(exc)}), file=sys.stderr)
        return 2
    report = audit(graph)
    print(json.dumps(report, indent=2 if args.pretty else None, sort_keys=True))
    return 0 if report["status"] == "valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
