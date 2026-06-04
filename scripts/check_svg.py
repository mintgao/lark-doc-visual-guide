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
PROVENANCE_RE = re.compile(r"(来源|source|provenance|只读|read[- ]?only)", re.IGNORECASE)
NUMERIC_METRIC_RE = re.compile(
    r"(?:[+\-]?\d+(?:\.\d+)?\s*(?:%|pp)|\b\d+(?:\.\d+)?\s*(?:亿|万|天|days?|users?)\b)",
    re.IGNORECASE,
)
DECISION_METRIC_SIGNAL_RE = re.compile(
    r"(显著|不显著|p[-\s]?value|p\s*值|meet|below|目标|阈值|门槛|推全|收益|风险|block|上线)",
    re.IGNORECASE,
)
DECISION_METRIC_CONTEXT_RE = re.compile(
    r"(N\s*[=:：＝]\s*\d+|样本|样本量|口径|阈值|门槛|时间|日期|实验期|周期|窗口|"
    r"CUPED|未复算|未下钻|显著性|p[-\s]?value|p\s*值|对照组|实验组|目标差|"
    r"Top\s*\d+|国家|地区|分组|sample|threshold|date|window|period|arm|geo|segment)",
    re.IGNORECASE,
)
ENGLISH_STRUCTURE_LABELS = {
    "so what": "这意味着什么 / 决策含义",
    "turning point": "转折点",
    "recommended reading path": "建议阅读路径",
    "reading path": "阅读路径",
    "source": "来源",
    "label note": "标签说明",
    "thesis": "核心判断",
}
ACRONYM_ALLOWLIST = {
    "AI",
    "API",
    "CSV",
    "DOC",
    "DOCX",
    "ID",
    "JSON",
    "OKR",
    "PDF",
    "PNG",
    "POI",
    "SQL",
    "SVG",
    "URL",
    "WIKI",
    "XML",
}
CARD_BOTTOM_TEXT_MARGIN = 18.0
PROVENANCE_CANVAS_BOTTOM_MARGIN = 36.0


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


def svg_dimensions(root: ET.Element) -> tuple[float | None, float | None]:
    width = parse_number(root.attrib.get("width"))
    height = parse_number(root.attrib.get("height"))
    if width and height:
        return width, height

    viewbox = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    if not viewbox:
        return None, None
    parts = re.split(r"[\s,]+", viewbox.strip())
    if len(parts) != 4:
        return None, None
    try:
        _, _, vb_width, vb_height = [float(part) for part in parts]
    except ValueError:
        return None, None
    if vb_width <= 0 or vb_height <= 0:
        return None, None
    return vb_width, vb_height


def text_content(element: ET.Element) -> str:
    return "".join(element.itertext()).strip()


def chinese_character_count(text: str) -> int:
    return sum(1 for char in text if "\u4e00" <= char <= "\u9fff")


def is_chinese_dominant(texts: list[str]) -> bool:
    joined = " ".join(texts)
    chinese_count = chinese_character_count(joined)
    latin_count = len(re.findall(r"[A-Za-z]", joined))
    return chinese_count >= 8 and chinese_count > latin_count * 0.6


def has_uncontextualized_decision_metric(text: str) -> bool:
    return bool(
        NUMERIC_METRIC_RE.search(text)
        and DECISION_METRIC_SIGNAL_RE.search(text)
        and not DECISION_METRIC_CONTEXT_RE.search(text)
    )


def extract_acronyms(text: str) -> list[str]:
    tokens = set(re.findall(r"\b[A-Z]{2,}(?:-[A-Z]+)?\b", text))
    tokens.update(re.findall(r"\b[A-Z](?:-[A-Z])+\b", text))
    return sorted(token for token in tokens if token not in ACRONYM_ALLOWLIST)


def has_acronym_explanation(token: str, text: str) -> bool:
    return bool(re.search(rf"{re.escape(token)}\s*(?:=|＝|:|：|\(|（)", text))


