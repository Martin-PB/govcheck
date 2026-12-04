#!/usr/bin/env python3
"""Bootstrap the GovCheck governance package into a repository.

Legacy mode (new, empty repository):
  python3 bootstrap.py TARGET_DIR
    copy the whole package into an empty target; refuses non-empty targets.

Existing-repository contract (inspect -> plan -> apply -> rollback):
  python3 bootstrap.py inspect TARGET [--out report.json]
  python3 bootstrap.py plan TARGET [--mode install|upgrade] [--capabilities a,b] [--out plan.json]
  python3 bootstrap.py apply TARGET [--mode install|upgrade] [--capabilities a,b] [--plan plan.json] [--out result.json]
  python3 bootstrap.py rollback TARGET [--out result.json]

inspect and plan never mutate the target. The default install apply writes only
missing files. Explicit upgrade mode replaces only files previously installed
by GovCheck whose current digest still matches the ownership marker. Both modes
preserve user content, reject symlink redirection and unsafe rollback paths, and
maintain a package-owned marker (.govcheck-bootstrap.json). Rollback removes
only files actually created by GovCheck whose content still matches the recorded
digest. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path, PurePosixPath

PACKAGE_ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {"__pycache__", ".git"}
MARKER_NAME = ".govcheck-bootstrap.json"
TOOL = "govcheck-bootstrap"

# Installable capabilities: capability name -> top-level package entries.
CAPABILITIES = {
    "readme": ("README.md", "README.fr.md"),
    "check": ("check.py",),
    "attestation": ("attestation.py", "formal/schemas/assurance-evaluation-v1.schema.json"),
    "attestation-verify": ("attestation.py", "attestation_verify.py", "formal/schemas/assurance-evaluation-v1.schema.json", "formal/schemas/attestation-trust-policy-v1.schema.json"),
    "journal": ("journal.py", "formal/schemas/journal-event-v1.schema.json", "formal/schemas/journal-receipt-v1.schema.json"),
    "forge": ("forge.py",),
    "decisions": ("decisions",),
    "docs": ("docs",),
    "formal": ("formal",),
    "scripts": ("scripts",),
    "workflows": (".github",),
}
DEFAULT_CAPABILITIES = tuple(sorted(CAPABILITIES))
SUBCOMMANDS = ("inspect", "plan", "apply", "rollback")


def package_version() -> str:
    """Version label of the package, read from the sibling check.py."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("govcheck_check_version", PACKAGE_ROOT / "check.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return str(getattr(mod, "VERSION", "unknown"))
    except Exception:
        return "unknown"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def package_files() -> list:
    """Sorted relative posix paths of all installable package files."""
    entries = sorted({e for values in CAPABILITIES.values() for e in values})
    out = []
    for entry in entries:
        p = PACKAGE_ROOT / entry
        if p.is_file():
            out.append(entry)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if any(part in SKIP_DIRS for part in f.parts):
                    continue
                if f.is_file():
                    out.append(f.relative_to(PACKAGE_ROOT).as_posix())
    return sorted(set(out))


def package_digest() -> str:
    """SHA-256 over the sorted (path, content digest) pairs of the package."""
    h = hashlib.sha256()
    for rel in package_files():
        h.update(rel.encode("utf-8"))
        h.update(bytes([0]))
        h.update(sha256_bytes((PACKAGE_ROOT / rel).read_bytes()).encode("ascii"))
        h.update(bytes([10]))
    return h.hexdigest()


def parse_capabilities(text):
    if text is None or not text.strip():
        return list(DEFAULT_CAPABILITIES)
    caps = sorted({c.strip() for c in text.split(",") if c.strip()})
    unknown = [c for c in caps if c not in CAPABILITIES]
    if unknown:
        raise SystemExit("unknown capabilities: " + ", ".join(unknown) + "; available: " + ", ".join(DEFAULT_CAPABILITIES))
    return caps


def selected_files(capabilities) -> list:
    wanted = {e for c in capabilities for e in CAPABILITIES[c]}
    out = []
    for rel in package_files():
        if rel in wanted or rel.split("/", 1)[0] in wanted:
            out.append(rel)
    return out



