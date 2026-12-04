#!/usr/bin/env python3
"""Validate UI source colors against the Duck Sovereign Canon."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED = {
    "#070707",
    "#151515",
    "#242424",
    "#3A3A3A",
    "#3A3100",
    "#A6A6A6",
    "#E5E5E5",
    "#FFFFFF",
    "#FFD400",
    "#FFE45C",
    "#2EAD68",
    "#C43A45",
    "#D64C57",
    "#FF6B72",
    "#6CA8FF",
    "#F4F8FD",
    "#EAF1FA",
    "#122C45",
    "#314B66",
    "#4D6177",
    "#004E98",
    "#1A5FDB",
    "#B5122D",
    "#9C1026",
    "#CAD8E8",
    "#D9E8FF",
    "#003366",
    "#71849A",
    "#071A2D",
    "#0F2A45",
    "#173A5E",
    "#E8EDF2",
    "#D0DCE8",
    "#B3C4D6",
    "#70A5FF",
    "#8AB6FF",
    "#061A30",
    "#FF7B86",
    "#FF9AA2",
    "#2B0610",
    "#31516F",
    "#244F82",
    "#8096AC",
}
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
RGB = re.compile(r"\bRGB\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", re.IGNORECASE)

AAA_TEXT_PAIRS = (
    ("#FFFFFF", "#070707"),
    ("#FFFFFF", "#151515"),
    ("#A6A6A6", "#070707"),
    ("#070707", "#FFD400"),
    ("#070707", "#FFE45C"),
    ("#FFFFFF", "#3A3100"),
    ("#122C45", "#F4F8FD"),
    ("#314B66", "#F4F8FD"),
    ("#004E98", "#FFFFFF"),
    ("#E8EDF2", "#071A2D"),
    ("#D0DCE8", "#0F2A45"),
    ("#B3C4D6", "#071A2D"),
    ("#70A5FF", "#071A2D"),
)


def rgb_hex(red: str, green: str, blue: str) -> str:
    values = tuple(int(item) for item in (red, green, blue))
    if any(item < 0 or item > 255 for item in values):
        raise ValueError(f"RGB component outside 0..255: {values}")
    return "#" + "".join(f"{item:02X}" for item in values)


def luminance(color: str) -> float:
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    first, second = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def inspect(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    found = [value.upper() for value in HEX.findall(source)]
    for match in RGB.finditer(source):
        found.append(rgb_hex(*match.groups()))
    if not found:
        raise ValueError(f"{path}: no explicit UI color declarations found")
    invalid = sorted(set(found) - ALLOWED)
    if invalid:
        raise ValueError(f"{path}: non-canonical UI colors: {', '.join(invalid)}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="UI theme source files to inspect")
    args = parser.parse_args()

    try:
        for path in args.files:
            colors = inspect(path)
            print(f"OK {path}: {len(colors)} canonical color declarations")
        for foreground, background in AAA_TEXT_PAIRS:
            ratio = contrast_ratio(foreground, background)
            if ratio < 7.0:
                raise ValueError(
                    f"required AAA text pair failed: {foreground} on {background} = {ratio:.2f}:1"
                )
        print("OK canonical ordinary-text pairs satisfy WCAG AAA (7:1)")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
