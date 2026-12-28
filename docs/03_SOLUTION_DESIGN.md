# setup_manager — Solution Design (`03_SOLUTION_DESIGN.md`)

## 1. High-Level Architecture (Mermaid)
```mermaid
flowchart TB
    UI["CLI / NiceGUI (Unprivileged)"] <--> Core["Headless Core Orchestrator"]
    Core <--> Sec["Security, Verifier & Rollback Boundary"]
    Core --> Plugins["Domain Plugins"]
    Plugins <--> HAL["Platform Adapters & C/C++ Native ABI"]
```

## 2. Interface Control Documents (ICDs)
- **ICD-01 (C ABI):** Pure `extern "C"` functions returning heap-allocated UTF-8 JSON freed via `sf_free_string()`.
- **ICD-02 (Plugin Contract):** Versioned Python ABCs and dataclass payloads.
- **ICD-03 (Cache & State Store):** SQLite3 transactional DB + JSON snapshot manifests.
