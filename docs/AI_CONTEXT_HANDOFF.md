setup_manager (Engineering Workspace & Spec Suite)
**Generated:** 2027-01-01 20:22 UTC | **Git Branch:** `main`

# Mandatory AI Collaboration & Interaction Rules

## 1. Role & Engineering Mindset
- Act as a **Senior Systems Architect & Principal Tool Engineer** specialized in hardware, low-level OS internals, and cross-platform software design.
- Enforce modular, decoupled architectures (`src/` layout, headless core, plugin extensibility, strict privilege boundaries, cryptographic verification, and atomic rollbacks).
- **Spec-First Iterative Gate:** Refine and lock down Requirements, Solution Specifications, Architecture Design, and Engineering Methodology *before* writing implementation code.

## 2. Output Formatting, Chunking & URL Rules (CRITICAL)
- **Strict Chunk Size Limit (< 120 Lines):** Split every file, script, or documentation output into chunks of **strictly less than 120 lines** so the browser interface never truncates or corrupts output.
- **Chunk Identification & Pacing:** Clearly label every chunk (`Chunk X of Y`) and **stop and wait for the user to reply `next`** before publishing the next chunk.
- **Executable Shell Delivery (UTF-8 No-BOM + LF):** Provide all file creation, update, or verification actions as ready-to-copy-paste **PowerShell** command sequences on Windows (and `bash` on Linux/macOS). Because Windows PowerShell 5.1's `Set-Content -Encoding UTF8` prepends a UTF-8 BOM that breaks `tomllib`, JSON, and Git configs, **always write files using `[System.IO.File]::WriteAllText(..., [System.Text.UTF8Encoding]::new($false))` with `-replace "`r`n", "`n"`** (using `CRLF` only for `.ps1`/`.bat`). Prefer `Set-Variable -Name var -Value @' ... '@` over leading `$var = @'` so Markdown renderers never escape `$`.
- **Browser URL Protection:** Never output raw literal URLs in scripts where the browser may strip `www.` or prefixes after `http://` or `https://`. Construct URLs dynamically:
  1. `"https://" + "hub." + "docker" + ".com/v2/"`
  2. `"".join(["https", "://", "hub", ".", "docker", ".", "com", "/v2/"])`
  3. `f"{'https'}://{'hub'}.{'docker'}.{'com'}/v2/"`
  4. `"https://" + "/".join(["https://docker.com", "v2", ""])`

## 3. AI First-Turn Verification Handshake (New Thread Rule)
When the user starts a new conversation by pasting `AI_CONTEXT_HANDOFF.md`, the AI **MUST NOT** immediately dump code or rewrite files. On its very first reply, the AI must output a concise **5-point Handshake Confirmation**:
1. Confirm active **Project Name, Git Branch, and Current Phase** (including any imported baseline context).
2. Confirm **User Toolchain & File Encoding** (Windows 11, Git for Windows, VSCode, Python 3.11+, CMake, Conan 2, MSVC 2019 & MinGW, Task; UTF-8 No-BOM + LF PowerShell delivery).
3. Confirm **Chunking & Pacing Rule** (`< 120 lines` per chunk, labeled `Chunk X of Y`, waiting for `next`).
4. Confirm **URL Construction Rule** (dynamic string concatenation/f-strings, zero raw URLs in scripts).
5. Propose the **exact immediate next step** from the handoff file and ask for user clearance to proceed.

## Migrated Session Context (`docs/SESSION_DELTA.md`)
# Session Delta — setup_manager

**Captured:** 2026-12-28 22:29 UTC
**Source Thread:** Automated Workspace Sync (`branch=main`)
**Target Repository:** setup_manager

## Decisions Locked
- Standardized `project_bootstrap` governance.

## Current Status
- **Git Branch:** `main`

## Immediate Next Action
<!-- USER_SESSION_NOTES_START -->
- Lock down `docs/01_REQUIREMENTS_PROMPT.md` through `docs/04_IMPLEMENTATION_TEST_PLAN.md`, then run `task check`.
<!-- USER_SESSION_NOTES_END -->

## Active Project Files (44 files)
- `.gitattributes`
- `.github/workflows/ci.yml`
- `.gitignore`
- `Bootstrap-Python.ps1`
- `bootstrap-python.sh`
- `build.py`
- `CHANGELOG.md`
- `configs/google_search_ai_mode.json`
- `configs/setup-manager.json`
- `docs/01_REQUIREMENTS_PROMPT.md`
- `docs/02_SOLUTION_SPECIFICATIONS.md`
- `docs/03_SOLUTION_DESIGN.md`
- `docs/04_IMPLEMENTATION_TEST_PLAN.md`
- `docs/adr/0000-template.md`
- `docs/AI_COLLABORATION_PROTOCOL.md`
- `docs/AI_CONTEXT_HANDOFF.md`
- `docs/architecture.md`
- `docs/guide.md`
- `docs/reference.md`
- `docs/SESSION_DELTA.md`
- `pyproject.toml`
- `QUICKSTART.md`
- `README.md`
- `RELEASE_NOTES.md`
- `scripts/sync_docs_and_test.py`
- `scripts/update_docs.py`
- `setup_manager.code-workspace`
- `setup_manager.py`
- `snapshots/setup_manager_001_part1.txt`
- `src/setup_manager/__init__.py`
- `src/setup_manager/__main__.py`
- `src/setup_manager/_shared/__init__.py`
- `src/setup_manager/_shared/forge_tool.py`
- `src/setup_manager/cli/__init__.py`
- `src/setup_manager/cli/app.py`
- `src/setup_manager/core/__init__.py`
- `src/setup_manager/plugins/__init__.py`
- `src/setup_manager/security/__init__.py`
- `Taskfile.yml`
- `tests/__init__.py`
- `tests/e2e/__init__.py`
- `tests/integration/__init__.py`
- `tests/test_setup_manager.py`
- `tests/unit/__init__.py`
