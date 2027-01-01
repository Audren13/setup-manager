#!/usr/bin/env python3
"""
Updates documentation (`README.md` CLI usage block), `CHANGELOG.md`, and upcoming
`RELEASE_NOTES.md` for `setup_manager` from live CLI `--help` output and Git history.
"""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys

TOOL_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = TOOL_DIR.parents[1]
TOOL_NAME = "setup_manager"
ENTRY_SCRIPT = TOOL_DIR / "setup_manager.py"

START_MARKER = "<!-- AUTO-GENERATED-CLI-HELP:START -->"
END_MARKER = "<!-- AUTO-GENERATED-CLI-HELP:END -->"


def _git(*args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", *args],
            cwd=str(REPO_ROOT),
            text=True,
            encoding="utf-8",
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return ""


def _capture_help() -> str:
    if not ENTRY_SCRIPT.is_file():
        return ""
    try:
        proc = subprocess.run(
            [sys.executable, str(ENTRY_SCRIPT), "--lang", "en", "--help"],
            cwd=str(TOOL_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return (proc.stdout or proc.stderr or "").strip()
    except Exception as exc:
        return f"(help unavailable: {exc})"


def update_readme(help_text: str) -> bool:
    readme = TOOL_DIR / "docs" / "reference.md"
    if not readme.is_file():
        readme.write_text(f"# `{TOOL_NAME}`\n\n", encoding="utf-8", newline="\n")
    content = readme.read_text(encoding="utf-8")
    block = f"{START_MARKER}\n```text\n{help_text}\n```\n{END_MARKER}"
    if START_MARKER in content and END_MARKER in content:
        updated = re.sub(
            rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
            lambda _: block,
            content,
            flags=re.DOTALL,
        )
    else:
        updated = content.rstrip() + f"\n\n## CLI Reference (Auto-Generated)\n\n{block}\n"
    if updated != content:
        readme.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def _recent_tool_commits() -> list[str]:
    latest_tag = _git("describe", "--tags", "--abbrev=0")
    rev_range = f"{latest_tag}..HEAD" if latest_tag else "HEAD"
    rel_tool = TOOL_DIR.relative_to(REPO_ROOT).as_posix()
    raw = _git("log", rev_range, "--no-merges", "--pretty=format:- %s (%h)", "--", rel_tool)
    commits = [ln.strip() for ln in raw.splitlines() if ln.strip() and not ln.startswith("- docs(")]
    staged = _git("diff", "--cached", "--name-only", "--", rel_tool)
    if staged:
        files = [Path(p).name for p in staged.splitlines() if p.strip()]
        commits.insert(0, f"- Pending staged updates in `{rel_tool}`: {', '.join(files[:8])}")
    return commits


def update_changelog_and_notes(next_version: str) -> list[Path]:
    changed: list[Path] = []
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    commits = _recent_tool_commits()
    bullet_block = "\n".join(commits) if commits else "- No unreleased changes recorded yet."

    # 1. Tool CHANGELOG.md
    cl_path = TOOL_DIR / "CHANGELOG.md"
    if not cl_path.is_file():
        cl_path.write_text(f"# Changelog — `{TOOL_NAME}`\n\n", encoding="utf-8", newline="\n")
    cl_txt = cl_path.read_text(encoding="utf-8")
    unreleased_hdr = "## [Unreleased]"
    section_body = f"{unreleased_hdr}\n_Updated: {today}_\n\n{bullet_block}\n"
    if unreleased_hdr in cl_txt:
        new_cl = re.sub(
            r"## \[Unreleased\].*?(?=\n## \[|\Z)",
            lambda _: section_body.rstrip(),
            cl_txt,
            count=1,
            flags=re.DOTALL,
        )
    else:
        parts = cl_txt.splitlines()
        title = parts[0] if parts else f"# Changelog — `{TOOL_NAME}`"
        rest = "\n".join(parts[1:]).lstrip()
        new_cl = f"{title}\n\n{section_body}\n{rest}".rstrip() + "\n"
    if "ADR-0001" not in new_cl:
        new_cl = new_cl.rstrip() + "\n\n## [0.1.0]\n- Initialized governance baseline and CLI reference architecture (ADR-0001).\n"
    if new_cl != cl_txt:
        cl_path.write_text(new_cl, encoding="utf-8", newline="\n")
        changed.append(cl_path)

    # 2. Tool RELEASE_NOTES.md (prepared for next release)
    rn_path = TOOL_DIR / "RELEASE_NOTES.md"
    rn_txt = (
        f"# Upcoming Release Notes — `{TOOL_NAME}` ({next_version})\n\n"
        f"_Prepared automatically on {today} for the next release._\n\n"
        f"## Summary of Changes\n\n"
        f"{bullet_block}\n"
    )
    if not rn_path.is_file() or rn_path.read_text(encoding="utf-8") != rn_txt:
        rn_path.write_text(rn_txt, encoding="utf-8", newline="\n")
        changed.append(rn_path)

    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Update docs, changelog, and release notes for {TOOL_NAME}.")
    parser.add_argument("--next-version", default="Next Release", help="Target version label for RELEASE_NOTES.md")
    args = parser.parse_args()

    modified: list[Path] = []
    help_txt = _capture_help()
    if help_txt and update_readme(help_txt):
        modified.append(TOOL_DIR / "README.md")
    modified.extend(update_changelog_and_notes(args.next_version))

    for p in modified:
        print(f"[{TOOL_NAME}] Updated {p.relative_to(REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
