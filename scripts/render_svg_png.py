#!/usr/bin/env python3
"""Render visual-guide SVG files to high-quality PNG previews.

Dedicated SVG renderers are preferred. Chrome is a bounded fallback and is
terminated as soon as the screenshot exists, because macOS headless Chrome can
leave helper processes running after writing the PNG.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable, NamedTuple


DEFAULT_TIMEOUT_SECONDS = 12
CHROME_NAMES = ("google-chrome", "chrome", "chromium", "chromium-browser")
MAC_CHROME_PATHS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)


class Renderer(NamedTuple):
    name: str
    executable: str


def parse_number(value: str | None) -> float | None:
    if not value:
        return None
    match = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", value)
    if not match:
        return None
    number = float(match.group(1))
    return number if number > 0 else None


def read_svg_dimensions(path: Path) -> tuple[int, int]:
    root = ET.parse(path).getroot()
    width = parse_number(root.attrib.get("width"))
    height = parse_number(root.attrib.get("height"))
    if width and height:
        return round(width), round(height)

    viewbox = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    if viewbox:
        parts = re.split(r"[\s,]+", viewbox.strip())
        if len(parts) == 4:
            try:
                _x, _y, vb_width, vb_height = [float(part) for part in parts]
            except ValueError:
                pass
            else:
                if vb_width > 0 and vb_height > 0:
                    return round(vb_width), round(vb_height)

    raise ValueError("SVG must define positive width/height or a valid viewBox.")


def find_chrome(
    *,
    which: Callable[[str], str | None] = shutil.which,
    chrome_paths: list[str] | tuple[str, ...] | None = None,
) -> str | None:
    env_path = os.environ.get("CHROME_PATH")
    if env_path and Path(env_path).exists():
        return env_path

    for name in CHROME_NAMES:
        path = which(name)
        if path:
            return path

    for path in chrome_paths if chrome_paths is not None else MAC_CHROME_PATHS:
        if Path(path).exists():
            return path
    return None


def select_renderer(
    requested: str,
    *,
    which: Callable[[str], str | None] = shutil.which,
    chrome_paths: list[str] | tuple[str, ...] | None = None,
) -> Renderer:
    if requested != "auto":
        if requested == "chrome":
            chrome = find_chrome(which=which, chrome_paths=chrome_paths)
            if chrome:
                return Renderer("chrome", chrome)
            raise RuntimeError("Chrome renderer requested but no Chrome executable was found.")
        path = which(requested)
        if path:
            return Renderer(requested, path)
        raise RuntimeError(f"Renderer requested but not found: {requested}")

    for name in ("resvg", "rsvg-convert", "inkscape"):
        path = which(name)
        if path:
            return Renderer(name, path)

    chrome = find_chrome(which=which, chrome_paths=chrome_paths)
    if chrome:
        return Renderer("chrome", chrome)

    raise RuntimeError("No PNG renderer found. Install resvg or librsvg (rsvg-convert).")


def build_command(
    renderer: Renderer,
    *,
    svg: Path,
    png: Path,
    width: int,
    height: int,
    user_data_dir: Path | None = None,
) -> list[str]:
    if renderer.name == "resvg":
        return [
            renderer.executable,
            "--width",
            str(width),
            "--height",
            str(height),
            str(svg),
            str(png),
        ]
    if renderer.name == "rsvg-convert":
        return [
            renderer.executable,
            "-w",
            str(width),
            "-h",
            str(height),
            "-o",
            str(png),
            str(svg),
        ]
    if renderer.name == "inkscape":
        return [
            renderer.executable,
            str(svg),
            "--export-type=png",
            f"--export-filename={png}",
            f"--export-width={width}",
            f"--export-height={height}",
        ]
    if renderer.name == "chrome":
        if user_data_dir is None:
            raise ValueError("Chrome rendering requires a user-data-dir.")
        return [
            renderer.executable,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-default-apps",
            "--disable-extensions",
            "--disable-crash-reporter",
            "--no-first-run",
            f"--user-data-dir={user_data_dir}",
            f"--screenshot={png}",
            f"--window-size={width},{height}",
            svg.resolve().as_uri(),
        ]
    raise ValueError(f"Unsupported renderer: {renderer.name}")


def stop_process_group(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=1)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=1)


def run_command(command: list[str], *, timeout: int, output: Path, chrome: bool) -> None:
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        if chrome:
            deadline = time.monotonic() + timeout
            last_size = -1
            stable_count = 0
            while time.monotonic() < deadline:
                if output.exists():
                    size = output.stat().st_size
                    if size > 0 and size == last_size:
                        stable_count += 1
                    else:
                        stable_count = 0
                    last_size = size
                    if stable_count >= 2:
                        return
                if process.poll() is not None:
                    break
                time.sleep(0.25)
            stdout, stderr = process.communicate(timeout=1) if process.poll() is not None else ("", "")
        else:
            stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"Renderer timed out after {timeout}s: {' '.join(command[:2])}") from exc
    finally:
        stop_process_group(process)

    if process.returncode not in (0, None):
        detail = "\n".join(part for part in (stdout, stderr) if part).strip()
        raise RuntimeError(f"Renderer failed with exit code {process.returncode}: {detail}")
    if not output.exists() or output.stat().st_size == 0:
        raise RuntimeError("Renderer completed but did not produce a PNG.")


def render_svg_to_png(
    svg: Path,
    png: Path,
    *,
    scale: float = 2.0,
    renderer_name: str = "auto",
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> tuple[int, int, str]:
    svg_width, svg_height = read_svg_dimensions(svg)
    output_width = round(svg_width * scale)
    output_height = round(svg_height * scale)
    renderer = select_renderer(renderer_name)
    png.parent.mkdir(parents=True, exist_ok=True)
    if png.exists():
        png.unlink()

    with tempfile.TemporaryDirectory(prefix="lark-doc-guide-chrome-") as tmp:
        command = build_command(
            renderer,
            svg=svg,
            png=png,
            width=output_width,
            height=output_height,
            user_data_dir=Path(tmp),
        )
        run_command(command, timeout=timeout, output=png, chrome=renderer.name == "chrome")
    return output_width, output_height, renderer.name


def validate_png(path: Path, expected_width: int, expected_height: int) -> None:
    import check_png

    errors, warnings, _info = check_png.check_png(
        path,
        expected_width=expected_width,
        expected_height=expected_height,
        min_non_background_ratio=0.005,
    )
    for warning in warnings:
        print(f"WARN: {warning}", file=sys.stderr)
    if errors:
        raise RuntimeError("; ".join(errors))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Render a visual-guide SVG to PNG.")
    parser.add_argument("svg", type=Path)
    parser.add_argument("--out", type=Path, help="PNG output path. Defaults to <svg-stem>.png.")
    parser.add_argument("--scale", type=float, default=2.0, help="Output scale multiplier. Default: 2.")
    parser.add_argument(
        "--renderer",
        choices=("auto", "resvg", "rsvg-convert", "inkscape", "chrome"),
        default="auto",
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument("--skip-png-check", action="store_true")
    args = parser.parse_args(argv[1:])

    output = args.out or args.svg.with_suffix(".png")
    try:
        width, height, renderer = render_svg_to_png(
            args.svg,
            output,
            scale=args.scale,
            renderer_name=args.renderer,
            timeout=args.timeout,
        )
        if not args.skip_png_check:
            validate_png(output, width, height)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: {output} ({width}x{height}, renderer={renderer}, scale={args.scale:g})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
