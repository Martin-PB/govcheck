#!/usr/bin/env python3
"""Create and verify source-bound, machine-readable TLA+/TLC run reports.

The manifest is an unsigned integrity record, not an authenticated attestation.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from typing import Any

class ManifestError(ValueError): pass
TOOL_SHA256 = "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"
TOOL_VERSION, SANY_VERSION, TLC_VERSION, WORKERS = "1.7.4", "2.1", "2.19", 4


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()


def safe_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ManifestError(f"path escapes repository: {relative}")
    return candidate


def blob_id(root: Path, relative: str) -> str:
    safe_path(root, relative)
    try: return git(root, "rev-parse", f"HEAD:{relative}")
    except subprocess.CalledProcessError as exc:
        raise ManifestError(f"tracked source is absent at HEAD: {relative}") from exc


def report_record(root: Path, relative: str) -> dict[str, Any]:
    path = safe_path(root, relative)
    if not path.is_file(): return {"path": relative, "present": False, "sha256": None, "bytes": None}
    data = path.read_bytes()
    return {"path": relative, "present": True, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def read_text(root: Path, relative: str) -> str:
    try: return safe_path(root, relative).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError): return ""


def caller_workflow_path(workflow_ref: str) -> str | None:
    match = re.search(r"(\.github/workflows/[^@]+)@", workflow_ref)
    return match.group(1) if match else None


def configured_checks(config_text: str) -> dict[str, list[str]]:
    sections = {"INVARIANT": [], "INVARIANTS": [], "PROPERTY": [], "PROPERTIES": []}
    current = None
    for raw in config_text.splitlines():
        line = raw.split("\\*", 1)[0].strip()
        if not line: continue
        match = re.fullmatch(r"(INVARIANTS|INVARIANT|PROPERTIES|PROPERTY)\s*(.*)", line)
        if match:
            current = match.group(1)
            if match.group(2).strip(): sections[current].append(match.group(2).strip())
            continue
        if re.fullmatch(r"[A-Z][A-Z0-9_]*", line):
            current = None
            continue
        if current and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", line):
            sections[current].append(line)
    return {
        "invariants": sorted(set(sections["INVARIANT"] + sections["INVARIANTS"])),
        "temporalProperties": sorted(set(sections["PROPERTY"] + sections["PROPERTIES"])),
    }


def parse_tlc_output(text: str, configured: dict[str, list[str]], tlc_outcome: str) -> dict[str, Any]:
    states = re.search(r"([0-9,]+) states generated,\s*([0-9,]+) distinct states found,\s*([0-9,]+) states left on queue", text)
    depth = re.search(r"depth of the complete state graph search is\s+([0-9,]+)", text, re.I)
    num = lambda value: int(value.replace(",", "")) if value is not None else None
    violations = sorted(set(re.findall(r"(?:Invariant|Temporal property)\s+([A-Za-z_][A-Za-z0-9_]*)\s+is violated", text, re.I)))
    no_error = "Model checking completed. No error has been found." in text
    generated = num(states.group(1)) if states else None
    remaining = num(states.group(3)) if states else None
    if violations: conclusion = "counterexample"
    elif tlc_outcome != "success": conclusion = "failed-or-cancelled"
    elif no_error and remaining == 0 and generated is not None and depth: conclusion = "no-counterexample"
    else: conclusion = "incomplete-or-unparsed"
    return {
        "conclusion": conclusion, "statesGenerated": generated,
        "distinctStates": num(states.group(2)) if states else None,
        "statesRemaining": remaining, "graphDepth": num(depth.group(1)) if depth else None,
        "configuredInvariants": configured["invariants"],
        "configuredTemporalProperties": configured["temporalProperties"],
        "reportedViolations": violations, "metricsParsed": states is not None and depth is not None,
        "noErrorMessageObserved": no_error,
    }


def detect_java_version() -> str | None:
    try: result = subprocess.run(["java", "-version"], check=False, capture_output=True, text=True)
    except OSError: return None
    match = re.search(r'version "([^"]+)"', result.stderr or result.stdout)
    return match.group(1) if match else None


def build_manifest(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    model_path, config_path = f"formal/tla/{args.model}.tla", f"formal/tla/{args.config}"
    reusable_path, workflow_ref = ".github/workflows/tla-model-reusable.yml", args.workflow_ref or ""
    sources = {
        "model": {"path": model_path, "gitBlob": blob_id(root, model_path)},
        "configuration": {"path": config_path, "gitBlob": blob_id(root, config_path)},
        "reusableWorkflow": {"path": reusable_path, "gitBlob": blob_id(root, reusable_path)},
        "formalTlaTree": {"path": "formal/tla", "gitBlob": blob_id(root, "formal/tla")},
    }
    caller = caller_workflow_path(workflow_ref)
    if caller and safe_path(root, caller).is_file():
        sources["callerWorkflow"] = {"path": caller, "gitBlob": blob_id(root, caller)}
    event = {}
    if args.event_path and Path(args.event_path).is_file():
        try: payload = json.loads(Path(args.event_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc: raise ManifestError(f"cannot parse GitHub event payload: {exc}") from exc
        pr = payload.get("pull_request") or {}
        event = {"pullRequestHeadSha": (pr.get("head") or {}).get("sha"), "pullRequestBaseSha": (pr.get("base") or {}).get("sha")}
    sany_path, tlc_path = f"sany-{args.model}.txt", f"tlc-{args.model}-{Path(args.config).stem}.txt"
    config_checks = configured_checks(read_text(root, config_path))
    sany_text, tlc_text = read_text(root, sany_path), read_text(root, tlc_path)
    semantic_error = bool(re.search(r"Semantic errors:|\*{3} Errors:", sany_text))
    sany_conclusion = "parsed" if args.sany_outcome == "success" and sany_text and not semantic_error else ("failed-or-unavailable" if args.sany_outcome != "success" or semantic_error else "unverified-output")
    return {
        "format": "govcheck.tlc-run-manifest/v2",
        "trust": "unsigned-integrity-record-not-an-authenticated-attestation",
        "run": {
            "id": args.run_id or None, "attempt": args.run_attempt or None,
            "eventName": args.event_name or None, "workflowRef": workflow_ref or None,
            "workflowSha": args.workflow_sha or None, "checkoutCommit": git(root, "rev-parse", "HEAD"), **event,
        },
        "invocation": {
            "model": args.model, "configuration": args.config, "workers": WORKERS,
            "javaVersion": args.java_version or detect_java_version(),
            "sanyVersion": SANY_VERSION, "tlcVersion": TLC_VERSION,
            "tla2toolsVersion": TOOL_VERSION, "tlcToolSha256": TOOL_SHA256,
            "sanyOutcome": args.sany_outcome, "sanyConclusion": sany_conclusion,
            "tlcOutcome": args.tlc_outcome,
        },
        "modelChecking": parse_tlc_output(tlc_text, config_checks, args.tlc_outcome),
        "sources": sources,
        "reports": [
            report_record(root, sany_path), report_record(root, tlc_path),
            report_record(root, "tla2tools.sha256"),
        ],
    }


def verify_manifest(root: Path, manifest: dict[str, Any]) -> list[str]:
    errors = []
    if manifest.get("format") != "govcheck.tlc-run-manifest/v2": return ["unsupported manifest format"]
    try: actual_commit = git(root, "rev-parse", "HEAD")
    except (OSError, subprocess.CalledProcessError) as exc: return [f"cannot resolve checkout commit: {exc}"]
    if (manifest.get("run") or {}).get("checkoutCommit") != actual_commit: errors.append("checkout commit differs from manifest")
    sources = manifest.get("sources") or {}
    source_paths = ["formal/tla", ".github/workflows/tla-model-reusable.yml"]
    caller = sources.get("callerWorkflow")
    if caller and caller.get("path"): source_paths.append(caller["path"])
    diff = subprocess.run(["git", "-C", str(root), "diff", "--quiet", "HEAD", "--", *source_paths], check=False)
    if diff.returncode == 1: errors.append("source working tree is not clean relative to HEAD")
    elif diff.returncode != 0: errors.append("cannot inspect source working tree")
    try: untracked = git(root, "ls-files", "--others", "--exclude-standard", "--", "formal/tla")
    except subprocess.CalledProcessError: untracked = "inspection-error"
    if untracked: errors.append("untracked TLA source exists outside the committed formal/tla tree")
    invocation = manifest.get("invocation") or {}
    model_name, config_name = invocation.get("model"), invocation.get("configuration")
    expected = {
        "model": f"formal/tla/{model_name}.tla" if isinstance(model_name, str) else None,
        "configuration": f"formal/tla/{config_name}" if isinstance(config_name, str) else None,
        "reusableWorkflow": ".github/workflows/tla-model-reusable.yml", "formalTlaTree": "formal/tla",
    }
    for key in ("model", "configuration", "reusableWorkflow", "formalTlaTree", "callerWorkflow"):
        record = sources.get(key)
        if key == "callerWorkflow" and record is None: continue
        if not isinstance(record, dict) or not record.get("path"):
            errors.append(f"missing source path: {key}")
            continue
        if expected.get(key, record.get("path")) != record.get("path"):
            errors.append(f"source path does not match manifest invocation: {key}")
        try: actual_blob = blob_id(root, record["path"])
        except (ManifestError, OSError): errors.append(f"source is missing or untracked: {key}"); continue
        if record.get("gitBlob") != actual_blob: errors.append(f"source blob differs from manifest: {key}")
    expected_reports = {
        f"sany-{model_name}.txt" if isinstance(model_name, str) else None,
        f"tlc-{model_name}-{Path(config_name).stem}.txt" if isinstance(model_name, str) and isinstance(config_name, str) else None,
        "tla2tools.sha256",
    }
    records = manifest.get("reports")
    paths = [r.get("path") for r in records if isinstance(r, dict)] if isinstance(records, list) else []
    if not isinstance(records, list) or set(paths) != expected_reports or len(paths) != len(expected_reports):
        errors.append("report records do not match the required SANY/TLC/tool-checksum set")
    for record in records if isinstance(records, list) else []:
        if not isinstance(record, dict) or not isinstance(record.get("path"), str): continue
        try: path = safe_path(root, record["path"])
        except ManifestError: errors.append(f"report path escapes repository: {record['path']}"); continue
        present = path.is_file()
        if record.get("present") is not present: errors.append(f"report presence differs from manifest: {record['path']}")
        elif present:
            data = path.read_bytes()
            if record.get("sha256") != hashlib.sha256(data).hexdigest() or record.get("bytes") != len(data):
                errors.append(f"report digest or size differs from manifest: {record['path']}")
    # Recompute the claimed result from the source configuration and raw report.
    model_checking = manifest.get("modelChecking")
    if not isinstance(model_checking, dict): errors.append("missing modelChecking summary")
    else:
        expected_checks = configured_checks(read_text(root, expected["configuration"] or ""))
        tlc_path = f"tlc-{model_name}-{Path(config_name).stem}.txt" if isinstance(model_name, str) and isinstance(config_name, str) else ""
        derived = parse_tlc_output(read_text(root, tlc_path), expected_checks, str(invocation.get("tlcOutcome", "unknown")))
        if model_checking != derived: errors.append("modelChecking summary differs from the configuration and raw TLC output")
    return errors


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd()); p.add_argument("--output", type=Path); p.add_argument("--verify", type=Path)
    p.add_argument("--model"); p.add_argument("--config")
    p.add_argument("--run-id", default=os.getenv("GITHUB_RUN_ID")); p.add_argument("--run-attempt", default=os.getenv("GITHUB_RUN_ATTEMPT"))
    p.add_argument("--event-name", default=os.getenv("GITHUB_EVENT_NAME")); p.add_argument("--workflow-ref", default=os.getenv("GITHUB_WORKFLOW_REF"))
    p.add_argument("--workflow-sha", default=os.getenv("GITHUB_WORKFLOW_SHA")); p.add_argument("--event-path", default=os.getenv("GITHUB_EVENT_PATH"))
    p.add_argument("--java-version", default=os.getenv("JAVA_VERSION")); p.add_argument("--sany-outcome", default=os.getenv("SANY_OUTCOME", "unknown"))
    p.add_argument("--tlc-outcome", default=os.getenv("TLC_OUTCOME", "unknown"))
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv); root = args.root.resolve()
    try:
        if args.verify:
            manifest = json.loads(args.verify.read_text(encoding="utf-8")); errors = verify_manifest(root, manifest)
            print(json.dumps({"status": "invalid" if errors else "valid", "errors": errors}, indent=2))
            return 1 if errors else 0
        if not args.model or not args.config: raise ManifestError("--model and --config are required when creating a manifest")
        rendered = json.dumps(build_manifest(root, args), ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        if args.output: args.output.write_text(rendered, encoding="utf-8")
        print(rendered, end=""); return 0
    except (ManifestError, OSError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"TLC manifest error: {exc}", file=sys.stderr); return 2

if __name__ == "__main__": raise SystemExit(main())
