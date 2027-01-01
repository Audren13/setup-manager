# Setup Manager - CLI & Configuration Reference

<!-- AUTO-GENERATED-CLI-HELP:START -->
```text
usage: setup_manager.py [-h] [--tool-manifest] [--tool-execute] [--dry-run]
                        [--gui] [--plan] [--target-root TARGET_ROOT]
                        [--bundle-root BUNDLE_ROOT] [--profile PROFILE]
                        [--existing-policy {skip,ask,force}]
                        [--skip-toolchain] [--skip-build] [--init-git]
                        [--force-reset] [--unattended]

Ecosystem Setup Manager (ForgeTool v1.0)

options:
  -h, --help            show this help message and exit
  --tool-manifest       Print ForgeTool v1.0 JSON manifest and exit
  --tool-execute        Run non-interactively in ForgeTool plugin mode
  --dry-run             Run pre-flight plan without modifying disk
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

<!-- AUTO-GENERATED-PARAM-REF:START -->
## Supported CLI / Plugin Parameters & Complete Configuration Schema

### JSON Configuration Files & Complete Key Schema

| Config File | Key Path | Type | Default / Sample | Possible Values | Purpose |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `setup_manager/configs/google_search_ai_mode.json` | `profile_name` | `str` | `"google_search_ai_mode"` | Any valid value | Configuration key `profile_name`. |
| `setup_manager/configs/google_search_ai_mode.json` | `description` | `str` | `"Project-local AI chat inspection snapshot config (<=28 KB split parts in snapshots/)."` | Any valid value | Human-readable summary describing the purpose of this configuration or manifest. |
| `setup_manager/configs/google_search_ai_mode.json` | `snapshots_dir` | `str` | `"snapshots"` | Any valid value | Configuration key `snapshots_dir`. |
| `setup_manager/configs/google_search_ai_mode.json` | `clean_previous` | `bool` | `true` | `true`, `false` | Configuration key `clean_previous`. |
| `setup_manager/configs/google_search_ai_mode.json` | `split_kb` | `int` | `28` | Any valid value | Configuration key `split_kb`. |
| `setup_manager/configs/google_search_ai_mode.json` | `scrub_secrets` | `bool` | `true` | `true`, `false` | Configuration key `scrub_secrets`. |
| `setup_manager/configs/setup-manager.json` | `tool_id` | `str` | `"setup_manager"` | Any valid value | Configuration key `tool_id`. |
| `setup_manager/configs/setup-manager.json` | `version` | `str` | `"0.1.0"` | Any valid value | Configuration key `version`. |
| `setup_manager/configs/setup-manager.json` | `defaults` | `dict` | `{}` | Any valid value | Configuration key `defaults`. |
<!-- AUTO-GENERATED-PARAM-REF:END -->
