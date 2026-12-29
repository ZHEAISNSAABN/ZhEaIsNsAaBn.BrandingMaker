"""Fetches one open-licence font family from the Google Fonts repository."""
from __future__ import annotations

import pathlib
import re
import urllib.error
import urllib.parse
import urllib.request

SOURCE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"


def _get(address: str) -> bytes:
    with urllib.request.urlopen(SOURCE + address, timeout=30) as reply:
        return bytes(reply.read())


def fetch(family: str, folder: pathlib.Path) -> list[pathlib.Path]:
    """Save the upright files and the licence; returns the font files."""
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    if not slug:
        raise ValueError("name a font family, for example Cairo")
    try:
        listing = _get(f"{slug}/METADATA.pb").decode("utf-8")
        licence = _get(f"{slug}/OFL.txt")
    except urllib.error.HTTPError as error:
        raise ValueError(f"no open-licence family called {family!r} in Google Fonts") from error
    except OSError as error:
        raise ValueError(f"could not reach the font source: {error}") from error
    names = [name for name in re.findall(r'filename: "([^"/\\]+\.ttf)"', listing)
             if "Italic" not in name]
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for name in dict.fromkeys(names):
        target = folder / name.replace("[", "-").replace("]", "").replace(",", "-")
        target.write_bytes(_get(f"{slug}/{urllib.parse.quote(name)}"))
        saved.append(target)
    (folder / f"{slug}-OFL.txt").write_bytes(licence)
    return saved
