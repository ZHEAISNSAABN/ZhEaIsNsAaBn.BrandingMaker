"""Responsive variant manifest generator (stdlib only).

A logo is a family, not one square file. Variants progressively remove
tagline -> descriptor -> fine detail/gradients -> wordmark; the micro mark
is designed for 16-32px, not merely shrunk. This module emits the
manifest of what must exist; rendering and platform submission are later
steps. Platform numbers are border data: dated in the spec, re-verify
per job before delivery.
"""

REMOVAL_ORDER = ["tagline", "descriptor", "fine-detail", "gradients", "wordmark"]
COLOURWAYS = ["colour", "one-colour", "reversed", "dark-mode"]


def _variant(name, keeps, removes, formats, colourways=COLOURWAYS, note=""):
    return {"variant": name, "keeps": keeps, "removes": removes,
            "formats": formats, "colourways": list(colourways), "note": note}


def variant_manifest(brand_slug, has_symbol=True, has_descriptor=True):
    """Manifest entries for the responsive family of one identity."""
    if not brand_slug or not brand_slug.replace("-", "").isalnum():
        raise ValueError(f"invalid brand slug: {brand_slug!r}")
    descriptor = ["descriptor"] if has_descriptor else []
    entries = [
        _variant("master", ["symbol", "wordmark"] + descriptor, [],
                 ["svg", "pdf"], note="editable vector master, real paths verified"),
        _variant("primary-horizontal", ["symbol", "wordmark"], ["tagline"] + descriptor,
                 ["svg", "pdf", "png-transparent"]),
        _variant("stacked", ["symbol", "wordmark"], ["tagline"] + descriptor,
                 ["svg", "pdf", "png-transparent"]),
        _variant("wordmark-only", ["wordmark"], ["symbol", "tagline"] + descriptor,
                 ["svg", "pdf", "png-transparent"]),
    ]
    if has_symbol:
        entries += [
            _variant("symbol", ["symbol"], ["wordmark", "tagline"] + descriptor,
                     ["svg", "pdf", "png-transparent"]),
            _variant("compact", ["symbol"], ["wordmark", "fine-detail", "gradients"],
                     ["svg", "png-transparent"], note="small placements, detail reduced"),
            _variant("micro", ["symbol-core"], ["wordmark", "fine-detail", "gradients"],
                     ["svg", "png-transparent"],
                     note="designed for 16-32px, not a shrunk master"),
        ]
    entries.append(_variant(
        "favicon", ["symbol-core"] if has_symbol else ["wordmark-initial"],
        REMOVAL_ORDER, ["ico-16-32-48", "svg", "apple-touch-180", "manifest-192-512",
                        "maskable-512"],
        colourways=["colour", "one-colour"], note="re-verify platform set per job"))
    entries.append(_variant(
        "app-icon", ["symbol"] if has_symbol else ["wordmark"],
        ["tagline"] + descriptor,
        ["apple-layered-1024", "android-adaptive-108dp", "android-monochrome"],
        colourways=["colour", "dark-mode"],
        note="Apple layered + appearances; Android layered + monochrome "
             "(auto-theme without it); never one square master"))
    entries.append(_variant(
        "social-avatar", ["symbol"] if has_symbol else ["wordmark"],
        ["tagline"] + descriptor, ["png-1024"],
        note="safe zones platform-volatile; re-verify per job"))
    for entry in entries:
        entry["file_stem"] = f"{brand_slug}-{entry['variant']}"
    return entries


def manifest_gaps(entries, delivered_stems):
    """Variant stems required by the manifest but not yet delivered."""
    required = {e["file_stem"] for e in entries}
    return sorted(required - set(delivered_stems))
