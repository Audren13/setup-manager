#!/usr/bin/env python3
"""Standardized ForgeTool v1.0 CLI, --tool-manifest, and --tool-execute contract."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys
from typing import Any, Callable


@dataclass(frozen=True)
class ToolSpec:
    tool_id: str
    name: str
    category: str
    version: str = "0.1.0"
    order: int = 50
    supported_os: tuple[str, ...] = ("windows", "linux", "macos")
    requires_admin: bool = False
    parameters: list[dict[str, Any]] = field(default_factory=list)
    capabilities: list[str] = field(default_factory=lambda: ["cli", "headless", "manifest"])

    def to_manifest(self) -> dict[str, Any]:
        return {
            "schema_version": "forge-tool-1.0",
            "tool_id": self.tool_id,
            "name": self.name,
            "category": self.category,
            "version": self.version,
            "order": self.order,
            "supported_os": list(self.supported_os),
            "requires_admin": self.requires_admin,
            "parameters": self.parameters,
            "capabilities": self.capabilities,
        }


def build_standard_parser(spec: ToolSpec, description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=spec.tool_id, description=description)
    p.add_argument("--version", action="version", version=f"{spec.tool_id} {spec.version}")
    p.add_argument("--lang", default="en", help="UI/output language code (default: en)")
    p.add_argument("--gui", action="store_true", help="Launch graphical interface if available")
    p.add_argument("--work-dir", default=".", help="Target workspace or working directory")
    p.add_argument("--profile", default="", help="Profile ID or JSON config path")
    p.add_argument("--params-file", default="", help="JSON file of execution parameters")
    p.add_argument("--set", dest="overrides", action="append", default=[], help="Override parameter KEY=VALUE")
    p.add_argument("--dry-run", action="store_true", help="Simulate actions without modifying disk")
    p.add_argument("--json", dest="as_json", action="store_true", help="Emit structured JSON output")
    p.add_argument("--package-cache-dir", default="", help="Shared offline package cache directory")
    p.add_argument("--offline-mode", action="store_true", help="Disallow network downloads")
    p.add_argument("--tool-manifest", action="store_true", help="Print ForgeTool v1.0 JSON manifest and exit")
    p.add_argument("--tool-execute", action="store_true", help="Execute in non-interactive toolkit plugin mode")
    return p


def run_standard_cli(
    spec: ToolSpec,
    description: str,
    executor: Callable[[dict[str, Any], argparse.Namespace], dict[str, Any]],
    argv: list[str] | None = None,
) -> int:
    parser = build_standard_parser(spec, description)
    args = parser.parse_args(argv)
    if args.tool_manifest:
        print(json.dumps(spec.to_manifest(), indent=2))
        return 0
    params: dict[str, Any] = {}
    if args.params_file:
        p = Path(args.params_file)
        if p.is_file():
            params.update(json.loads(p.read_text(encoding="utf-8")))
    for item in args.overrides:
        if "=" in item:
            k, v = item.split("=", 1)
            params[k.strip()] = v.strip()
    result = executor(params, args)
    if args.as_json or args.tool_execute:
        print(json.dumps(result, indent=2))
    else:
        print(result.get("message", f"[OK] {spec.tool_id} completed"))
    return int(result.get("exit_code", 0))
