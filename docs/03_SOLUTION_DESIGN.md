# 03 - Architecture Design: setup_manager

## Component Structure
- src/setup_manager/cli/app.py (delegated by setup_manager.py): Discovers repositories, bootstraps standalone Python runtimes, and provisions per-repo .venv environments.
- Bootstrap-Python.ps1 & ootstrap-python.sh: Standalone OS bootstrap entrypoints.
- scripts/update_docs.py & scripts/sync_docs_and_test.py: Automated CLI reference and governance synchronization.
