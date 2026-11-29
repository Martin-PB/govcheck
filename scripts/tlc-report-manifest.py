#!/usr/bin/env python3
"""Create and validate an unsigned, source-bound manifest for a TLC run.

The manifest detects accidental/stale report reuse against the current Git tree
and report bytes. It is not a signature and does not authenticate GitHub Actions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

REUSABLE_WORKFLOW = ".github/workflows/tla-model-reusable.yml"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def blob_id(repo: Path, path: str) -> str:
    return git(repo, "rev-parse", f"HEAD:{path}")


def workflow_path(workflow_ref: str) -> str:
    # GitHub format: owner/repository/.github/workflows/file.yml@ref
    match = re.fullmatch(r"[^/]+/[^/]+/(.+)@.+", workflow_ref)
    if not match:
        raise ValueError(f"Unrecognized GITHUB_WORKFLOW_REF: {workflow_ref!r}")
    path = match.group(1)
    if not path.startswith(".github/workflows/"):
        raise ValueError(f"Workflow ref does not identify a workflow file: {path}")
    return path


def create_manifest(
    repo: Path,
    report_dir: Path,
    model: str,
    config: str,
    workflow_ref: str,
    workflow_sha: str,
    run_id: str,
    run_attempt: str,
    event_name: str,
    checkout_sha: str,
    head_sha: str = "",
    base_sha: str = "",
) -> dict[str, Any]:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", model):
        raise ValueError("Model name must be a simple TLA+ module name")
    config_path = f"formal/tla/{config or model + '.cfg'}"
    model_path = f"formal/tla/{model}.tla"
    caller_path = workflow_path(workflow_ref)
    tracked_paths = [model_path, config_path, caller_path, REUSABLE_WORKFLOW]
    for path in tracked_paths:
        if not (repo / path).is_file():
            raise ValueError(f"Required source file is missing: {path}")

    reports = sorted(
        p for p in report_dir.iterdir()
        if p.is_file() and (
            p.name == "tla2tools.sha256"
            or p.name == f"sany-{model}.txt"
            or p.name.startswith(f"tlc-{model}-") and p.suffix == ".txt"
        )
    )
    if not reports:
        raise ValueError("No SANY/TLC/tool checksum report files found")
    report_records = [
        {"path": p.name, "sha256": sha256_file(p)}
        for p in reports
    ]
    commit = git(repo, "rev-parse", "HEAD")
    if checkout_sha and checkout_sha != commit:
        raise ValueError(f"Checkout SHA mismatch: expected {checkout_sha}, got {commit}")

    return {
        "manifestVersion": 1,
        "evidenceStatus": "unsigned-source-and-byte-binding",
        "trustLimit": "This manifest is not signed and does not authenticate the workflow run or forge metadata.",
        "run": {
            "id": str(run_id),
            "attempt": str(run_attempt),
            "event": event_name,
            "workflowRef": workflow_ref,
            "workflowSha": workflow_sha,
            "prHeadSha": head_sha or None,
            "prBaseSha": base_sha or None,
            "checkoutSha": commit,
        },
        "model": {
            "module": model,
            "sourcePath": model_path,
            "sourceBlob": blob_id(repo, model_path),
            "configurationPath": config_path,
            "configurationBlob": blob_id(repo, config_path),
        },
        "workflow": {
            "callerPath": caller_path,
            "callerBlob": blob_id(repo, caller_path),
            "reusablePath": REUSABLE_WORKFLOW,
            "reusableBlob": blob_id(repo, REUSABLE_WORKFLOW),
        },
        "reports": report_records,
    }


def validate_manifest(repo: Path, manifest_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Cannot read manifest: {exc}"]
    if manifest.get("manifestVersion") != 1:
        errors.append("Unsupported manifestVersion")
        return errors
    run = manifest.get("run", {})
    try:
        current_commit = git(repo, "rev-parse", "HEAD")
    except subprocess.CalledProcessError as exc:
        return [f"Cannot read Git HEAD: {exc}"]
    if run.get("checkoutSha") != current_commit:
        errors.append("Manifest checkout SHA does not match current HEAD")

    source_paths = [
        manifest.get("model", {}).get("sourcePath"),
        manifest.get("model", {}).get("configurationPath"),
        manifest.get("workflow", {}).get("callerPath"),
        manifest.get("workflow", {}).get("reusablePath"),
    ]
    # A report generated from a dirty checkout must not be presented as bound
    # to the committed tree. Include staged and unstaged changes.
    try:
        dirty = subprocess.run(
            ["git", "diff", "--quiet", "HEAD", "--", *source_paths],
            cwd=repo, check=False,
        ).returncode
    except OSError as exc:
        errors.append(f"Cannot inspect source working tree: {exc}")
        dirty = 0
    if dirty != 0:
        errors.append("Source working tree is not clean relative to HEAD")
    expected_blobs = [
        manifest.get("model", {}).get("sourceBlob"),
        manifest.get("model", {}).get("configurationBlob"),
        manifest.get("workflow", {}).get("callerBlob"),
        manifest.get("workflow", {}).get("reusableBlob"),
    ]
    for path, expected in zip(source_paths, expected_blobs):
        if not isinstance(path, str) or not isinstance(expected, str):
            errors.append("Manifest is missing a source path or blob identity")
            continue
        try:
            actual = blob_id(repo, path)
        except subprocess.CalledProcessError:
            errors.append(f"Source file missing from current Git tree: {path}")
            continue
        if actual != expected:
            errors.append(f"Source blob changed since report generation: {path}")

    report_dir = manifest_path.parent
    records = manifest.get("reports")
    if not isinstance(records, list) or not records:
        errors.append("Manifest has no report digest records")
    else:
        for record in records:
            name, expected = record.get("path"), record.get("sha256")
            if not isinstance(name, str) or Path(name).name != name or not isinstance(expected, str):
                errors.append("Malformed report digest record")
                continue
            path = report_dir / name
            if not path.is_file():
                errors.append(f"Report file missing: {name}")
            elif sha256_file(path) != expected:
                errors.append(f"Report bytes changed since manifest creation: {name}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("--repo", type=Path, default=Path("."))
    create.add_argument("--report-dir", type=Path, default=Path("."))
    create.add_argument("--model", required=True)
    create.add_argument("--config", default="")
    create.add_argument("--workflow-ref", required=True)
    create.add_argument("--workflow-sha", required=True)
    create.add_argument("--run-id", required=True)
    create.add_argument("--run-attempt", required=True)
    create.add_argument("--event-name", required=True)
    create.add_argument("--checkout-sha", required=True)
    create.add_argument("--head-sha", default="")
    create.add_argument("--base-sha", default="")
    create.add_argument("--output", type=Path, default=Path("tlc-report-manifest.json"))
    validate = sub.add_parser("validate")
    validate.add_argument("--repo", type=Path, default=Path("."))
    validate.add_argument("--manifest", type=Path, default=Path("tlc-report-manifest.json"))
    args = parser.parse_args()
    if args.command == "create":
        manifest = create_manifest(
            args.repo.resolve(), args.report_dir.resolve(), args.model, args.config,
            args.workflow_ref, args.workflow_sha, args.run_id, args.run_attempt,
            args.event_name, args.checkout_sha, args.head_sha, args.base_sha,
        )
        args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
        return 0
    errors = validate_manifest(args.repo.resolve(), args.manifest.resolve())
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        return 1
    print("TLC report manifest is source- and byte-consistent (unsigned).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
