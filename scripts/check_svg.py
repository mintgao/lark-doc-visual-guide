#!/usr/bin/env python3
"""Static checks for SVG visual-guide artifacts.

This intentionally catches only deterministic issues. It does not replace
rendering a PNG or visually inspecting the output.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


UNSUPPORTED_ELEMENTS = {
    "clipPath",
    "filter",
    "mask",
    "pattern",
    "radialGradient",
}
UNSUPPORTED_ATTRIBUTES = {"clip-path", "filter", "mask"}
VISIBLE_ELEMENTS = {
    "circle",
    "ellipse",
    "image",
    "line",
    "path",
    "polygon",
    "polyline",
    "rect",
    "text",
}


def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def parse_number(value: str | None) -> float | None:
    if not value:
        return None
    match = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", value)
    if not match:
        return None
    number = float(match.group(1))
    return number if number > 0 else None


def has_valid_dimensions(root: ET.Element) -> bool:
    width = parse_number(root.attrib.get("width"))
    height = parse_number(root.attrib.get("height"))
    if width and height:
        return True

    viewbox = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    if not viewbox:
        return False
    parts = re.split(r"[\s,]+", viewbox.strip())
    if len(parts) != 4:
        return False
    try:
        _, _, vb_width, vb_height = [float(part) for part in parts]
    except ValueError:
        return False
    return vb_width > 0 and vb_height > 0


def text_content(element: ET.Element) -> str:
    return "".join(element.itertext()).strip()


def check_svg(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [f"XML parse error: {exc}"], warnings
    except OSError as exc:
        return [f"Cannot read SVG: {exc}"], warnings

    if local_name(root.tag) != "svg":
        errors.append("Root element must be <svg>.")

    if not has_valid_dimensions(root):
        errors.append("SVG must define positive width/height or a valid viewBox.")

    visible_count = 0
    text_nodes = 0
    unsupported_elements: set[str] = set()
    unsupported_attributes: set[str] = set()

    for element in root.iter():
        name = local_name(element.tag)
        if name in UNSUPPORTED_ELEMENTS:
            unsupported_elements.add(name)
        for attr in element.attrib:
            attr_name = local_name(attr)
            if attr_name in UNSUPPORTED_ATTRIBUTES:
                unsupported_attributes.add(attr_name)

        if name not in VISIBLE_ELEMENTS:
            continue
        if name == "text":
            if text_content(element):
                text_nodes += 1
                visible_count += 1
            continue
        visible_count += 1

    if text_nodes == 0:
        errors.append("SVG must contain at least one non-empty <text> element.")

    if visible_count < 3:
        errors.append("SVG must contain at least three visible drawing/text elements.")

    if unsupported_elements:
        joined = ", ".join(f"<{name}>" for name in sorted(unsupported_elements))
        warnings.append(f"Unsupported SVG elements found: {joined}.")
        errors.append("Remove unsupported SVG elements before using this as a Lark visual guide.")

    if unsupported_attributes:
        joined = ", ".join(sorted(unsupported_attributes))
        warnings.append(f"Unsupported SVG attributes found: {joined}.")
        errors.append("Remove unsupported SVG attributes before using this as a Lark visual guide.")

    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: check_svg.py <path-to-svg>", file=sys.stderr)
        return 2

    path = Path(argv[1])
    errors, warnings = check_svg(path)
    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        return 1
    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