def numeric_attr(element: ET.Element, name: str) -> float | None:
    return parse_number(element.attrib.get(name))


def is_background_rect(
    rect: tuple[float, float, float, float],
    canvas_width: float | None,
    canvas_height: float | None,
) -> bool:
    if canvas_width is None or canvas_height is None:
        return False
    _x, _y, width, height = rect
    return width >= canvas_width * 0.9 and height >= canvas_height * 0.9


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
    all_text = []
    rects: list[tuple[float, float, float, float]] = []
    text_positions: list[tuple[float, float, str]] = []
    canvas_width, canvas_height = svg_dimensions(root)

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
        if name == "rect":
            x = numeric_attr(element, "x") or 0.0
            y = numeric_attr(element, "y") or 0.0
            width = numeric_attr(element, "width")
            height = numeric_attr(element, "height")
            if width and height:
                rects.append((x, y, width, height))
        if name == "text":
            content = text_content(element)
            if content:
                all_text.append(content)
                x = numeric_attr(element, "x")
                y = numeric_attr(element, "y")
                if x is not None and y is not None:
                    text_positions.append((x, y, content))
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

    if all_text and not PROVENANCE_RE.search(" ".join(all_text)):
        warnings.append(
            "No provenance/source text found; include source and read-only/local-generation status."
        )

    if all_text and is_chinese_dominant(all_text):
        lower_texts = [text.lower().strip() for text in all_text]
        found_labels = []
        for label, replacement in ENGLISH_STRUCTURE_LABELS.items():
            label_re = re.compile(rf"(^|[^a-z]){re.escape(label)}([^a-z]|$)", re.IGNORECASE)
            if any(label_re.search(text) for text in lower_texts):
                found_labels.append(f"{label!r} -> {replacement}")
        if found_labels:
            warnings.append(
                "English structure label found in Chinese-dominant guide; localize labels: "
                + "; ".join(found_labels)
                + "."
            )

    joined_text = " ".join(all_text)
    if all_text and has_uncontextualized_decision_metric(joined_text):
        warnings.append(
            "Possible decision metric without enough evidence context; include sample, scope, "
            "threshold, date window, experiment arm, significance caveat, or unread-source note."
        )

    if all_text and is_chinese_dominant(all_text):
        acronyms = extract_acronyms(joined_text)
        unexplained_acronyms = [
            token for token in acronyms if not has_acronym_explanation(token, joined_text)
        ]
        if len(unexplained_acronyms) >= 3:
            preview = ", ".join(unexplained_acronyms[:8])
            warnings.append(
                "Unexplained abbreviation cluster found in Chinese-dominant guide; "
                f"explain once or add a glossary: {preview}."
            )

    if canvas_height is not None:
        tight_provenance = [
            (content, canvas_height - y)
            for _x, y, content in text_positions
            if PROVENANCE_RE.search(content)
            and canvas_height - y < PROVENANCE_CANVAS_BOTTOM_MARGIN
        ]
        if tight_provenance:
            content, distance = min(tight_provenance, key=lambda item: item[1])
            snippet = content[:48] + ("..." if len(content) > 48 else "")
            warnings.append(
                "provenance text is close to the canvas bottom "
                f"({distance:g}px): {snippet!r}."
            )

    tight_card_text = False
    for x, y, _content in text_positions:
        for rect in rects:
            rect_x, rect_y, rect_width, rect_height = rect
            if is_background_rect(rect, canvas_width, canvas_height):
                continue
            rect_bottom = rect_y + rect_height
            if (
                rect_x <= x <= rect_x + rect_width
                and rect_y <= y <= rect_bottom
                and rect_bottom - y < CARD_BOTTOM_TEXT_MARGIN
            ):
                tight_card_text = True
                break
        if tight_card_text:
            break
    if tight_card_text:
        warnings.append(
            f"Text baseline is within {CARD_BOTTOM_TEXT_MARGIN:g}px of a card bottom; inspect for clipping."
        )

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