def _safe_relative_parts(relative: str):
    """Return safe package-relative path parts, rejecting traversal and foreign separators."""
    if not isinstance(relative, str) or not relative or "\\" in relative:
        return None
    if relative.startswith("/") or (len(relative) >= 2 and relative[1] == ":"):
        return None
    parts = relative.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    if PurePosixPath(relative).is_absolute():
        return None
    return parts


def _unsafe_target_component(target: Path, relative: str | None = None):
    """Return a symlink/non-directory path component that would redirect a write."""
    if target.is_symlink():
        return "target root is a symlink"
    if target.exists() and not target.is_dir():
        return "target root is not a directory"
    if relative is None:
        return None
    parts = _safe_relative_parts(relative)
    if parts is None:
        return "package path is not a safe relative path"
    current = target
    for index, part in enumerate(parts):
        current = current / part
        if current.is_symlink():
            return "symlink path component: " + current.relative_to(target).as_posix()
        if index < len(parts) - 1 and current.exists() and not current.is_dir():
            return "non-directory parent component: " + current.relative_to(target).as_posix()
    return None


def compute_actions(target: Path, capabilities) -> list:
    actions = []
    for rel in selected_files(capabilities):
        src = PACKAGE_ROOT / rel
        dst = target / rel
        rec = {"path": rel, "source_sha256": sha256_file(src)}
        unsafe = _unsafe_target_component(target, rel)
        if unsafe:
            rec["action"] = "conflict"
            rec["reason"] = unsafe
        elif dst.exists() and not dst.is_file():
            rec["action"] = "conflict"
            rec["reason"] = "existing non-file path"
        elif not dst.exists():
            rec["action"] = "create"
        elif sha256_file(dst) == rec["source_sha256"]:
            rec["action"] = "identical"
        else:
            rec["action"] = "conflict"
            rec["existing_sha256"] = sha256_file(dst)
        actions.append(rec)
    return actions


def build_plan(target: Path, capabilities) -> dict:
    actions = compute_actions(target, capabilities)
    summary = {}
    for a in actions:
        summary[a["action"]] = summary.get(a["action"], 0) + 1
    return {
        "tool": TOOL,
        "package_version": package_version(),
        "package_digest": package_digest(),
        "target": str(target),
        "capabilities": list(capabilities),
        "actions": actions,
        "summary": summary,
    }


