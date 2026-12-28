# setup_manager — Implementation, Documentation & Test Plan (`04_IMPLEMENTATION_TEST_PLAN.md`)

## 1. Iterative Lifecycle (`SPEC -> ADR -> TEST -> CODE -> SYNC`)
1. **Spec-First Gate:** Lock down `docs/01`..`04` specifications before writing implementation slices.
2. **Definition of Ready (DoR):** Requirements traced to `FR-XX`, ICDs defined, FMEA risks mitigated.
3. **Definition of Done (DoD):** Unit/Integration tests passing (`>= 85%` core coverage), `ruff`/`mypy` clean, ADRs updated, and `task check` green.

## 2. Continuous Docs-as-Code, Hooks & CI Governance
- Run `task hooks` once after `git init` to install the local `pre-commit` hook (`task check` + auto-staging `docs/AI_CONTEXT_HANDOFF.md`).
- Run `task check` before every commit to enforce canonical docs, UTF-8 No-BOM, `LF` line endings, and test synchronization (mirrored by `.github/workflows/ci.yml`).
- Run `task context` before closing any long AI session to update `docs/AI_CONTEXT_HANDOFF.md` and copy it to the clipboard.
