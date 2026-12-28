# setup_manager — Requirements Prompt (`01_REQUIREMENTS_PROMPT.md`)

## 1. Core Vision & Portability Constraints
- **Objective:** [Describe core tool mission, target domain, and primary value proposition]
- **Target Baseline & Cross-Platform Roadmap:** [e.g., Windows 11 x64/ARM64 baseline -> Linux, macOS, mobile]
- **Dependency & UI Philosophy:** [e.g., Python stdlib-first + targeted C/C++ native modules + NiceGUI/CLI]

## 2. Functional Requirements Summary
- **FR-01:** [Primary inspection/ingestion capability]
- **FR-02:** [Analysis/indexing/processing capability]
- **FR-03:** [Execution/optimization/safety capability]

## 3. Build Toolchain & Environment Constraints
- **OS & VCS:** Windows 11, Git for Windows (`.gitattributes` LF/CRLF hygiene), VSCode (`setup_manager.code-workspace`).
- **Languages & Build:** Python 3.11+ (`pyproject.toml`), C++17 (`CMake`, `CMakePresets.json` for MSVC 2019 & MinGW, `Conan 2`), orchestrated via `Taskfile.yml`.
