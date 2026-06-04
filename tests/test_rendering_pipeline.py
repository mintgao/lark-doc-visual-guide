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
SVG_SCRIPT = ROOT / "scripts" / "check_svg.py"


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


class CheckSvgTests(unittest.TestCase):
    def test_check_svg_warns_when_provenance_is_missing(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "no-provenance.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="400" height="220" viewBox="0 0 400 220">
  <rect x="0" y="0" width="400" height="220" fill="#fff"/>
  <text x="24" y="48">Decision guide</text>
  <rect x="24" y="80" width="160" height="80" fill="#eef"/>
  <text x="40" y="124">Evidence changes the call.</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("provenance" in warning for warning in warnings))

    def test_check_svg_warns_when_text_is_too_close_to_card_bottom(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "tight-card.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="400" height="220" viewBox="0 0 400 220">
  <rect x="0" y="0" width="400" height="220" fill="#fff"/>
  <text x="24" y="42">Decision guide</text>
  <rect x="24" y="70" width="220" height="90" fill="#eef"/>
  <text x="40" y="154">This line sits on the card edge.</text>
  <text x="24" y="200">来源：只读生成，本地 SVG/PNG。</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("card bottom" in warning for warning in warnings))

    def test_check_svg_warns_for_english_structure_labels_in_chinese_guide(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "mixed-labels.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="520" height="300" viewBox="0 0 520 300">
  <rect x="0" y="0" width="520" height="300" fill="#fff"/>
  <text x="32" y="44">中文业务文档一图看懂</text>
  <rect x="32" y="80" width="220" height="80" fill="#eef"/>
  <text x="48" y="120">So what</text>
  <text x="48" y="148">下一步先确认指标口径。</text>
  <text x="32" y="250">来源：飞书 Docx；只读生成。</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("English structure label" in warning for warning in warnings))

    def test_check_svg_warns_when_provenance_is_too_close_to_canvas_bottom(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "tight-provenance.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="520" height="300" viewBox="0 0 520 300">
  <rect x="0" y="0" width="520" height="300" fill="#fff"/>
  <text x="32" y="44">Decision guide</text>
  <rect x="32" y="80" width="220" height="80" fill="#eef"/>
  <text x="48" y="120">Evidence changes the call.</text>
  <text x="32" y="292">Source: read-only local generation.</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("provenance text is close to the canvas bottom" in warning for warning in warnings))

    def test_check_svg_warns_when_decision_metric_lacks_evidence_context(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "metric-without-context.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">
  <rect x="0" y="0" width="640" height="360" fill="#fff"/>
  <text x="32" y="48">实验结论一图看懂</text>
  <rect x="32" y="88" width="260" height="120" fill="#eef"/>
  <text x="56" y="130">v2 有效访问 +6.90%，显著提升</text>
  <text x="56" y="166">建议优先推全</text>
  <text x="32" y="320">来源：飞书 Docx；只读生成。</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("decision metric" in warning for warning in warnings))

    def test_check_svg_warns_when_chinese_guide_has_unexplained_abbreviations(self):
        module = load_module("check_svg", SVG_SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "unexplained-abbreviations.svg"
            svg.write_text(
                """<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360">
  <rect x="0" y="0" width="720" height="360" fill="#fff"/>
  <text x="32" y="48">周会判断一图看懂</text>
  <rect x="32" y="88" width="360" height="130" fill="#eef"/>
  <text x="56" y="128">US / ROW / ADSO / USTS 口径未统一</text>
  <text x="56" y="164">LT 和 Q-P RAG 仍影响上线判断</text>
  <text x="32" y="320">来源：飞书 Wiki；只读生成。</text>
</svg>""",
                encoding="utf-8",
            )

            errors, warnings = module.check_svg(svg)

        self.assertEqual(errors, [])
        self.assertTrue(any("abbreviation" in warning for warning in warnings))


if __name__ == "__main__":
    unittest.main()
