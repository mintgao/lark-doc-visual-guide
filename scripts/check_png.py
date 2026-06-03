#!/usr/bin/env python3
"""Validate PNG previews generated for visual-guide artifacts."""

from __future__ import annotations

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path
from typing import Any


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png(path: Path) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("File is not a PNG.")

    offset = len(PNG_SIGNATURE)
    width = height = 0
    bit_depth = color_type = interlace = None
    idat = bytearray()

    while offset + 8 <= len(data):
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        kind = data[offset + 4:offset + 8]
        chunk = data[offset + 8:offset + 8 + length]
        offset += 12 + length

        if kind == b"IHDR":
            width, height, bit_depth, color_type, _compression, _filter, interlace = struct.unpack(
                ">IIBBBBB", chunk
            )
        elif kind == b"IDAT":
            idat.extend(chunk)
        elif kind == b"IEND":
            break

    if not width or not height:
        raise ValueError("PNG is missing a valid IHDR chunk.")
    if bit_depth != 8 or color_type not in {2, 6} or interlace != 0:
        raise ValueError("PNG checker supports only non-interlaced 8-bit RGB/RGBA PNGs.")

    channels = 3 if color_type == 2 else 4
    stride = width * channels
    raw = zlib.decompress(bytes(idat))
    rows: list[bytearray] = []
    cursor = 0
    previous = bytearray(stride)

    for _y in range(height):
        filter_type = raw[cursor]
        cursor += 1
        scanline = bytearray(raw[cursor:cursor + stride])
        cursor += stride
        recon = unfilter_scanline(scanline, previous, filter_type, channels)
        rows.append(recon)
        previous = recon

    pixels: list[tuple[int, int, int, int]] = []
    for row in rows:
        for x in range(width):
            start = x * channels
            if channels == 3:
                pixels.append((row[start], row[start + 1], row[start + 2], 255))
            else:
                pixels.append((row[start], row[start + 1], row[start + 2], row[start + 3]))
    return width, height, pixels


def unfilter_scanline(
    scanline: bytearray,
    previous: bytearray,
    filter_type: int,
    bytes_per_pixel: int,
) -> bytearray:
    recon = bytearray(len(scanline))
    for i, value in enumerate(scanline):
        left = recon[i - bytes_per_pixel] if i >= bytes_per_pixel else 0
        up = previous[i]
        up_left = previous[i - bytes_per_pixel] if i >= bytes_per_pixel else 0

        if filter_type == 0:
            recon[i] = value
        elif filter_type == 1:
            recon[i] = (value + left) & 0xFF
        elif filter_type == 2:
            recon[i] = (value + up) & 0xFF
        elif filter_type == 3:
            recon[i] = (value + ((left + up) // 2)) & 0xFF
        elif filter_type == 4:
            recon[i] = (value + paeth(left, up, up_left)) & 0xFF
        else:
            raise ValueError(f"Unsupported PNG filter type: {filter_type}")
    return recon


def paeth(left: int, up: int, up_left: int) -> int:
    p = left + up - up_left
    pa = abs(p - left)
    pb = abs(p - up)
    pc = abs(p - up_left)
    if pa <= pb and pa <= pc:
        return left
    if pb <= pc:
        return up
    return up_left


def pixel_distance(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) + abs(a[3] - b[3])


def check_png(
    path: Path,
    *,
    expected_width: int | None = None,
    expected_height: int | None = None,
    min_non_background_ratio: float = 0.01,
    edge_margin: int = 2,
) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {"path": str(path)}

    try:
        width, height, pixels = read_png(path)
    except (OSError, ValueError, zlib.error) as exc:
        return [f"Cannot read PNG: {exc}"], warnings, info

    info.update({"width": width, "height": height, "file_size": path.stat().st_size})
    if expected_width is not None and expected_height is not None:
        if width != expected_width or height != expected_height:
            errors.append(
                f"Expected PNG dimensions {expected_width}x{expected_height}, got {width}x{height}."
            )

    background = pixels[0]
    content_positions = [
        (index % width, index // width)
        for index, pixel in enumerate(pixels)
        if pixel_distance(pixel, background) > 12
    ]
    non_background_ratio = len(content_positions) / len(pixels)
    info["non_background_ratio"] = non_background_ratio

    if non_background_ratio < min_non_background_ratio:
        errors.append(
            f"PNG non-background content ratio {non_background_ratio:.4f} is below {min_non_background_ratio:.4f}."
        )

    if content_positions:
        xs = [x for x, _y in content_positions]
        ys = [y for _x, y in content_positions]
        bbox = {
            "left": min(xs),
            "top": min(ys),
            "right": max(xs),
            "bottom": max(ys),
        }
        info["content_bbox"] = bbox
        if (
            bbox["left"] <= edge_margin
            or bbox["top"] <= edge_margin
            or bbox["right"] >= width - 1 - edge_margin
            or bbox["bottom"] >= height - 1 - edge_margin
        ):
            warnings.append("Visible content is close to the PNG edge; inspect for clipping.")

    return errors, warnings, info


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate a visual-guide PNG preview.")
    parser.add_argument("png", type=Path)
    parser.add_argument("--expected-width", type=int)
    parser.add_argument("--expected-height", type=int)
    parser.add_argument("--min-non-background-ratio", type=float, default=0.01)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv[1:])

    errors, warnings, info = check_png(
        args.png,
        expected_width=args.expected_width,
        expected_height=args.expected_height,
        min_non_background_ratio=args.min_non_background_ratio,
    )
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "info": info}, indent=2))
    else:
        for warning in warnings:
            print(f"WARN: {warning}")
        for error in errors:
            print(f"ERROR: {error}")
        if not errors:
            print(f"OK: {args.png} ({info['width']}x{info['height']})")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
