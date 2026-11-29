#!/usr/bin/env python3
"""Validate a candidate reference-status registry without changing the catalogue."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from typing import Any

import jsonschema

ANCHOR_RE = re.compile(r'<a id="r-([0-9]{2,3})"></a>')


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def catalogue_ids(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return {
        f"R-{int(number):02d}" if int(number) < 100 else f"R-{int(number)}"
        for number in ANCHOR_RE.findall(text)
    }


def audit_registry(
    root: Path,
    registry_path: Path,
    schema_path: Path,
    require_complete: bool = False,
) -> list[str]:
    errors: list[str] = []
    try:
        registry = read_json(registry_path)
        schema = read_json(schema_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read registry/schema: {exc}"]

    if not isinstance(registry, dict):
        return ["registry must be a JSON object"]
    if not isinstance(schema, dict):
        return ["schema must be a JSON object"]
    if registry.get("registryStatus") not in {"research-only; not adopted", "adopted"}:
        errors.append("registryStatus must explicitly state candidate/non-adopted or adopted")
    snapshot = registry.get("catalogueSnapshot")
    if not isinstance(snapshot, str) or not re.fullmatch(r"[0-9a-f]{40}", snapshot):
        errors.append("catalogueSnapshot must be a full Git commit SHA")

    en_path = root / "docs/references.md"
    fr_path = root / "docs/references.fr.md"
    try:
        en_ids, fr_ids = catalogue_ids(en_path), catalogue_ids(fr_path)
    except OSError as exc:
        return errors + [f"cannot read bilingual catalogue: {exc}"]
    if en_ids != fr_ids:
        errors.append("EN/FR catalogue IDs differ")

    records = registry.get("records")
    if not isinstance(records, list):
        return errors + ["records must be an array"]
    validator = jsonschema.Draft202012Validator(
        schema, format_checker=jsonschema.FormatChecker()
    )
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        reference_id = record.get("referenceId")
        if not isinstance(reference_id, str):
            errors.append(f"record[{index}] has no referenceId")
            continue
        if reference_id in seen:
            errors.append(f"duplicate status record: {reference_id}")
        seen.add(reference_id)
        for error in validator.iter_errors(record):
            location = ".".join(str(part) for part in error.absolute_path)
            errors.append(f"{reference_id} {location}: {error.message}")
        if reference_id not in en_ids or reference_id not in fr_ids:
            errors.append(f"status record references unknown catalogue ID: {reference_id}")
        provenance = record.get("provenance")
        if not isinstance(provenance, dict):
            provenance = {}
        if provenance.get("catalogueRevision") != snapshot:
            errors.append(f"{reference_id} catalogue revision differs from registry snapshot")
        expected_anchor = reference_id.lower()
        if provenance.get("entryAnchor") != expected_anchor:
            errors.append(f"{reference_id} entryAnchor does not match referenceId")
        history = record.get("history")
        status = record.get("status")
        if isinstance(history, list) and history:
            latest = history[-1]
            if not isinstance(latest, dict) or latest.get("status") != status:
                errors.append(f"{reference_id} current status differs from latest history item")
        if (
            registry.get("registryStatus") != "adopted"
            and status == "normative-for-commitment"
            and not record.get("exampleOnly", False)
        ):
            errors.append(f"{reference_id} cannot be normative in a non-adopted registry")

    if require_complete:
        missing = sorted(en_ids - seen)
        unknown = sorted(seen - en_ids)
        if missing or unknown:
            errors.append(f"registry coverage mismatch; missing={missing}, unknown={unknown}")
        if any((record or {}).get("exampleOnly", False) for record in records if isinstance(record, dict)):
            errors.append("complete registry cannot contain exampleOnly records")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--schema", type=Path, default=Path("docs/schemas/reference-status-record-v1.schema.json"))
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    registry = args.registry if args.registry.is_absolute() else root / args.registry
    schema = args.schema if args.schema.is_absolute() else root / args.schema
    errors = audit_registry(root, registry, schema, args.require_complete)
    print(json.dumps({"status": "invalid" if errors else "valid", "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
