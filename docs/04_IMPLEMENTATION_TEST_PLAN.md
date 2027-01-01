# 04 - Implementation & Test Plan: setup_manager

## Verification Gates
- PYTHONPATH=src python -m unittest discover -s tests -p "test_*.py" -v.
- python setup_manager.py --tool-manifest & --plan dry-run verification.
