"""GovCheck adapter for the Open Ontologies RDF/OWL reasoning engine.

The adapter consumes an explicit RDF/OWL file. It does not infer semantic
mappings from GovCheck JSON/SACM and never authorizes governance decisions.
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path

ENGINE_VERSION = "2.1.0"
ENGINE_SHA256 = "ead03c7148a66ea0fe01cbdaa289d47361c2a4d54619a60f805a72a2c57e81bb"
CHECKER_SHA256 = "68223b4db193783a52bd2810a66ce2ad3a3780f963a5ef84753564c051e3e532"
PROFILES = ("rdfs", "owl-rl", "owl-rl-ext")

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def binary_digest(command: str):
    resolved = shutil.which(command)
    if not resolved:
        return None
    try:
        return sha256(Path(resolved))
    except OSError:
        return None

def parse_scope(path: Path) -> tuple[dict[str, str], list[str], list[tuple[str, str]]]:
    if not path.is_file():
        raise ValueError("scope.tsv is missing")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "oo-scope/1":
        raise ValueError("scope.tsv has an unknown or missing format header")
    scope: dict[str, str] = {}
    graphs: list[str] = []
    excluded: list[tuple[str, str]] = []
    for line in lines[1:]:
        parts = line.split("\\t")
        if len(parts) == 2 and parts[0] == "graph":
            graphs.append(parts[1])
            continue
        if len(parts) == 3 and parts[0] == "excluded":
            excluded.append((parts[1], parts[2]))
            continue
        if len(parts) != 2 or not parts[0]:
            raise ValueError(f"scope.tsv contains a malformed record: {line!r}")
        key, value = parts
        if key in scope:
            raise ValueError(f"scope.tsv repeats the {key!r} field")
        scope[key] = value
    if "complete" not in scope or "selector" not in scope:
        raise ValueError("scope.tsv omits required complete/selector fields")
    if scope.get("default_graph", "").lower() != "true" and not graphs:
        raise ValueError("scope.tsv identifies neither the default graph nor a named graph read")
    return scope, graphs, excluded

def run(command, *, stdin=None):
    return subprocess.run(command, input=stdin, text=True, capture_output=True,
                          check=False, timeout=600)

def evaluate(source: Path, *, engine: str, checker: str, profile: str = "owl-rl",
             expected_version: str = ENGINE_VERSION,
             expected_engine_sha256: str = ENGINE_SHA256,
             expected_checker_sha256: str = CHECKER_SHA256) -> dict:
    source = source.resolve()
    report = {
        "schema": "https://govcheck.dev/schemas/open-ontologies-evaluation-v1",
        "engine": {"id": "https://github.com/fabio-rovai/open-ontologies",
                   "expected_version": expected_version, "expected_binary_sha256": expected_engine_sha256, "binary": engine,
                   "binary_sha256": binary_digest(engine)},
        "checker": {"id": "open-ontologies/oo-cert", "expected_binary_sha256": expected_checker_sha256, "binary": checker,
                    "binary_sha256": binary_digest(checker)},
        "input": {"path": str(source), "sha256": sha256(source) if source.is_file() else None},
        "profile": profile, "method": "analysis", "result": "unknown",
        "certificate": {"status": "not_run"}, "scope": {"status": "unknown"},
        "assumptions": [
            "The supplied RDF document is the complete and intended input.",
            "The ontology axioms and mappings have been independently justified.",
            "The engine and checker binaries are the intended reviewed executables."
        ],
        "limitations": [
            "A certificate establishes derivability under the encoded rule semantics, not truth of asserted triples.",
            "It does not establish that the ontology or its mappings are normatively authorized.",
            "It does not establish completeness for OWL constructs outside the selected profile.",
            "No GovCheck lifecycle, authority, exception, risk-acceptance or publication decision is made."
        ]
    }
    if profile not in PROFILES:
        report["error"] = "unsupported reasoning profile"; return report
    if not source.is_file():
        report["error"] = "input file does not exist"; return report
    if not shutil.which(engine):
        report["error"] = f"reasoning engine not found: {engine}"; return report
    if not shutil.which(checker):
        report["error"] = f"independent certificate checker not found: {checker}"; return report
    with tempfile.TemporaryDirectory(prefix="govcheck-oo-") as tmp:
        work = Path(tmp)
        local_source = work / ("ontology" + (source.suffix or ".ttl"))
        shutil.copyfile(source, local_source)
        cert_dir, data_dir = work / "certificate", work / "store"
        batch = f'load "{local_source}"\nreason --profile {profile} --certificate "{cert_dir}"\n'
        try:
            # The upstream 2.1.0 CLI does not implement --version. Pin the
            # exact release executable instead of guessing its version output.
            engine_digest = report["engine"]["binary_sha256"]
            checker_digest = report["checker"]["binary_sha256"]
            report["engine"]["version_output"] = "version identity established by the pinned release binary SHA-256"
            if engine_digest != expected_engine_sha256:
                report["error"] = "engine binary digest is unavailable or mismatched"; return report
            if checker_digest != expected_checker_sha256:
                report["error"] = "checker binary digest is unavailable or mismatched"; return report
            reasoning = run([engine, "--no-connect", "--data-dir", str(data_dir), "batch", "-"], stdin=batch)
            report["engine"].update({"exit_code": reasoning.returncode,
                                     "stdout": reasoning.stdout[-12000:],
                                     "stderr": reasoning.stderr[-12000:]})
            if reasoning.returncode:
                report["error"] = "reasoning engine failed"; return report
            scope_file = cert_dir / "scope.tsv"
            try:
                scope, graphs, excluded = parse_scope(scope_file)
            except (OSError, ValueError) as exc:
                report["scope"] = {"status": "incomplete_or_unstated"}
                report["error"] = f"malformed or incomplete certificate scope: {exc}"
                return report
            report["scope"] = {
                "status": "complete" if scope.get("complete", "").lower() == "true" else "incomplete_or_unstated",
                "selector": scope.get("selector"),
                "graphs": graphs,
                "excluded": [{"graph": graph, "reason": reason} for graph, reason in excluded]
            }
            asserted, derivations = cert_dir / "asserted.tsv", cert_dir / "derivations.tsv"
            if not asserted.is_file() or not derivations.is_file():
                report["error"] = "engine did not produce expected certificate files"; return report
            report["certificate"].update({
                "status": "produced", "asserted_sha256": sha256(asserted),
                "derivations_sha256": sha256(derivations),
                "asserted_count": sum(1 for _ in asserted.open(encoding="utf-8")),
                "derivation_count": sum(1 for _ in derivations.open(encoding="utf-8"))
            })
            if report["scope"]["status"] != "complete":
                report["certificate"]["status"] = "not_accepted_scope_incomplete"
                report["error"] = "certificate scope is not explicitly complete"; return report
            checked = run([checker, str(asserted), str(derivations)])
            report["checker"].update({"exit_code": checked.returncode,
                                      "stdout": checked.stdout[-12000:],
                                      "stderr": checked.stderr[-12000:]})
            try:
                checker_result = json.loads(checked.stdout)
            except ValueError:
                try:
                    checker_result = json.loads(checked.stdout.strip().splitlines()[-1])
                except (ValueError, IndexError):
                    checker_result = None
            report["checker"]["result"] = checker_result
            if checked.returncode == 0 and isinstance(checker_result, dict) and checker_result.get("ok") is True:
                report["certificate"]["status"], report["result"] = "certificate_accepted", "pass"
            elif checked.returncode == 1:
                report["certificate"]["status"], report["result"] = "certificate_refused", "fail"
            else:
                report["certificate"]["status"] = "certificate_unreadable_or_checker_error"
        except (OSError, subprocess.TimeoutExpired) as exc:
            report["error"] = f"execution unavailable: {exc}"
    return report

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ontology", type=Path)
    p.add_argument("--engine", default=os.environ.get("OPEN_ONTOLOGIES", "open-ontologies"))
    p.add_argument("--checker", default=os.environ.get("OO_CERT", "oo-cert"))
    p.add_argument("--profile", choices=PROFILES, default="owl-rl")
    p.add_argument("--expected-version", default=ENGINE_VERSION)
    p.add_argument("--expected-engine-sha256", default=ENGINE_SHA256)
    p.add_argument("--expected-checker-sha256", default=CHECKER_SHA256)
    p.add_argument("--out", type=Path)
    a = p.parse_args(argv)
    result = evaluate(a.ontology, engine=a.engine, checker=a.checker,
                      profile=a.profile, expected_version=a.expected_version,
                      expected_engine_sha256=a.expected_engine_sha256,
                      expected_checker_sha256=a.expected_checker_sha256)
    rendered = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if result["result"] == "pass" else 1 if result["result"] == "fail" else 2

if __name__ == "__main__":
    raise SystemExit(main())
