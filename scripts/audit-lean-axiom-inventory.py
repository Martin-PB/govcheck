#!/usr/bin/env python3
"""Check that every '#print axioms' directive has exactly one report entry."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

PARSER_PATH = Path(__file__).with_name("audit-lean-axiom-report.py")
SPEC = importlib.util.spec_from_file_location("lean_axiom_report_parser", PARSER_PATH)
PARSER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(PARSER)


def expected_declarations(source: str) -> list[str]:
    expected = []
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped.startswith("#print axioms "):
            continue
        declaration = stripped[len("#print axioms "):].strip()
        if declaration:
            expected.append(declaration)
    return expected


def matches(actual: str, expected: str) -> bool:
    return actual == expected or actual.endswith("." + expected) or expected.endswith("." + actual)


def audit(source: str, report: str) -> dict[str, Any]:
    expected = expected_declarations(source)
    parsed = PARSER.parse_axiom_report(report)
    actual = [item.get("declaration", "") for item in parsed if not item.get("parseError")]
    parse_errors = [item for item in parsed if item.get("parseError")]
    missing = []
    for declaration in expected:
        candidates = [name for name in actual if matches(name, declaration)]
        if len(candidates) != 1:
            missing.append({"declaration": declaration, "reportMatches": candidates})
    duplicates = sorted({name for name in actual if actual.count(name) > 1})
    unexpected = [name for name in actual if not any(matches(name, target) for target in expected)]
    findings = []
    if not expected:
        findings.append("source contains no '#print axioms' directives")
    if not parsed:
        findings.append("report contains no parsed axiom declaration output")
    if parse_errors:
        findings.append("report contains malformed axiom output")
    if missing:
        findings.append("one or more source declarations are absent or ambiguous in the report")
    if duplicates:
        findings.append("report contains duplicate declaration entries")
    if unexpected:
        findings.append("report contains declarations not requested by the source")
    return {
        "format": "govcheck.lean-axiom-inventory/v1",
        "status": "rejected" if findings else "accepted",
        "expectedCount": len(expected),
        "reportedCount": len(actual),
        "expectedDeclarations": expected,
        "reportedDeclarations": actual,
        "missingOrAmbiguous": missing,
        "duplicates": duplicates,
        "unexpected": unexpected,
        "parseErrors": parse_errors,
        "findings": findings,
        "limits": [
            "This checks report completeness against explicit source directives only.",
            "It does not discover all declarations in imported Lean modules or authenticate the source/workflow.",
            "The separate axiom auditor must still reject unapproved axiom dependencies."
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Lean file containing '#print axioms' directives")
    parser.add_argument("--input", type=Path, required=True, help="captured Lean output")
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args(argv)
    try:
        source = args.source.read_text(encoding="utf-8")
        report = args.input.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(json.dumps({"status": "setup-error", "message": str(exc)}), file=sys.stderr)
        return 2
    result = audit(source, report)
    print(json.dumps(result, indent=2 if args.pretty else None, sort_keys=True))
    return 0 if result["status"] == "accepted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
