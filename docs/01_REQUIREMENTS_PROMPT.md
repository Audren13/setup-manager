# 01 - Requirements & Scope: setup_manager

## Mission
Zero-dependency cross-platform Python & isolated virtual environment provisioner for the entire 20-repository workspace.

## Core Requirements
- Provide deterministic, idempotent CLI (--tool-manifest, --tool-execute, --dry-run) and GUI execution.
- Keep all temporary staging inside workspace-scoped .tmp/ directories and maintain UTF-8 No-BOM + LF hygiene.
