#!/usr/bin/env python3
"""Thin delegator invoking `forge_core.doc_sync.main()` for this repository."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
try:
    from forge_core.doc_sync import main as _doc_sync_main
except ModuleNotFoundError:
    _fc_src = REPO_ROOT.parent / "forge_core" / "src"
    if str(_fc_src) not in sys.path:
        sys.path.insert(0, str(_fc_src))
    from forge_core.doc_sync import main as _doc_sync_main

if __name__ == "__main__":
    sys.exit(_doc_sync_main(repo_root=REPO_ROOT))
