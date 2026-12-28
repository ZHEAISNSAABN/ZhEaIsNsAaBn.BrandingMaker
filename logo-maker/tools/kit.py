"""Identity kit generator (stdlib only).

From a variant manifest (tools/variants.py) plus palette/type inputs,
generate the delivery inventory, DTCG-style design tokens, a guidelines
markdown skeleton, and a provenance ledger template.

Honest limits: this generates inventories and documents, not artwork.
The inventory is the list of files the kit needs; missing_files() says
which of them do not exist yet. It does not render logos, convert colour spaces (CMYK/Pantone values are
caller-supplied approximations needing proofing), check licences, or
clear trademarks. DTCG tokens follow the 2025.10 Community Group format
($value/$type) - a stable community format, not a W3C Recommendation.
"""

import json
import pathlib
import re

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _check_palette(palette):
    if not palette:
        raise ValueError("palette must not be empty")
    for role, value in palette.items():
        if not _HEX.match(value or ""):
            raise ValueError(f"palette[{role!r}] not #RRGGBB: {value!r}")


def file_inventory(manifest):
    """One row per delivered file: variant x colourway x format."""
    rows = []
    for entry in manifest:
        for colourway in entry["colourways"]:
            for fmt in entry["formats"]:
                rows.append(
                    {
                        "file": f"{entry['file_stem']}-{colourway}.{fmt}",
                        "variant": entry["variant"],
                        "colourway": colourway,
                        "format": fmt,
                    }
                )
    return rows


def missing_files(inventory, directory):
    """Inventory files that are absent or empty in the kit folder."""
    root = pathlib.Path(directory)
    return [row["file"] for row in inventory
            if not (root / row["file"]).is_file()
            or not (root / row["file"]).stat().st_size]


def _colour_value(hex_value):
    """DTCG 2025.10 colour object; components are 0..1 sRGB."""
    channels = [int(hex_value[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return {
        "colorSpace": "srgb",
        "components": [round(c, 4) for c in channels],
        "hex": hex_value.lower(),
    }


def design_tokens(palette, typography):
    """DTCG tokens: colour roles + font family/weight per type role.

    Not a composite typography token: that also needs size, line height
    and letter spacing, which this tool is not given."""
    _check_palette(palette)
    tokens = {"color": {}, "font": {}}
    for role, value in palette.items():
        tokens["color"][role] = {"$value": _colour_value(value), "$type": "color"}
    for role, spec in (typography or {}).items():
        tokens["font"][role] = {
            "family": {"$value": spec["family"], "$type": "fontFamily"},
            "weight": {"$value": spec.get("weight", 400), "$type": "fontWeight"},
        }
    return tokens


def tokens_json(palette, typography):
    return (
        json.dumps(design_tokens(palette, typography), indent=2, sort_keys=True) + "\n"
    )


def guidelines_skeleton(
    brand_name,
    manifest,
    palette,
    typography,
    clear_space="x = height of symbol core",
    min_size="micro variant below 32px; never shrink master",
):
    """Guidelines markdown skeleton; sections to complete per job."""
    _check_palette(palette)
    variants = "\n".join(
        f"- {e['variant']}: keeps {', '.join(e['keeps'])}" for e in manifest
    )
    colours = "\n".join(
        f"- {role}: {value.upper()} (CMYK/Pantone: "
        "caller-supplied approximation, proof required)"
        for role, value in palette.items()
    )
    fonts = (
        "\n".join(
            f"- {role}: {s['family']} {s.get('weight', 400)} "
            "(licence environments checked per job)"
            for role, s in (typography or {}).items()
        )
        or "- TBD"
    )
    return f"""# {brand_name} - identity guidelines (skeleton)

Status: generated skeleton; complete and approve per job. Owner, version,
date, and review trigger must be filled before delivery.

## Logo versions
{variants}

## Clear space
{clear_space}. Nothing enters the clear space.

## Minimum size
{min_size}.

## Colour
{colours}

## Typography
{fonts}

## Misuse
- Do not stretch, rotate, recolour outside colourways, add effects
  (gradient/glow/shadow/bevel), place on busy/low-contrast backgrounds,
  or rebuild from template/stock elements.
- Do not use the master where the micro/compact variant is specified.

## Accessibility
Logotype text is contrast-exempt; surrounding identity is not. Identity
graphics meet 3:1 (house rule). Colour is never the only means.

## Files and governance
See file inventory. Editable vector masters verified as real paths.
Asset owner / approver / version / review trigger: TBD.
"""


def provenance_ledger_template(brand_name):
    """Ledger fields; provenance documents history, not originality."""
    fields = [
        "brief and meaning hierarchy",
        "territories considered",
        "tools/models/plans/dates (AI exploration if any)",
        "source assets, fonts, icons and licences",
        "element exclusivity per element",
        "construction steps and optical corrections",
        "variant decisions",
        "similarity/trademark searches + dates + scope",
        "tool-terms checks",
        "guard verdicts",
        "file hashes/versions",
        "approvals",
        "IP transfer record",
    ]
    lines = "\n".join(f"- {f}: " for f in fields)
    return (
        f"# {brand_name} - provenance ledger\n\n"
        "Report only: collision found / no collision in searched "
        "sources / unknown. Never original/unique/clear.\n\n"
        f"{lines}\n"
    )


def generate_kit(brand_name, manifest, palette, typography):
    """All kit documents as {filename: text}; inventory as data rows."""
    return {
        "inventory": file_inventory(manifest),
        "tokens.json": tokens_json(palette, typography),
        "guidelines.md": guidelines_skeleton(brand_name, manifest, palette, typography),
        "provenance-ledger.md": provenance_ledger_template(brand_name),
    }
