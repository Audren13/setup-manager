# setup_manager (`ForgeTool v1.0`)

Cross-platform ecosystem setup orchestrator, version-aware pre-flight verifier, and workspace path relocator.

## Key Features
- **Version-Aware Pre-Flight Diff (`--plan`):** Compares requested profile specifications against installed Python, Git, gh, CMake, Ninja, LLVM/clangd, Conan, go-task, C/C++ compilers (`vswhere.exe`/GCC), and VS Code before installing.
- **Idempotent Existing-Tool Policy (`--existing-policy skip|ask|force`):** Skips, prompts, or forces reinstallation per detected component.
- **Resumable Checkpoints (`.setup_state.json`):** Safely resumes interrupted runs across `[1/6]` staging, `[2/6]` relocation, `[3/6]` virtualenvs, `[4/6]` toolchains, `[5/6]` builds, and `[6/6]` Git/verification (`--force-reset` to run from scratch).
- **Unattended Bundle Execution (`--unattended`):** Reads `bundle.manifest.json` and customized setup profiles automatically.

## CLI Usage
```bash
python setup_manager.py --tool-manifest
python setup_manager.py --plan --target-root /path/to/AI
python setup_manager.py --target-root /path/to/AI --existing-policy skip --init-git
python setup_manager.py --target-root /path/to/AI --bundle-root /path/to/extracted --unattended
```

## CLI Reference (Auto-Generated)

<!-- AUTO-GENERATED-CLI-HELP:START -->
```text
usage: setup_manager.py [-h] [--tool-manifest] [--gui] [--plan]
                        [--target-root TARGET_ROOT]
                        [--bundle-root BUNDLE_ROOT] [--profile PROFILE]
                        [--existing-policy {skip,ask,force}]
                        [--skip-toolchain] [--skip-build] [--init-git]
                        [--force-reset] [--unattended]

Ecosystem Setup Manager (ForgeTool v1.0)

options:
  -h, --help            show this help message and exit
  --tool-manifest       Print ForgeTool v1.0 JSON manifest and exit
  --gui                 Launch graphical interface
  --plan                Run Requested vs. Installed pre-flight diff only
  --target-root TARGET_ROOT
                        Destination workspace root directory
  --bundle-root BUNDLE_ROOT
                        Source bundle root if copying from an extracted
                        archive
  --profile PROFILE     Custom workbench setup profile JSON path
  --existing-policy {skip,ask,force}
                        Action when a tool is already installed
  --skip-toolchain      Skip workstation toolchain & VS Code extension
                        provisioning
  --skip-build          Skip C++/Conan & PyInstaller builds
  --init-git            Initialize clean Git repositories on main
  --force-reset         Ignore .setup_state.json checkpoints and run all steps
  --unattended          Run non-interactively without prompts
```
<!-- AUTO-GENERATED-CLI-HELP:END -->
