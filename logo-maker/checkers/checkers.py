"""Deterministic logo checkers (stdlib only).

Checker structure adapted in concept from fatihaydost/brand-identity-skill (MIT);
see ../THIRD_PARTY_NOTICES.md. Implementation written for this package.
"""

import re
import xml.etree.ElementTree as ET

RENDER_SIZES = [16, 32, 48, 180, 192, 512, 1024]


def parse_hex(color):
    c = color.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", c):
        raise ValueError(f"invalid hex colour: {color!r}")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


def _linear(channel):
    s = channel / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb):
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_hex, bg_hex):
    """WCAG contrast ratio, no rounding (4.499 fails 4.5)."""
    l1 = relative_luminance(parse_hex(fg_hex))
    l2 = relative_luminance(parse_hex(bg_hex))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def meets_contrast(fg_hex, bg_hex, minimum):
    return contrast_ratio(fg_hex, bg_hex) >= minimum


# Machado et al. (2009) severity-1.0 simulation matrices (commonly published values).
_CVD_MATRICES = {
    "protanopia": ((0.567, 0.433, 0.0), (0.558, 0.442, 0.0), (0.0, 0.242, 0.758)),
    "deuteranopia": ((0.625, 0.375, 0.0), (0.7, 0.3, 0.0), (0.0, 0.3, 0.7)),
    "tritanopia": ((0.95, 0.05, 0.0), (0.0, 0.433, 0.567), (0.0, 0.475, 0.525)),
}


def simulate_cvd(hex_color, kind):
    """Approximate CVD simulation. Stub-grade: for screening only, not proof.
    Anomalous trichromacy and individual variation are not modelled."""
    if kind not in _CVD_MATRICES:
        raise ValueError(f"unknown CVD kind: {kind!r}")
    rgb = parse_hex(hex_color)
    out = []
    for row in _CVD_MATRICES[kind]:
        v = sum(row[i] * rgb[i] for i in range(3))
        out.append(max(0, min(255, round(v))))
    return "#{:02x}{:02x}{:02x}".format(*out)


def greyscale(hex_color):
    r, g, b = parse_hex(hex_color)
    y = round(0.2126 * r + 0.7152 * g + 0.0722 * b)
    return f"#{y:02x}{y:02x}{y:02x}"


def audit_svg(svg_text):
    """Node count, viewBox, raster-embedding and colour-count audit."""
    root = ET.fromstring(svg_text)
    nodes = list(root.iter())
    tags = [n.tag.rsplit("}", 1)[-1] for n in nodes]
    colours = set(re.findall(r"#[0-9a-fA-F]{6}\b", svg_text))
    return {
        "node_count": len(nodes),
        "view_box": root.get("viewBox"),
        "has_raster_image": "image" in tags,
        "path_count": tags.count("path"),
        "distinct_hex_colours": len(colours),
        "warnings": (
            (
                ["embedded raster image: not a clean vector master"]
                if "image" in tags
                else []
            )
            + (["missing viewBox"] if not root.get("viewBox") else [])
            + (["node soup: likely auto-traced"] if len(nodes) > 500 else [])
        ),
    }
