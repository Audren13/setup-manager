# DevForge & SysForge Ecosystem - Quickstart

## 1. Fresh Machine Bootstrap (Always Run From `setup_manager/`)
- **Windows (PowerShell):** `powershell -ExecutionPolicy Bypass -File .\setup_manager\Bootstrap-Python.ps1`
- **Linux / macOS (Bash):** `bash ./setup_manager/bootstrap-python.sh`

## 2. Ecosystem Setup & Pre-Flight Verification (`setup_manager`)
- Inspect **Requested vs. Installed** state: `python setup_manager/setup_manager.py --plan --target-root .`
- Run or resume full setup: `python setup_manager/setup_manager.py --target-root . --existing-policy skip --init-git`
- Unattended portable bundle execution: `python setup_manager/setup_manager.py --target-root <TargetDir> --bundle-root . --unattended`

## 3. Custom Unattended Bundle Creation (`bundle_manager`)
- Interactive module & profile configurator: `python bundle_manager/bundle_manager.py --interactive`
- Non-interactive full archive: `python bundle_manager/bundle_manager.py --modules all --out ./devforge_ecosystem_bundle.zip`
