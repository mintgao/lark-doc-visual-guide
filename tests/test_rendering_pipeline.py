#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import struct
import tempfile
import unittest
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RENDER_SCRIPT = ROOT / "scripts" / "render_svg_png.py"
PNG_SCRIPT = ROOT / "scripts" / "check_png.py"
ENV_SCRIPT = ROOT / "scripts" / "check_environment.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def png_chunk(kind: bytes, data: bytes) -> bytes:
    import binascii

    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    )


def write_png(path: Path, width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> None:
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(pixels[y * width + x])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw)))
        + png_chunk(b"IEND", b"")
    )


class RenderSvgPngTests(unittest.TestCase):
    def test_svg_dimensions_accept_width_height_and_viewbox(self):
        module = load_module("render_svg_png", RENDER_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            width_height = Path(tmp) / "width-height.svg"
            width_height.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900"></svg>',
                encoding="utf-8",
            )
            viewbox = Path(tmp) / "viewbox.svg"
            viewbox.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 700"></svg>',
                encoding="utf-8",
            )

            self.assertEqual(module.read_svg_dimensions(width_height), (1600, 900))
            self.assertEqual(module.read_svg_dimensions(viewbox), (1200, 700))

    def test_renderer_selection_prefers_dedicated_svg_renderers_before_chrome(self):
        module = load_module("render_svg_png", RENDER_SCRIPT)

        def fake_which(name: str) -> str | None:
            return {
                "resvg": "/bin/resvg",
                "rsvg-convert": "/bin/rsvg-convert",
                "google-chrome": "/bin/google-chrome",
            }.get(name)

        selected = module.select_renderer("auto", which=fake_which, chrome_paths=[])

        self.assertEqual(selected.name, "resvg")

    def test_environment_reports_png_rendering_capability(self):
        module = load_module("check_environment", ENV_SCRIPT)

        def fake_which(name: str) -> str | None:
            return f"/bin/{name}" if name in {"python3", "lark-cli", "resvg"} else None

        def fake_version(command: list[str]) -> tuple[int, str]:
            return 0, "ok"

        report = module.detect_environment(which=fake_which, run_version=fake_version)

        self.assertTrue(report["capabilities"]["render_png_preview"])
        self.assertTrue(report["dependencies"]["resvg"]["available"])


class CheckPngTests(unittest.TestCase):
    def test_check_png_passes_for_non_blank_expected_size(self):
        module = load_module("check_png", PNG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "guide.png"
            pixels = [(255, 255, 255, 255)] * 16
            pixels[5] = (0, 0, 0, 255)
            write_png(png, 4, 4, pixels)

            errors, warnings, info = module.check_png(
                png,
                expected_width=4,
                expected_height=4,
                min_non_background_ratio=0.01,
            )

        self.assertEqual(errors, [])
        self.assertEqual(info["width"], 4)
        self.assertGreater(info["non_background_ratio"], 0)
        self.assertIsInstance(warnings, list)

    def test_check_png_fails_blank_or_wrong_size(self):
        module = load_module("check_png", PNG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "blank.png"
            write_png(png, 4, 4, [(255, 255, 255, 255)] * 16)

            errors, _warnings, _info = module.check_png(
                png,
                expected_width=5,
                expected_height=4,
                min_non_background_ratio=0.01,
            )

        self.assertTrue(any("Expected PNG dimensions" in error for error in errors))
        self.assertTrue(any("non-background" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
