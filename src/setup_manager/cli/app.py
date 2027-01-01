#!/usr/bin/env python3
"""setup_manager - Cross-platform ecosystem setup, pre-flight verification & path relocator (ForgeTool v1.0)."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

TOOL_ID = "setup_manager"
TOOL_NAME = "Ecosystem Setup Manager"
TOOL_VERSION = "0.3.0"
REPO_ROOT = Path(__file__).resolve().parents[3]


def build_tool_manifest() -> dict[str, Any]:
    return {
        "schema_version": "forge-tool-1.0",
        "tool_id": TOOL_ID,
        "name": TOOL_NAME,
        "version": TOOL_VERSION,
        "entrypoint": "setup_manager.py",
        "description": "Cross-platform resumable ecosystem setup, version-aware pre-flight verification, and path relocator.",
        "capabilities": ["preflight_diff", "relocate", "provision_venvs", "provision_toolchains", "build", "verify"],
        "cli": {
            "manifest_flag": "--tool-manifest",
            "gui_flag": "--gui",
            "plan_flag": "--plan",
        },
    }


def _cmd_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        res = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=10)
        out = (res.stdout or res.stderr or "").strip().splitlines()
        return out[0].strip() if out else "installed"
    except Exception:
        return "installed"


def _find_msvc_version() -> str | None:
    if os.name != "nt":
        return None
    vswhere = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if vswhere.is_file():
        res = subprocess.run(
            [str(vswhere), "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationVersion"],
            capture_output=True, text=True,
        )
        ver = res.stdout.strip()
        if ver:
            return f"MSVC {ver}"
    for base_vs in (Path(r"C:\Program Files (x86)\Microsoft Visual Studio"), Path(r"C:\Program Files\Microsoft Visual Studio")):
        if base_vs.is_dir():
            for cl in sorted(base_vs.glob("*/*/VC/Tools/MSVC/*/bin/Hostx64/x64/cl.exe"), reverse=True):
                return f"MSVC ({cl.parents[3].name})"
    return None


def inspect_installed_vs_requested(target_root: Path) -> list[dict[str, str]]:
    df = target_root / "devforge"
    profiles_dir = df / "workbench" / "configs" / "profiles"
    rows: list[dict[str, str]] = []

    req_py = "3.11+"
    base_prof = profiles_dir / "01-system-base-python-vscode-tools.json"
    if base_prof.is_file():
        data = json.loads(base_prof.read_text(encoding="utf-8"))
        tasks = data.get("tasks", {}) if isinstance(data.get("tasks"), dict) else {}
        pm_params = tasks.get("python_manager", {}).get("params", {})
        if pm_params.get("version"):
            req_py = str(pm_params["version"])
    cur_py = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_status = "MATCH" if cur_py.startswith(".".join(req_py.split(".")[:2])) or sys.version_info >= (3, 11) else "DRIFT"
    rows.append({"component": "Python", "requested": req_py, "installed": cur_py, "status": py_status})

    llvm_bin = Path(r"C:\Program Files\LLVM\bin\clangd.exe")
    clangd_cmd = str(llvm_bin) if (os.name == "nt" and llvm_bin.is_file()) else "clangd"
    conan_venv_exe = df / "tests" / "my_ws" / "conan2" / ("Scripts/conan.exe" if os.name == "nt" else "bin/conan")
    conan_cmd = str(conan_venv_exe) if conan_venv_exe.is_file() else "conan"
    probes = [
        ("Git", ["git", "--version"], "latest"),
        ("GitHub CLI", ["gh", "--version"], "latest"),
        ("CMake", ["cmake", "--version"], "3.25+"),
        ("Ninja", ["ninja", "--version"], "1.11+"),
        ("LLVM / clangd", [clangd_cmd, "--version"], "latest"),
        ("Conan", [conan_cmd, "--version"], "2.x"),
        ("go-task", ["task", "--version"], "3.x"),
    ]
    for label, cmd, req in probes:
        det = _cmd_version(cmd)
        rows.append({
            "component": label,
            "requested": req,
            "installed": det or "not found",
            "status": "MATCH" if det else "MISSING",
        })

    msvc = _find_msvc_version()
    gcc = _cmd_version(["g++", "--version"])
    comp_det = ", ".join(x for x in (msvc, gcc) if x) or "not found"
    rows.append({
        "component": "C/C++ Compilers",
        "requested": "MSVC / GCC",
        "installed": comp_det,
        "status": "MATCH" if comp_det != "not found" else "MISSING",
    })

    code_ver = _cmd_version(["code", "--version"])
    ext_count = 0
    if shutil.which("code"):
        res = subprocess.run([shutil.which("code"), "--list-extensions"], capture_output=True, text=True)
        if res.returncode == 0:
            ext_count = len([ln for ln in res.stdout.splitlines() if ln.strip()])
    rows.append({
        "component": "VS Code",
        "requested": "code + extensions",
        "installed": f"{code_ver} ({ext_count} extensions)" if code_ver else "not found",
        "status": "MATCH" if code_ver else "MISSING",
    })
    return rows


def print_preflight_table(rows: list[dict[str, str]]) -> None:
    print("\n=== Pre-Flight Verification: Requested vs. Installed ===")
    print(f"{'Component':<20} | {'Requested':<18} | {'Status':<8} | {'Installed'}")
    print("-" * 82)
    for r in rows:
        print(f"{r['component']:<20} | {r['requested']:<18} | {r['status']:<8} | {r['installed']}")
    print("-" * 82)


def _load_state(state_file: Path, force_reset: bool) -> dict[str, str]:
    if force_reset or not state_file.is_file():
        return {}
    try:
        return json.loads(state_file.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def _save_step(state_file: Path, state: dict[str, str], step: str) -> None:
    state[step] = datetime.now(timezone.utc).isoformat()
    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8", newline="\n")


def _venv_python(venv_dir: Path) -> Path:
    return venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _venv_bin(venv_dir: Path, exe_name: str) -> Path:
    return (venv_dir / "Scripts" / f"{exe_name}.exe") if os.name == "nt" else (venv_dir / "bin" / exe_name)


def run_setup(
    target_root: Path,
    bundle_root: Path | None = None,
    existing_policy: str = "skip",
    skip_toolchain: bool = False,
    skip_build: bool = False,
    init_git: bool = False,
    force_reset: bool = False,
    unattended: bool = False,
    profile_override: str = "",
) -> int:
    dest = target_root.resolve()
    state_file = dest / ".setup_state.json"
    state = _load_state(state_file, force_reset)

    rows = inspect_installed_vs_requested(dest if dest.exists() else (bundle_root or REPO_ROOT.parent))
    print_preflight_table(rows)
    if existing_policy == "ask" and not unattended:
        ans = input("\nProceed with setup using policy 'ask'? [Y/n]: ").strip().lower()
        if ans in ("n", "no"):
            print("Aborted by user.")
            return 0

    if "1_copy" not in state:
        print(f"=== [1/6] Preparing target root: {dest} ===")
        dest.mkdir(parents=True, exist_ok=True)
        if bundle_root and bundle_root.resolve() != dest:
            for item in bundle_root.iterdir():
                if item.name in (".setup_state.json", "_bundle_stage"):
                    continue
                dst_item = dest / item.name
                if item.is_dir():
                    shutil.copytree(item, dst_item, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, dst_item)
        _save_step(state_file, state, "1_copy")
    else:
        print("=== [1/6] Target root already staged (resuming) ===")

    df = dest / "devforge"

    if "2_relocate" not in state:
        print("=== [2/6] Relocating workspace paths & regenerating launchers ===")
        reloc_script = df / "scripts" / "relocate_workspace.py"
        if reloc_script.is_file():
            subprocess.run([sys.executable, str(reloc_script), str(dest)], check=True)
        _save_step(state_file, state, "2_relocate")
    else:
        print("=== [2/6] Workspace paths already relocated (resuming) ===")

    conan_venv = df / "tests" / "my_ws" / "conan2"
    if "3_venvs" not in state:
        print("=== [3/6] Provisioning Python virtual environments & dependencies ===")
        env = os.environ.copy()
        env["PIP_DEFAULT_TIMEOUT"] = "120"
        for pkg_name in ("project_bootstrap", "project_migrator", "discussion_bootstrap", "sysforge", "image_manager", "chatbridge", "setup_manager", "bundle_manager"):
            pkg_dir = dest / pkg_name
            if not (pkg_dir / "pyproject.toml").is_file():
                continue
            vdir = pkg_dir / ".venv"
            if not vdir.is_dir():
                subprocess.run([sys.executable, "-m", "venv", str(vdir)], check=True)
            vpy = _venv_python(vdir)
            subprocess.run([str(vpy), "-m", "pip", "install", "--upgrade", "pip", "--quiet"], env=env, check=True)
            subprocess.run([str(vpy), "-m", "pip", "install", "-e", str(pkg_dir), "--quiet"], env=env, check=True)
            print(f"[VENV OK] {pkg_dir}")

        if not conan_venv.is_dir():
            subprocess.run([sys.executable, "-m", "venv", str(conan_venv)], check=True)
        subprocess.run([str(_venv_python(conan_venv)), "-m", "pip", "install", "--upgrade", "pip", "conan", "--quiet"], env=env, check=True)
        _save_step(state_file, state, "3_venvs")
    else:
        print("=== [3/6] Python virtual environments already provisioned (resuming) ===")

    if not skip_toolchain:
        if "4_toolchains" not in state:
            print("=== [4/6] Provisioning workstation compilers, tools & VS Code extensions ===")
            app_py = df / "workbench" / "app.py"
            profiles = [profile_override] if profile_override else ["01-system-base-python-vscode-tools.json", "03-workspace-my-ws.json"]
            for prof_name in profiles:
                prof_path = Path(prof_name) if Path(prof_name).is_file() else (df / "workbench" / "configs" / "profiles" / prof_name)
                if prof_path.is_file():
                    res = subprocess.run([sys.executable, str(app_py), "--profile", str(prof_path), "--headless", "--existing-policy", existing_policy])
                    if res.returncode != 0:
                        raise RuntimeError(f"Profile {prof_path.name} failed (exit code {res.returncode}). Re-run setup_manager.py to resume.")
            _save_step(state_file, state, "4_toolchains")
        else:
            print("=== [4/6] Toolchains & VS Code extensions already provisioned (resuming) ===")


    if not skip_build:
        if "5_build" not in state:
            print("=== [5/6] Rebuilding C++/Conan sample project & standalone workbench binary ===")
            conan_exe = _venv_bin(conan_venv, "conan")
            if conan_exe.is_file():
                subprocess.run([str(conan_exe), "profile", "detect", "--force"], check=False)
            glx_dir = df / "tests" / "my_ws" / "projects" / "glxgears"
            if glx_dir.is_dir() and shutil.which("task"):
                build_env = os.environ.copy()
                build_env["PATH"] = f"{conan_exe.parent}{os.pathsep}{build_env.get('PATH', '')}"
                subprocess.run(["task", "build"], cwd=str(glx_dir), env=build_env, check=True)
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller", "--quiet"], check=True)
            subprocess.run([sys.executable, "build_suite.py", "--only", "workbench", "--clean-temp"], cwd=str(df), check=True)
            _save_step(state_file, state, "5_build")
        else:
            print("=== [5/6] Binaries already built (resuming) ===")

    if "6_finalize" not in state:
        if init_git and shutil.which("git"):
            print("=== [6/6] Initializing clean Git repositories ===")
            git_dirs = [p for p in dest.iterdir() if p.is_dir() and not p.name.startswith(".")] + [
                df / "tests" / "my_ws",
                df / "tests" / "my_ws" / "projects" / "glxgears",
            ]
            for g in git_dirs:
                if g.is_dir() and not (g / ".git").exists():
                    subprocess.run(["git", "-C", str(g), "init", "-b", "main"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                    subprocess.run(["git", "-C", str(g), "add", "-A"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                    subprocess.run(["git", "-C", str(g), "commit", "-m", "chore(init): initialize repository"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        print("=== [6/6] Running cross-tool integration verification ===")
        res = subprocess.run([sys.executable, "scripts/verify_integration.py"], cwd=str(df))
        if res.returncode != 0:
            raise RuntimeError(f"verify_integration.py failed (exit code {res.returncode}).")
        _save_step(state_file, state, "6_finalize")

    print(f"\n[SETUP COMPLETE] Ecosystem ready at {dest}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=f"{TOOL_NAME} (ForgeTool v1.0)")
    ap.add_argument("--tool-manifest", action="store_true", help="Print ForgeTool v1.0 JSON manifest and exit")
    ap.add_argument("--tool-execute", action="store_true", help="Run non-interactively in ForgeTool plugin mode")
    ap.add_argument("--dry-run", action="store_true", help="Run pre-flight plan without modifying disk")
    ap.add_argument("--gui", action="store_true", help="Launch graphical interface")
    ap.add_argument("--plan", action="store_true", help="Run Requested vs. Installed pre-flight diff only")
    ap.add_argument("--target-root", default=str(REPO_ROOT.parent), help="Destination workspace root directory")
    ap.add_argument("--bundle-root", default="", help="Source bundle root if copying from an extracted archive")
    ap.add_argument("--profile", default="", help="Custom workbench setup profile JSON path")
    ap.add_argument("--existing-policy", choices=("skip", "ask", "force"), default="skip", help="Action when a tool is already installed")
    ap.add_argument("--skip-toolchain", action="store_true", help="Skip workstation toolchain & VS Code extension provisioning")
    ap.add_argument("--skip-build", action="store_true", help="Skip C++/Conan & PyInstaller builds")
    ap.add_argument("--init-git", action="store_true", help="Initialize clean Git repositories on main")
    ap.add_argument("--force-reset", action="store_true", help="Ignore .setup_state.json checkpoints and run all steps")
    ap.add_argument("--unattended", action="store_true", help="Run non-interactively without prompts")
    args = ap.parse_args(argv)

    if args.tool_manifest:
        print(json.dumps(build_tool_manifest(), indent=2))
        return 0

    target = Path(args.target_root).resolve()
    if args.unattended: args.unattended = True
    if args.tool_execute: args.unattended = True
    if args.plan or args.dry_run:
        print_preflight_table(inspect_installed_vs_requested(target))
        return 0

    if args.gui:
        print(f"[{TOOL_ID}] GUI mode delegates to CLI setup; running pre-flight plan...")
        print_preflight_table(inspect_installed_vs_requested(target))
        return 0

    b_root = Path(args.bundle_root).resolve() if args.bundle_root else None
    manifest_file = (b_root / "bundle.manifest.json") if b_root else (target / "bundle.manifest.json")
    if args.unattended and manifest_file.is_file():
        mdata = json.loads(manifest_file.read_text(encoding="utf-8"))
        uopts = mdata.get("unattended", {})
        args.existing_policy = str(uopts.get("existing_policy", args.existing_policy))
        args.skip_toolchain = bool(uopts.get("skip_toolchain", args.skip_toolchain))
        args.skip_build = bool(uopts.get("skip_build", args.skip_build))
        args.init_git = bool(uopts.get("init_git", args.init_git))
        if mdata.get("custom_profile") and not args.profile:
            args.profile = str((b_root or target) / mdata["custom_profile"])
    return run_setup(
        target_root=target,
        bundle_root=b_root,
        existing_policy=args.existing_policy,
        skip_toolchain=args.skip_toolchain,
        skip_build=args.skip_build,
        init_git=args.init_git,
        force_reset=args.force_reset,
        unattended=args.unattended,
        profile_override=args.profile,
    )


if __name__ == "__main__":
    raise SystemExit(main())
