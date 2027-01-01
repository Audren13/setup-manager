from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

REQUIRED_DOCS = [
    "docs/AI_COLLABORATION_PROTOCOL.md",
    "docs/01_REQUIREMENTS_PROMPT.md",
    "docs/02_SOLUTION_SPECIFICATIONS.md",
    "docs/03_SOLUTION_DESIGN.md",
    "docs/04_IMPLEMENTATION_TEST_PLAN.md",
    "CHANGELOG.md",
    "README.md",
]
LF_EXTS = {".py", ".md", ".yml", ".yaml", ".toml", ".json"}
IGNORE_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "build", "dist", ".cache", ".project_migrator", "output", "logs", "tmp", ".tmp", "snapshots"}
NOTES_START = "<!-- USER_SESSION_NOTES_START -->"
NOTES_END = "<!-- USER_SESSION_NOTES_END -->"
_CAPTURED_RE = re.compile(r"^\*\*Captured:\*\* .*$", re.MULTILINE)
_GENERATED_RE = re.compile(r"^\*\*Generated:\*\* .*? \|", re.MULTILINE)


def _is_nested_repo_or_venv(root: Path, p: Path) -> bool:
    rel_parts = p.relative_to(root).parts
    for depth in range(1, len(rel_parts)):
        sub = root.joinpath(*rel_parts[:depth])
        if (sub / ".git").exists() or (sub / "pyvenv.cfg").is_file():
            return True
    return False


def _iter_repo_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*")
        if p.is_file()
        and not any(part in IGNORE_PARTS or part.endswith(".egg-info") for part in p.relative_to(root).parts)
        and not _is_nested_repo_or_venv(root, p)
    )


def _git_branch(root: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return "uninitialized"


def _sync_session_delta(root: Path, branch: str) -> str:
    delta_path = root / "docs/SESSION_DELTA.md"
    default_note = "- Lock down `docs/01_REQUIREMENTS_PROMPT.md` through `docs/04_IMPLEMENTATION_TEST_PLAN.md`, then run `task check`."
    note = default_note
    imported_sec = ""
    if delta_path.is_file():
        old = delta_path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        if NOTES_START in old and NOTES_END in old:
            note = old.split(NOTES_START, 1)[1].split(NOTES_END, 1)[0].strip() or default_note
        if "## Imported Reference Context" in old:
            imported_sec = "\n## Imported Reference Context" + old.split("## Imported Reference Context", 1)[1].rstrip()
    adrs: list[str] = []
    for adr in sorted((root / "docs/adr").glob("*.md")):
        if not adr.name.startswith("0000-"):
            first = next((ln[2:].strip() for ln in adr.read_text(encoding="utf-8-sig").splitlines() if ln.startswith("# ")), "")
            if first:
                adrs.append(f"- `{adr.name}`: {first}")
    now = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Session Delta — {root.name}", "",
        f"**Captured:** {now}",
        f"**Source Thread:** Automated Workspace Sync (`branch={branch}`)",
        f"**Target Repository:** {root.name}", "",
        "## Decisions Locked", *(adrs or ["- Standardized `project_bootstrap` governance."]), "",
        "## Current Status", f"- **Git Branch:** `{branch}`", "",
        "## Immediate Next Action", NOTES_START, note, NOTES_END,
        *([imported_sec] if imported_sec else []),
    ]
    text = "\n".join(lines) + "\n"
    if delta_path.is_file():
        existing = delta_path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        if _CAPTURED_RE.sub("**Captured:** <TS>", existing) == _CAPTURED_RE.sub("**Captured:** <TS>", text):
            return existing.strip()
    delta_path.write_text(text, encoding="utf-8", newline="\n")
    return text.strip()


def generate_handoff(root: Path, copy_clip: bool = False) -> int:
    branch = _git_branch(root)
    delta = _sync_session_delta(root, branch)
    proto = (root / "docs/AI_COLLABORATION_PROTOCOL.md").read_text(encoding="utf-8-sig").strip()
    files = [p.relative_to(root).as_posix() for p in _iter_repo_files(root)]
    now = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"{root.name} (Engineering Workspace & Spec Suite)",
        f"**Generated:** {now} | **Git Branch:** `{branch}`",
        "", proto, "",
        "## Migrated Session Context (`docs/SESSION_DELTA.md`)", delta, "",
        f"## Active Project Files ({len(files)} files)", *[f"- `{f}`" for f in files],
    ]
    rendered = "\n".join(lines) + "\n"
    out = root / "docs/AI_CONTEXT_HANDOFF.md"
    if not out.is_file() or _GENERATED_RE.sub("**Generated:** <TS> |", out.read_text(encoding="utf-8-sig").replace("\r\n", "\n")) != _GENERATED_RE.sub("**Generated:** <TS> |", rendered):
        out.write_text(rendered, encoding="utf-8", newline="\n")
    if copy_clip and sys.platform.startswith("win") and shutil.which("clip"):
        subprocess.run(["clip"], input=out.read_bytes().decode("utf-8").encode("utf-16le"), check=False)
    print(f"Generated {out.relative_to(root)}")
    return 0


def verify_sync(root: Path) -> int:
    missing = [doc for doc in REQUIRED_DOCS if not (root / doc).exists()]
    if missing:
        print(f"Docs-as-Code verification failed. Missing: {missing}", file=sys.stderr)
        return 1
    hygiene_errors: list[str] = []
    for p in _iter_repo_files(root):
        raw = p.read_bytes()
        rel = p.relative_to(root).as_posix()
        if raw.startswith(b"\xef\xbb\xbf"):
            hygiene_errors.append(f"{rel}: contains UTF-8 BOM")
        if p.suffix.lower() in LF_EXTS and b"\r\n" in raw:
            hygiene_errors.append(f"{rel}: contains CRLF instead of LF")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8-sig")
    for adr in sorted((root / "docs/adr").glob("*.md")):
        if not adr.name.startswith("0000-"):
            adr_id = adr.name.split("-", 1)[0]
            if f"ADR-{adr_id}" not in changelog:
                hygiene_errors.append(f"ADR-{adr_id} missing from CHANGELOG.md")
    if hygiene_errors:
        print("Docs-as-Code verification failed:\n- " + "\n- ".join(hygiene_errors), file=sys.stderr)
        return 1
    generate_handoff(root)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--snapshots-dir", default=None)
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--handoff", action="store_true")
    parser.add_argument("--clipboard", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    if args.verify:
        return verify_sync(root)
    if getattr(args, "snapshot", False) or args.handoff:
        _auto_project_snapshot(root, getattr(args, "snapshots_dir", None))
    if args.handoff:
        return generate_handoff(root, copy_clip=args.clipboard)
    return 0


if __name__ == "__main__":
    sys.exit(main())

def _auto_project_snapshot(root_dir: Path, snap_dir: str | None = None) -> None:
    import subprocess as _sp, sys as _sys
    out = Path(snap_dir) if (snap_dir and Path(snap_dir).is_absolute()) else (root_dir / (snap_dir or "snapshots"))
    sp_script = root_dir.parent / "snapshot_manager" / "snapshot_manager.py"
    if sp_script.is_file():
        _sp.run([_sys.executable, str(sp_script), str(root_dir), "--snapshots-dir", str(out)], capture_output=True, text=True)
