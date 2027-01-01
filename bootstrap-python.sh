#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 not found on PATH."
    read -r -p "Install python3 via system package manager now? [Y/n]: " ans
    if [[ -z "${ans}" || "${ans}" =~ ^[Yy] ]]; then
        if command -v apt-get >/dev/null 2>&1; then
            sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip
        elif command -v dnf >/dev/null 2>&1; then
            sudo dnf install -y python3 python3-pip
        elif command -v pacman >/dev/null 2>&1; then
            sudo pacman -Sy --noconfirm python python-pip
        elif command -v brew >/dev/null 2>&1; then
            brew install python
        else
            echo "No supported package manager (apt/dnf/pacman/brew) found. Install Python 3.11+ manually." >&2
            exit 1
        fi
    fi
fi

echo "[OK] Active Python: $(python3 --version)"
SM="${SCRIPT_DIR}/setup_manager.py"
if [[ -f "${SM}" ]]; then
    read -r -p "Launch setup_manager.py now? [Y/n]: " go
    if [[ -z "${go}" || "${go}" =~ ^[Yy] ]]; then
        read -r -p "Target workspace root [default: ${WORKSPACE_ROOT}]: " tr
        tr="${tr:-${WORKSPACE_ROOT}}"
        if [[ -f "${WORKSPACE_ROOT}/bundle.manifest.json" ]]; then
            python3 "${SM}" --target-root "${tr}" --bundle-root "${WORKSPACE_ROOT}" --unattended
        else
            python3 "${SM}" --target-root "${tr}" --bundle-root "${WORKSPACE_ROOT}" --existing-policy skip --init-git
        fi
    fi
fi