def read_marker(target: Path):
    mp = target / MARKER_NAME
    if mp.is_symlink():
        return {"unparsable": True, "reason": "bootstrap marker is a symlink"}
    if not mp.is_file():
        return None
    try:
        value = json.loads(mp.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return {"unparsable": True, "reason": "bootstrap marker is unreadable or invalid"}
    return value


def inspect_target(target: Path) -> dict:
    conflicts = [a["path"] for a in compute_actions(target, list(DEFAULT_CAPABILITIES)) if a["action"] == "conflict"]
    present = sorted({e for c in DEFAULT_CAPABILITIES for e in CAPABILITIES[c] if (target / e).exists()})
    return {
        "tool": TOOL,
        "package_version": package_version(),
        "package_digest": package_digest(),
        "package_file_count": len(package_files()),
        "target": str(target),
        "exists": target.exists() or target.is_symlink(),
        "target_is_symlink": target.is_symlink(),
        "empty": (not target.exists()) or (not target.is_symlink() and target.is_dir() and not any(target.iterdir())),
        "is_git_repo": not target.is_symlink() and (target / ".git").exists(),
        "present_top_level": present,
        "conflicts": conflicts,
        "marker": read_marker(target),
    }



def _validated_marker_records(target: Path, entries):
    """Validate marker ownership records before reusing them for apply/rollback."""
    if not isinstance(entries, list):
        return None, "installed records must be an array"
    records = {}
    for entry in entries:
        if not isinstance(entry, dict):
            return None, "marker contains a malformed installed entry"
        relative = entry.get("path")
        digest = entry.get("sha256")
        parts = _safe_relative_parts(relative)
        if parts is None or relative == MARKER_NAME or not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            return None, "marker contains an unsafe path or digest"
        if relative in records:
            return None, "marker contains a duplicate installed path"
        unsafe = _unsafe_target_component(target, relative)
        if unsafe:
            return None, "unsafe installed path " + relative + ": " + unsafe
        records[relative] = digest
    return records, None



def build_upgrade_plan(target: Path, capabilities) -> dict:
    """Plan a safe upgrade of files previously installed and still unmodified."""
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        return {"tool": TOOL, "mode": "upgrade", "target": str(target), "error": "target root is a symlink or not a directory"}
    marker_path = target / MARKER_NAME
    if marker_path.is_symlink():
        return {"tool": TOOL, "mode": "upgrade", "target": str(target), "error": "bootstrap marker is a symlink"}
    marker = read_marker(target)
    if not isinstance(marker, dict) or marker.get("unparsable") or marker.get("tool") != TOOL:
        return {"tool": TOOL, "mode": "upgrade", "target": str(target), "error": "no valid GovCheck bootstrap marker; apply the package before upgrading"}
    records, marker_error = _validated_marker_records(target, marker.get("installed"))
    if marker_error:
        return {"tool": TOOL, "mode": "upgrade", "target": str(target), "error": "bootstrap marker " + marker_error}
    marker_capabilities = marker.get("capabilities", [])
    if not isinstance(marker_capabilities, list) or any(not isinstance(item, str) for item in marker_capabilities):
        return {"tool": TOOL, "mode": "upgrade", "target": str(target), "error": "bootstrap marker capabilities are malformed"}
    actions = []
    for relative in selected_files(capabilities):
        source = PACKAGE_ROOT / relative
        destination = target / relative
        source_digest = sha256_file(source)
        record = {"path": relative, "source_sha256": source_digest}
        unsafe = _unsafe_target_component(target, relative)
        if unsafe:
            record["action"] = "conflict"
            record["reason"] = unsafe
        elif destination.exists() and not destination.is_file():
            record["action"] = "conflict"
            record["reason"] = "existing non-file path"
        elif not destination.exists():
            record["action"] = "create"
        else:
            existing_digest = sha256_file(destination)
            record["existing_sha256"] = existing_digest
            if relative in records:
                record["previous_owned_sha256"] = records[relative]
                if existing_digest != records[relative]:
                    record["action"] = "conflict"
                    record["reason"] = "owned file changed since the last GovCheck apply"
                elif existing_digest == source_digest:
                    record["action"] = "identical"
                else:
                    record["action"] = "update"
            elif existing_digest == source_digest:
                record["action"] = "identical"
                record["reason"] = "pre-existing identical file is not GovCheck-owned"
            else:
                record["action"] = "conflict"
                record["reason"] = "pre-existing file is not GovCheck-owned"
        actions.append(record)
    summary = {}
    for action in actions:
        summary[action["action"]] = summary.get(action["action"], 0) + 1
    return {
        "tool": TOOL,
        "mode": "upgrade",
        "package_version": package_version(),
        "package_digest": package_digest(),
        "target": str(target),
        "capabilities": list(capabilities),
        "marker_sha256": sha256_file(marker_path),
        "actions": actions,
        "summary": summary,
    }


def apply_upgrade_plan(target: Path, capabilities, plan_path=None):
    """Apply only creates and updates authorized by an unchanged ownership marker."""
    plan = build_upgrade_plan(target, capabilities)
    if "error" in plan:
        return plan, 2
    if plan_path is not None:
        try:
            loaded = json.loads(Path(plan_path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            return {"tool": TOOL, "target": str(target), "error": "cannot read upgrade plan: " + str(exc)}, 2
        expected = ("mode", "target", "package_digest", "marker_sha256", "capabilities", "actions")
        if not isinstance(loaded, dict) or any(loaded.get(key) != plan.get(key) for key in expected):
            return {"tool": TOOL, "target": str(target), "error": "stale or malformed upgrade plan; re-run plan --mode upgrade"}, 2

    marker_path = target / MARKER_NAME
    if target.is_symlink() or marker_path.is_symlink() or not marker_path.is_file():
        return {"tool": TOOL, "target": str(target), "error": "target or bootstrap marker changed since upgrade planning"}, 2
    if sha256_file(marker_path) != plan["marker_sha256"]:
        return {"tool": TOOL, "target": str(target), "error": "stale upgrade plan: bootstrap marker changed; re-run plan --mode upgrade"}, 2
    marker = read_marker(target)
    if not isinstance(marker, dict) or marker.get("tool") != TOOL:
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker is invalid or not owned by GovCheck"}, 2
    records, marker_error = _validated_marker_records(target, marker.get("installed"))
    if marker_error:
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker " + marker_error}, 2
    old_capabilities = marker.get("capabilities", [])
    if not isinstance(old_capabilities, list) or any(not isinstance(item, str) for item in old_capabilities):
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker capabilities are malformed"}, 2
    created = []
    updated = []
    identical = 0
    conflicts = []
    for action in plan["actions"]:
        relative = action["path"]
        destination = target / relative
        if action["action"] in ("create", "update"):
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes((PACKAGE_ROOT / relative).read_bytes())
            records[relative] = action["source_sha256"]
            if action["action"] == "create":
                created.append(relative)
            else:
                updated.append(relative)
        elif action["action"] == "identical":
            identical += 1
        else:
            conflicts.append(relative)

    updated_marker = {
        "tool": TOOL,
        "package_version": plan["package_version"],
        "package_digest": plan["package_digest"],
        "capabilities": sorted(set(old_capabilities) | set(plan["capabilities"])),
        "installed": [{"path": path, "sha256": digest} for path, digest in sorted(records.items())],
        "conflicts": sorted(conflicts),
    }
    (target / MARKER_NAME).write_text(json.dumps(updated_marker, indent=2, ensure_ascii=False) + chr(10), encoding="utf-8")
    result = {
        "tool": TOOL,
        "mode": "upgrade",
        "package_version": plan["package_version"],
        "package_digest": plan["package_digest"],
        "target": str(target),
        "created": sorted(created),
        "updated": sorted(updated),
        "already_current": identical,
        "conflicts_preserved": sorted(conflicts),
        "marker": MARKER_NAME,
    }
    return result, 0

def apply_plan(target: Path, capabilities, plan_path=None):
    if target.is_symlink():
        return {"tool": TOOL, "target": str(target), "error": "target root is a symlink; refusing to write through it"}, 2
    if target.exists() and not target.is_dir():
        return {"tool": TOOL, "target": str(target), "error": "target exists but is not a directory"}, 2
    marker_path = target / MARKER_NAME
    existing_installed = {}
    existing_capabilities = []
    if marker_path.is_symlink():
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker is a symlink; refusing to overwrite it"}, 2
    if marker_path.exists():
        existing_marker = read_marker(target)
        if not isinstance(existing_marker, dict) or existing_marker.get("tool") != TOOL:
            return {"tool": TOOL, "target": str(target), "error": "existing bootstrap marker is invalid or not owned by GovCheck; refusing to overwrite it"}, 2
        existing_installed, marker_error = _validated_marker_records(target, existing_marker.get("installed"))
        if marker_error:
            return {"tool": TOOL, "target": str(target), "error": "existing bootstrap marker " + marker_error + "; refusing to overwrite it"}, 2
        existing_capabilities = existing_marker.get("capabilities", [])
        if not isinstance(existing_capabilities, list) or any(not isinstance(item, str) for item in existing_capabilities):
            return {"tool": TOOL, "target": str(target), "error": "existing bootstrap marker capabilities are malformed"}, 2
    plan = build_plan(target, capabilities)
    if plan_path is not None:
        try:
            loaded = json.loads(Path(plan_path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            return {"tool": TOOL, "target": str(target), "error": "cannot read plan: " + str(exc)}, 2
        expected = ("tool", "target", "capabilities", "package_digest", "actions")
        if not isinstance(loaded, dict) or any(loaded.get(key) != plan.get(key) for key in expected):
            return {"tool": TOOL, "target": str(target), "error": "stale or malformed plan: target, capabilities or package changed since the plan was produced; run plan again"}, 2
    target.mkdir(parents=True, exist_ok=True)
    created = []
    conflicts = []
    identical = 0
    for a in plan["actions"]:
        dst = target / a["path"]
        if a["action"] == "create":
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((PACKAGE_ROOT / a["path"]).read_bytes())
            created.append({"path": a["path"], "sha256": a["source_sha256"]})
        elif a["action"] == "identical":
            identical += 1
        else:
            conflicts.append(a["path"])
    installed_by_path = dict(existing_installed)
    for action in plan["actions"]:
        if action["action"] == "create":
            installed_by_path[action["path"]] = action["source_sha256"]
    installed = [{"path": path, "sha256": digest} for path, digest in sorted(installed_by_path.items())]
    marker = {
        "tool": TOOL,
        "package_version": plan["package_version"],
        "package_digest": plan["package_digest"],
        "capabilities": sorted(set(existing_capabilities) | set(plan["capabilities"])),
        "installed": installed,
        "conflicts": sorted(conflicts),
    }
    (target / MARKER_NAME).write_text(json.dumps(marker, indent=2, ensure_ascii=False) + chr(10), encoding="utf-8")
    result = {
        "tool": TOOL,
        "package_version": plan["package_version"],
        "package_digest": plan["package_digest"],
        "target": str(target),
        "created": created,
        "created_count": len(created),
        "already_present": identical,
        "conflicts_preserved": sorted(conflicts),
        "marker": MARKER_NAME,
    }
    return result, 0


def rollback_target(target: Path):
    mp = target / MARKER_NAME
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        return {"tool": TOOL, "target": str(target), "error": "target root is a symlink or not a directory; refusing rollback"}, 1
    marker = read_marker(target)
    if marker is None:
        return {"tool": TOOL, "target": str(target), "error": "no bootstrap marker " + MARKER_NAME + "; nothing to roll back"}, 1
    if not isinstance(marker, dict) or marker.get("unparsable") or marker.get("tool") != TOOL or not isinstance(marker.get("installed"), list):
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker is invalid or not owned by GovCheck; refusing rollback"}, 1

    records, marker_error = _validated_marker_records(target, marker["installed"])
    if marker_error:
        return {"tool": TOOL, "target": str(target), "error": "bootstrap marker " + marker_error}, 1
    validated = [
        (relative, target.joinpath(*_safe_relative_parts(relative)), digest)
        for relative, digest in sorted(records.items())
    ]

    removed = []
    for relative, path, digest in validated:
        if path.is_file() and not path.is_symlink() and sha256_file(path) == digest:
            path.unlink()
            removed.append(relative)
    dirs = sorted({target.joinpath(*_safe_relative_parts(r)).parent for r in removed}, key=lambda d: len(d.parts), reverse=True)
    for directory in dirs:
        try:
            if directory != target and directory.is_dir() and not directory.is_symlink() and not any(directory.iterdir()):
                directory.rmdir()
        except OSError:
            pass
    mp.unlink()
    return {"tool": TOOL, "target": str(target), "removed": sorted(removed), "removed_count": len(removed), "marker": MARKER_NAME}, 0


def emit(report, out_path, lines) -> None:
    for line in lines:
        print(line)
    if out_path:
        Path(out_path).write_text(json.dumps(report, indent=2, ensure_ascii=False) + chr(10), encoding="utf-8")
        print("report written to " + str(out_path))


def legacy_main(argv) -> int:
    parser = argparse.ArgumentParser(description="Generate the governance tree of a governed repository from the GovCheck package (empty targets only).")
    parser.add_argument("target", type=Path, help="target repository root (created if missing)")
    args = parser.parse_args(argv)
    target = args.target.expanduser().absolute()
    if target.is_symlink():
        print("Target " + str(target) + " is a symlink; refusing to write through it.")
        return 1
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        print("Target " + str(target) + " is not empty or is not a directory; refusing to overwrite.")
        print("Use the inspect, plan and apply subcommands to adopt GovCheck in an existing repository.")
        return 1
    target.mkdir(parents=True, exist_ok=True)
    for rel in selected_files(list(DEFAULT_CAPABILITIES)):
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PACKAGE_ROOT / rel, dst)
    print("Governance tree generated in " + str(target))
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in SUBCOMMANDS:
        return legacy_main(argv)
    command = argv[0]
    parser = argparse.ArgumentParser(prog="python3 bootstrap.py " + command)
    parser.add_argument("target", type=Path, help="target repository root")
    if command in ("plan", "apply"):
        parser.add_argument("--mode", choices=("install", "upgrade"), default="install", help="plan/apply mode; upgrade only replaces unchanged GovCheck-owned files")
        parser.add_argument("--capabilities", default=None, help="comma-separated subset of: " + ", ".join(DEFAULT_CAPABILITIES))
    if command == "apply":
        parser.add_argument("--plan", default=None, help="plan JSON produced by the plan subcommand; apply aborts if stale")
    parser.add_argument("--out", default=None, help="write the JSON report here")
    args = parser.parse_args(argv[1:])
    target = args.target.expanduser().absolute()
    caps = parse_capabilities(getattr(args, "capabilities", None))
    if command == "inspect":
        report = inspect_target(target)
        lines = [
            "inspect " + str(target),
            "  package " + report["package_version"] + " digest " + report["package_digest"][:12] + " (" + str(report["package_file_count"]) + " files)",
            "  target exists=" + str(report["exists"]) + " empty=" + str(report["empty"]) + " git=" + str(report["is_git_repo"]),
            "  present: " + (", ".join(report["present_top_level"]) or "-"),
            "  conflicts: " + (", ".join(report["conflicts"]) or "none"),
            "  marker: " + ("present" if report["marker"] else "none"),
        ]
        emit(report, args.out, lines)
        return 0
    if command == "plan":
        mode = getattr(args, "mode", "install")
        report = build_upgrade_plan(target, caps) if mode == "upgrade" else build_plan(target, caps)
        if "error" in report:
            print("plan aborted: " + report["error"])
            return 2
        s = report["summary"]
        lines = [
            "plan " + mode + " " + str(target) + " (package " + report["package_version"] + ", digest " + report["package_digest"][:12] + ")",
            "  create=" + str(s.get("create", 0)) + " update=" + str(s.get("update", 0)) + " identical=" + str(s.get("identical", 0)) + " conflict=" + str(s.get("conflict", 0)),
        ]
        emit(report, args.out, lines)
        return 0
    if command == "apply":
        mode = getattr(args, "mode", "install")
        if mode == "upgrade":
            report, code = apply_upgrade_plan(target, caps, plan_path=getattr(args, "plan", None))
        else:
            report, code = apply_plan(target, caps, plan_path=getattr(args, "plan", None))
        if code != 0:
            print("apply aborted: " + str(report.get("error")))
            return code
        if mode == "upgrade":
            lines = [
                "apply upgrade " + str(target) + " (package " + report["package_version"] + ", digest " + report["package_digest"][:12] + ")",
                "  created=" + str(len(report["created"])) + " updated=" + str(len(report["updated"])) + " already_current=" + str(report["already_current"]) + " conflicts_preserved=" + str(len(report["conflicts_preserved"])),
                "  marker written: " + report["marker"],
            ]
        else:
            lines = [
                "apply install " + str(target) + " (package " + report["package_version"] + ", digest " + report["package_digest"][:12] + ")",
                "  created=" + str(report["created_count"]) + " already_present=" + str(report["already_present"]) + " conflicts_preserved=" + str(len(report["conflicts_preserved"])),
                "  marker written: " + report["marker"],
            ]
        for c in report["conflicts_preserved"]:
            lines.append("    conflict preserved: " + c)
        emit(report, args.out, lines)
        return 0
    report, code = rollback_target(target)
    if code != 0:
        print("rollback failed: " + str(report.get("error")))
        return code
    emit(report, args.out, ["rollback " + str(target) + ": removed " + str(report["removed_count"]) + " installed file(s)"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
