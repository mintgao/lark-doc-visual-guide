#!/usr/bin/env python3
"""Check optional dependencies for lark-doc-visual-guide.

The skill works in degraded modes. This script helps an agent choose the best
mode without guessing from a failed Lark or rendering command.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from typing import Any


DEPENDENCIES = {
    "python3": {
        "command": ["python3", "--version"],
        "purpose": "Run bundled validation scripts such as check_svg.py.",
    },
    "lark-cli": {
        "command": ["lark-cli", "--version"],
        "purpose": "Read Feishu/Lark documents and coordinate Lark resources.",
    },
    "node": {
        "command": ["node", "-v"],
        "purpose": "Run JavaScript-based rendering or conversion tools.",
    },
    "npx": {
        "command": ["npx", "-v"],
        "purpose": "Run @larksuite/whiteboard-cli without bundling it.",
    },
    "resvg": {
        "command": ["resvg", "--version"],
        "purpose": "Preferred high-quality SVG to PNG renderer.",
    },
    "rsvg-convert": {
        "command": ["rsvg-convert", "--version"],
        "purpose": "High-quality SVG to PNG renderer from librsvg.",
    },
    "inkscape": {
        "command": ["inkscape", "--version"],
        "purpose": "Fallback SVG to PNG renderer.",
    },
    "chrome": {
        "command": ["chrome", "--version"],
        "purpose": "Bounded fallback renderer for SVG screenshots.",
    },
}


def run_version_command(command: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(
            command,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)
    return result.returncode, result.stdout.strip()


def inspect_dependency(
    name: str,
    *,
    which: Callable[[str], str | None],
    run_version: Callable[[list[str]], tuple[int, str]],
) -> dict[str, Any]:
    spec = DEPENDENCIES[name]
    path = find_chrome(which) if name == "chrome" else which(name)
    if not path:
        return {
            "available": False,
            "path": None,
            "version": None,
            "purpose": spec["purpose"],
        }

    command = [path, "--version"] if name == "chrome" else spec["command"]
    code, output = run_version(command)
    return {
        "available": code == 0,
        "path": path,
        "version": output if output else None,
        "purpose": spec["purpose"],
    }


def find_chrome(which: Callable[[str], str | None]) -> str | None:
    for name in ("google-chrome", "chrome", "chromium", "chromium-browser"):
        path = which(name)
        if path:
            return path
    if which is not shutil.which:
        return None
    for path in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ):
        if __import__("pathlib").Path(path).exists():
            return path
    return None


def choose_mode(dependencies: dict[str, dict[str, Any]]) -> str:
    has_python = dependencies["python3"]["available"]
    has_lark = dependencies["lark-cli"]["available"]
    has_node = dependencies["node"]["available"]
    has_npx = dependencies["npx"]["available"]

    if has_lark and has_node and has_npx and has_python:
        return "full"
    if has_lark and has_python:
        return "connected"
    if has_node and has_npx and has_python:
        return "enhanced"
    if has_python:
        return "basic"
    return "text-only"


def capability_map(dependencies: dict[str, dict[str, Any]]) -> dict[str, bool]:
    has_python = dependencies["python3"]["available"]
    has_lark = dependencies["lark-cli"]["available"]
    has_node = dependencies["node"]["available"]
    has_npx = dependencies["npx"]["available"]
    has_dedicated_png_renderer = any(
        dependencies[name]["available"]
        for name in ("resvg", "rsvg-convert", "inkscape")
    )
    has_png_renderer = has_dedicated_png_renderer or dependencies["chrome"]["available"]

    return {
        "read_lark_documents": has_lark,
        "inspect_lark_embeds": has_lark,
        "run_svg_static_checks": has_python,
        "render_png_preview": has_python and has_png_renderer,
        "render_high_quality_png": has_python and has_dedicated_png_renderer,
        "render_png_with_chrome_fallback": has_python and dependencies["chrome"]["available"],
        "run_whiteboard_cli_via_npx": has_node and has_npx,
        "produce_text_only_plan": True,
    }


def next_steps_for(mode: str, missing: list[str]) -> list[str]:
    steps: list[str] = []
    if "lark-cli" in missing:
        steps.append(
            "Install and configure lark-cli only if direct Feishu/Lark document reading is required."
        )
    if "node" in missing or "npx" in missing:
        steps.append(
            "Install Node.js with npx if whiteboard-cli rendering or conversion is required."
        )
    if all(name in missing for name in ("resvg", "rsvg-convert", "inkscape", "chrome")):
        steps.append(
            "Install resvg or librsvg (rsvg-convert) to produce required PNG previews."
        )
    elif all(name in missing for name in ("resvg", "rsvg-convert", "inkscape")):
        steps.append(
            "Chrome fallback is available, but install resvg or librsvg for faster and more reliable high-quality PNG rendering."
        )
    if "python3" in missing:
        steps.append(
            "Install Python 3 to run bundled static validation scripts."
        )
    if mode == "full":
        steps.append("Use full mode: read Lark sources, inspect embeds, and run local validation.")
    elif mode == "connected":
        steps.append("Use connected mode: read Lark sources, then rely on SVG static checks or available renderers.")
    elif mode == "enhanced":
        steps.append("Use enhanced mode: ask for exported text/Markdown, then use local rendering helpers.")
    elif mode == "basic":
        steps.append("Use basic mode: ask for source text/Markdown and run SVG static checks.")
    else:
        steps.append("Use text-only mode: produce the visual plan and state that local validation could not run.")
    return steps


def detect_environment(
    *,
    which: Callable[[str], str | None] = shutil.which,
    run_version: Callable[[list[str]], tuple[int, str]] = run_version_command,
) -> dict[str, Any]:
    dependencies = {
        name: inspect_dependency(name, which=which, run_version=run_version)
        for name in DEPENDENCIES
    }
    mode = choose_mode(dependencies)
    missing = [
        name for name, detail in dependencies.items()
        if not detail["available"]
    ]
    return {
        "mode": mode,
        "dependencies": dependencies,
        "capabilities": capability_map(dependencies),
        "missing": missing,
        "next_steps": next_steps_for(mode, missing),
    }


def format_json(report: dict[str, Any]) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)


def format_text(report: dict[str, Any]) -> str:
    lines = [f"Mode: {report['mode']}", "", "Dependencies:"]
    for name, detail in report["dependencies"].items():
        status = "found" if detail["available"] else "missing"
        version = f" ({detail['version']})" if detail.get("version") else ""
        lines.append(f"- {name}: {status}{version}")
    lines.append("")
    lines.append("Capabilities:")
    for name, enabled in report["capabilities"].items():
        lines.append(f"- {name}: {'yes' if enabled else 'no'}")
    lines.append("")
    lines.append("Next steps:")
    for step in report["next_steps"]:
        lines.append(f"- {step}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check lark-doc-visual-guide dependencies.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args(argv[1:])

    report = detect_environment()
    if args.json:
        print(format_json(report))
    else:
        print(format_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
