#!/usr/bin/env python3
"""Exercise the pinned upstream engine and Lean checker against a tiny RDFS graph."""
from __future__ import annotations
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path(os.environ["OPEN_ONTOLOGIES"]).resolve()
CHECKER = Path(os.environ["OO_CERT"]).resolve()
FIXTURE = ROOT / "tests/fixtures/open-ontologies/live-smoke.ttl"

def run(args, *, input_text=None):
    return subprocess.run(args, input=input_text, text=True, capture_output=True, timeout=120)

with tempfile.TemporaryDirectory(prefix="govcheck-live-oo-") as td:
    report_path = Path(td) / "evaluation.json"
    proc = run([sys.executable, "-m", "govcheck.open_ontologies", str(FIXTURE),
                "--engine", str(ENGINE), "--checker", str(CHECKER),
                "--profile", "rdfs", "--out", str(report_path)])
    if proc.returncode != 0:
        raise SystemExit(f"adapter failed ({proc.returncode}):\n{proc.stdout}\n{proc.stderr}")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["result"] == "pass", report
    assert report["certificate"]["status"] == "certificate_accepted", report
    assert report["scope"]["status"] == "complete", report
    assert report["certificate"]["derivation_count"] >= 1, report
    assert report["checker"]["result"]["theorem"] == "OOCert.certificate_sound", report

    # Project an actual GovCheck candidate mapping-profile record to RDF.
    # This is deliberately metadata-only: no source QName is expanded and no
    # candidate correspondence is promoted to an operative semantic edge.
    profile_source = ROOT / "formal/fixtures/semantic-mapping-profile.example.json"
    profile_ttl = Path(td) / "candidate-profile.ttl"
    projection_manifest = Path(td) / "candidate-profile-projection.json"
    projection = run([sys.executable, "-m", "govcheck.semantic_mapping_rdf",
                      str(profile_source), "--out", str(profile_ttl),
                      "--manifest", str(projection_manifest)])
    if projection.returncode != 0:
        raise SystemExit(f"GovCheck profile RDF projection failed:\\n{projection.stdout}\\n{projection.stderr}")
    projection_data = json.loads(projection_manifest.read_text(encoding="utf-8"))
    projected = run([sys.executable, "-m", "govcheck.open_ontologies", str(profile_ttl),
                     "--engine", str(ENGINE), "--checker", str(CHECKER),
                     "--profile", "rdfs", "--out", str(Path(td) / "profile-evaluation.json")])
    if projected.returncode != 0:
        raise SystemExit(f"GovCheck profile reasoning failed ({projected.returncode}):\\n{projected.stdout}\\n{projected.stderr}")
    profile_report = json.loads((Path(td) / "profile-evaluation.json").read_text(encoding="utf-8"))
    assert profile_report["result"] == "pass", profile_report
    assert profile_report["certificate"]["derivation_count"] >= 1, profile_report
    assert projection_data["status"] == "candidate", projection_data
    assert projection_data["adoption_status"] == "not-adopted", projection_data
    assert projection_data["semantic_claim"].startswith("metadata-only"), projection_data

    # Independently reproduce a certificate and prove that the checker refuses
    # a false but well-formed conclusion while keeping the valid rule label. This exercises the refusal path of the real binary.
    cert = Path(td) / "direct-certificate"
    store = Path(td) / "store"
    command = f'load "{FIXTURE}"\nreason --profile rdfs --certificate "{cert}"\n'
    engine_run = run([str(ENGINE), "--no-connect", "--data-dir", str(store), "batch", "-"],
                     input_text=command)
    if engine_run.returncode != 0:
        raise SystemExit(f"engine batch failed:\n{engine_run.stdout}\n{engine_run.stderr}")
    asserted, derivations = cert / "asserted.tsv", cert / "derivations.tsv"
    if not asserted.is_file() or not derivations.is_file():
        raise SystemExit("engine did not emit certificate files")
    accepted = run([str(CHECKER), str(asserted), str(derivations)])
    if accepted.returncode != 0:
        raise SystemExit(f"checker rejected engine certificate: {accepted.stdout} {accepted.stderr}")
    lines = derivations.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise SystemExit("expected at least one derivation")
    fields = lines[0].split("\t")
    fields[1] = "<https://forged.example/subject>"
    lines[0] = "\t".join(fields)
    forged = Path(td) / "forged.tsv"
    forged.write_text("\n".join(lines) + "\n", encoding="utf-8")
    refused = run([str(CHECKER), str(asserted), str(forged)])
    if refused.returncode != 1:
        raise SystemExit(f"checker did not refuse forged derivation: exit={refused.returncode}; {refused.stdout} {refused.stderr}")

print("Open Ontologies live integration passed: real engine, accepted certificate, forged-certificate refusal.")
