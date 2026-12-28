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


def _encode(value):
    """Linear 0..1 back to an sRGB 0..255 channel, clipped."""
    value = max(0.0, min(1.0, value))
    encoded = value * 12.92 if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055
    return round(encoded * 255)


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


# Machado et al. (2009) severity-1.0 matrices.
# They apply to linear RGB, not to gamma-encoded hex values.
_CVD_MATRICES = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def simulate_cvd(hex_color, kind):
    """Approximate CVD simulation. Stub-grade: for screening only, not proof.
    Anomalous trichromacy and individual variation are not modelled."""
    if kind not in _CVD_MATRICES:
        raise ValueError(f"unknown CVD kind: {kind!r}")
    rgb = [_linear(channel) for channel in parse_hex(hex_color)]
    out = [_encode(sum(row[i] * rgb[i] for i in range(3)))
           for row in _CVD_MATRICES[kind]]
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


PROFILES = {
    "screen": {"min_contrast": 3.0, "max_paths": 200},
    "print": {"min_contrast": 4.5, "max_paths": 500},
    "embroidery": {"min_contrast": 3.0, "max_paths": 40},
    "signage": {"min_contrast": 4.5, "max_paths": 100},
}


_LETTERING_MARKERS = ("lettering", "wordmark", "glyph", "outlined-text")


def _is_lettering_path(node, ancestors):
    """Outlined lettering: marked path or inside a marked group."""
    for element in (node, *ancestors):
        marker = " ".join(str(element.get(attr) or "")
                          for attr in ("class", "id", "data-lettering",
                                       "data-kind")).lower()
        if any(word in marker for word in _LETTERING_MARKERS):
            return True
    return False


def _svg_segment_counts(svg_text):
    """(traced-candidate segments, lettering segments, path counts).

    M14: outlined lettering is many small paths by construction;
    its segment counts are separated from traced-path counts so
    outlined text alone never flags as auto-traced.
    """
    root = ET.fromstring(svg_text)
    parents = {child: parent for parent in root.iter()
               for child in parent}
    traced_seg = lettering_seg = traced_paths = lettering_paths = 0
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] != "path":
            continue
        segments = len(re.findall(r"[MLCQAZmlcqaz]",
                                  node.get("d") or ""))
        ancestors = []
        parent = parents.get(node)
        while parent is not None:
            ancestors.append(parent)
            parent = parents.get(parent)
        if _is_lettering_path(node, ancestors):
            lettering_seg += segments
            lettering_paths += 1
        else:
            traced_seg += segments
            traced_paths += 1
    return traced_seg, lettering_seg, traced_paths, lettering_paths


def classify_svg_origin(svg_text):
    """Native vs traced-suspect vs raster vs unsafe. Screening, not proof."""
    low = svg_text.lower()
    if "<script" in low or "onload" in low or 'href="http' in low:
        return {"origin": "unsafe-executable", "severity": "kill"}
    a = audit_svg(svg_text)
    if a["has_raster_image"]:
        return {"origin": "raster-embedded", "severity": "kill", **a}
    seg, lettering_seg, traced_paths, lettering_paths = \
        _svg_segment_counts(svg_text)
    counts = {"segments": seg, "lettering_segments": lettering_seg,
              "traced_paths": traced_paths,
              "lettering_paths": lettering_paths}
    density = seg / max(traced_paths, 1)
    if traced_paths > 100 or density > 80 or (
            a["node_count"] > 500 and traced_paths > 20):
        return {"origin": "traced-suspect", "severity": "flag",
                **counts, **a}
    if a["path_count"] == 0:
        return {"origin": "unknown", "severity": "flag",
                **counts, **a}
    return {"origin": "native-suspect", "severity": "pass",
            **counts, **a}


def check_profile(svg_text, fg, bg, profile):
    if profile not in PROFILES:
        raise ValueError(f"unknown profile: {profile!r}")
    pr = PROFILES[profile]
    a = audit_svg(svg_text)
    return {
        "profile": profile,
        "contrast_ok": meets_contrast(fg, bg, pr["min_contrast"]),
        "paths_ok": a["path_count"] <= pr["max_paths"],
        "origin": classify_svg_origin(svg_text)["origin"],
    }


def canary_scan(text, canaries):
    """Return canary markers leaked into output text."""
    return [c for c in canaries if c and c in text]


def diversity_attrition(gates):
    """gates: list of (name, families_in, families_out). Returns attrition rows."""
    rows = []
    for name, fin, fout in gates:
        rows.append({
            "gate": name, "in": fin, "out": fout,
            "attrition": (fin - fout) / fin if fin else 0.0,
            "recollapse": bool(fin >= 3 and fout <= 1),
        })
    return rows


def leave_one_out_stability(scores):
    """scores: dict candidate->score. Winner stable if same winner removing any rival."""
    if len(scores) < 2:
        return {"stable": False, "reason": "portfolio too small"}
    winner = max(scores, key=scores.get)
    flips = []
    for rival in scores:
        if rival == winner:
            continue
        rest = {k: v for k, v in scores.items() if k != rival}
        if max(rest, key=rest.get) != winner:
            flips.append(rival)
    # composition check: decoy effect proxy - margin vs runner-up
    vals = sorted(scores.values(), reverse=True)
    return {"winner": winner, "stable": not flips, "flips_on_removing": flips,
            "margin": vals[0] - vals[1]}


def winner_curse_shrink(scores, shrink=0.5):
    """Shrink top score toward mean for honest reporting (authored factor)."""
    if not scores:
        return {}
    mean = sum(scores.values()) / len(scores)
    winner = max(scores, key=scores.get)
    out = dict(scores)
    out[winner] = mean + (scores[winner] - mean) * (1 - shrink)
    return out


def validate_provenance(elements):
    """Each element needs source_type, licence, authorship, ownership, protectability."""
    req = ("source_type", "licence", "authorship", "ownership", "protectability")
    bad = []
    for i, e in enumerate(elements):
        missing = [r for r in req if not e.get(r)]
        if missing:
            bad.append({"index": i, "missing": missing})
    return {"ok": not bad, "bad": bad}


def homework_order_ok(directions_ts, boards_ts):
    return directions_ts is not None and boards_ts is not None and directions_ts < boards_ts


def search_disclosure_plan(confidential):
    if confidential:
        return ["generic-field", "element-codes", "exact-mark-last"]
    return ["exact-mark", "variants", "element-codes"]


def colour_pair_matrix(palette, minimum=3.0):
    rows = []
    for fg in palette:
        for bg in palette:
            if fg != bg:
                rows.append({"fg": fg, "bg": bg,
                             "ratio": round(contrast_ratio(fg, bg), 3),
                             "ok": meets_contrast(fg, bg, minimum)})
    return rows


def arabic_checks(text, letter_spacing=0):
    return {
        "letter_spacing_ok": letter_spacing == 0,
        "has_lam_alif_risk": "\u0644\u0627" in text,
        "has_dotted": any(c in text for c in "\u0628\u062a\u062b\u0646\u064a"),
        "rtl_chars": sum(1 for c in text if "\u0600" <= c <= "\u06ff"),
    }
