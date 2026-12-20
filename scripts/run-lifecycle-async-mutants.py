#!/usr/bin/env python3
"""Run targeted TLC mutation checks for the asynchronous lifecycle model.

Each mutant removes one historical guard. Success requires TLC to report the
specifically intended invariant violation, not merely any failure.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "formal/tla/GovCheckLifecycleAsync.tla"
CONFIG = ROOT / "formal/tla/GovCheckLifecycleAsync.cfg"

MUTANTS = {
    "L1": ("Accept ==", "Apply ==", "  /\\ outcomes = [o \\in Obligations |-> Pass]\n", "AcceptanceSoundness", 0),
    "L2": ("Accept ==", "Apply ==", "  /\\ EvaluationSnapshotMatches\n", "AcceptanceSoundness", 0),
    "L3": ("Approve(actor) ==", "Accept ==", "  /\\ actor \\in AuthorizedReviewers\n", "ApprovalAuthorization", 1),
    "L5": ("Apply ==", "Next ==", "  /\\ acceptedTuple = CurrentTuple\n", "ApplicationSoundness", 1),
}


def replace_in_action(source: str, start: str, end: str, target: str) -> str:
    start_at = source.index(start)
    end_at = source.index(end, start_at)
    action = source[start_at:end_at]
    if target not in action:
        raise ValueError(f"mutation target not found in {start}: {target!r}")
    return source[:start_at] + action.replace(target, "", 1) + source[end_at:]


def mutant_config(source: str, name: str, required_approvals: int) -> str:
    result = source.replace("HistoryLimit = 6", "HistoryLimit = 10")
    result = result.replace(
        "RequiredApprovals = 1",
        f"RequiredApprovals = {required_approvals}",
    )
    if name == "L3":
        result = result.replace("Actors = {alice, bob}", "Actors = {alice, bob, charlie}")
        result = result.replace("AuthorizedReviewers = {alice, bob}", "AuthorizedReviewers = {bob}")
    if result == source:
        raise ValueError("configuration mutation made no change")
    start = result.index("INVARIANTS\n")
    end = result.index("\n\nPROPERTIES", start)
    invariant = MUTANTS[name][3]
    result = result[:start] + f"INVARIANTS\n  TypeOK\n  {invariant}" + result[end:]
    return result


def run_mutant(name: str, java_jar: Path, model_text: str, config_text: str) -> None:
    start, end, target, expected_invariant, approvals = MUTANTS[name]
    mutated = replace_in_action(model_text, start, end, target)
    if mutated == model_text:
        raise RuntimeError(f"{name}: source did not change")
    with tempfile.TemporaryDirectory(prefix=f"govcheck-{name.lower()}-") as directory:
        work = Path(directory)
        (work / "GovCheckLifecycleAsync.tla").write_text(mutated, encoding="utf-8")
        (work / "mutant.cfg").write_text(
            mutant_config(config_text, name, approvals), encoding="utf-8"
        )
        completed = subprocess.run(
            [
                "java", "-XX:+UseParallelGC", "-cp", str(java_jar.resolve()),
                "tlc2.TLC", "-workers", "1", "-config", "mutant.cfg",
                "GovCheckLifecycleAsync.tla",
            ],
            cwd=work, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, check=False, timeout=120,
        )
        expected = re.search(
            rf"Invariant\s+{re.escape(expected_invariant)}\s+is violated",
            completed.stdout,
        )
        if completed.returncode == 0 or expected is None:
            print(completed.stdout)
            raise RuntimeError(
                f"{name}: expected TLC to violate {expected_invariant}; "
                f"exit={completed.returncode}"
            )
        print(f"PASS {name}: TLC killed mutant via {expected_invariant}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tlc-jar", type=Path, required=True)
    args = parser.parse_args()
    if not args.tlc_jar.is_file():
        parser.error(f"TLC jar does not exist: {args.tlc_jar}")
    model_text = MODEL.read_text(encoding="utf-8")
    config_text = CONFIG.read_text(encoding="utf-8")
    for name in MUTANTS:
        run_mutant(name, args.tlc_jar, model_text, config_text)
    print("All four targeted asynchronous lifecycle mutants were killed by their intended invariants.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
