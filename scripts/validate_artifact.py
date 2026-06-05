#!/usr/bin/env python3
"""Validate a visual-guide SVG and, by default, its PNG preview."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import check_svg  # noqa: E402
import render_svg_png  # noqa: E402


def print_svg_result(svg: Path, errors: list[str], warnings: list[str]) -> None:
    for warning in warnings:
        print(f"WARN: {warning}", file=sys.stderr)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if not errors:
        print(f"OK: {svg}")


def validate_artifact(
    svg: Path,
    *,
    png: Path | None = None,
    scale: float = 2.0,
    renderer: str = "auto",
    timeout: int = render_svg_png.DEFAULT_TIMEOUT_SECONDS,
    render: bool = True,
) -> int:
    errors, warnings = check_svg.check_svg(svg)
    print_svg_result(svg, errors, warnings)
    if errors:
        return 1

    if not render:
        return 0

    output = png or svg.with_suffix(".png")
    try:
        width, height, renderer_name = render_svg_png.render_svg_to_png(
            svg,
            output,
            scale=scale,
            renderer_name=renderer,
            timeout=timeout,
        )
        render_svg_png.validate_png(output, width, height)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: {output} ({width}x{height}, renderer={renderer_name}, scale={scale:g})")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a lark-doc-visual-guide SVG artifact and PNG preview."
    )
    parser.add_argument("svg", type=Path, help="SVG artifact to validate.")
    parser.add_argument("--png", type=Path, help="PNG output path. Defaults to <svg-stem>.png.")
    parser.add_argument("--scale", type=float, default=2.0, help="PNG output scale. Default: 2.")
    parser.add_argument(
        "--renderer",
        choices=("auto", "resvg", "rsvg-convert", "inkscape", "chrome"),
        default="auto",
        help="Renderer to use for PNG generation.",
    )
    parser.add_argument("--timeout", type=int, default=render_svg_png.DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument(
        "--static-only",
        action="store_true",
        help="Run SVG static checks only; do not render or validate PNG output.",
    )
    args = parser.parse_args(argv[1:])

    return validate_artifact(
        args.svg,
        png=args.png,
        scale=args.scale,
        renderer=args.renderer,
        timeout=args.timeout,
        render=not args.static_only,
    )


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
