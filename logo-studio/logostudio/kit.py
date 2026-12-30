"""Final files, all made from the approved outlines and reopened."""
from __future__ import annotations

import hashlib
import html
import io
import json
import pathlib
import re
import zipfile
from typing import Any

from PIL import Image

from .art import Art, channels, contrast, proportion, render
from .measure import check, smallest_height

WIDTHS = (2048, 1024, 512)
ICONS = (512, 180, 32, 16)


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "logo"


def versions(art: Art, dark: bool = False) -> dict[str, Art]:
    """In artwork for dark ground, white is ink and not a hole."""
    paint = art.painted if dark else art.one_colour
    return {"colour": art, "black": paint("#000000"), "white": paint("#ffffff")}


def pdf(art: Art, margin: float = 0.1) -> bytes:
    """One-page vector PDF; colours are RGB."""
    left, top, right, bottom = art.bounds
    space = (bottom - top) * margin
    width, height = right - left + 2 * space, bottom - top + 2 * space
    rows = [f"1 0 0 -1 {space - left:.3f} {bottom + space:.3f} cm"]
    for layer in art.layers:
        rows.append(" ".join(f"{c / 255:.4f}" for c in channels(layer.colour)) + " rg")
        for contour in layer.shape.contours:
            rows.append(f"{contour[0][0][0]:.3f} {contour[0][0][1]:.3f} m")
            rows += [" ".join(f"{v:.3f}" for p in s[1:] for v in p) + (" c" if len(s) == 4 else " l")
                     for s in contour]
            rows.append("h")
        rows.append("f")
    stream = "\n".join(rows).encode()
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width:.3f} {height:.3f}] "
               f"/Resources << >> /Contents 4 0 R >>".encode(),
               b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream)]
    out, places = io.BytesIO(), []
    out.write(b"%PDF-1.4\n")
    for number, body in enumerate(objects, 1):
        places.append(out.tell())
        out.write(b"%d 0 obj\n%s\nendobj\n" % (number, body))
    table = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1))
    out.write(b"".join(b"%010d 00000 n \n" % place for place in places))
    out.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
              % (len(objects) + 1, table))
    return out.getvalue()


def _square(art: Art, size: int) -> Image.Image:
    svg = art.svg()
    mark = render(svg, width=max(1, round(size * min(1.0, proportion(svg)))))
    page = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    page.alpha_composite(mark.crop((0, 0, min(mark.width, size), min(mark.height, size))),
                         (max(0, (size - mark.width) // 2), max(0, (size - mark.height) // 2)))
    return page


def _write_role(folder: pathlib.Path, base: str, role: str, art: Art, name: str) -> None:
    for tone, version in versions(art, role == "dark").items():
        stem = f"{base}-{role}-{tone}"
        svg = version.svg(0.1, name)
        (folder / "svg" / f"{stem}.svg").write_text(svg, encoding="utf-8")
        for width in WIDTHS if tone == "colour" else WIDTHS[1:2]:
            render(svg, width=width).save(folder / "png" / f"{stem}-{width}.png")
    (folder / "pdf" / f"{base}-{role}.pdf").write_bytes(pdf(art))


def pairs(system: dict[str, Any]) -> list[tuple[str, str, float]]:
    """Measured contrast of every colour as text on every other."""
    codes = [(str(c["name"]), str(c["hex"])) for c in system["colours"]]
    return [(a, b, round(contrast(x, y), 1)) for a, x in codes for b, y in codes if a != b]


def _guidelines(name: str, idea: str, logo: dict[str, Art], system: dict[str, Any],
                least: dict[str, int]) -> str:
    def picture(art: Art, dark: bool = False) -> str:
        return f'<div class="show{" dark" if dark else ""}">{art.svg(0.25)}</div>'

    safe = html.escape
    primary = logo["primary"]
    logos = "".join(f"<h3>{role.title()}</h3>{picture(art, role == "dark")}<p>Never shorter than "
                    f"{least[role]} px on screen.</p>" for role, art in logo.items())
    swatches = "".join(f'<li><i style="background:{safe(str(c["hex"]))}"></i><b>{safe(str(c["name"]))}'
                       f'</b> {safe(str(c["hex"]))} rgb{channels(str(c["hex"]))}<br>'
                       f'{safe(str(c["role"]))}</li>' for c in system["colours"])
    readable = "".join(f"<tr><td>{safe(a)} on {safe(b)}</td><td>{ratio}:1</td><td>"
                       f'{"any text" if ratio >= 4.5 else "large text only" if ratio >= 3 else "no text"}'
                       "</td></tr>" for a, b, ratio in pairs(system))
    fonts = "".join(f'<li><b>{safe(str(f["name"]))}</b>: {safe(str(f["role"]))}. Licence: '
                    f'{safe(str(f["licence"]))}</li>' for f in system["fonts"])
    rules = "".join(f"<li>{safe(str(rule))}</li>" for rule in system["rules"])
    return f"""<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{safe(name)} logo guide</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:820px;margin:48px auto;padding:0 20px;color:#1a1a1a}}
.show{{border:1px solid #ddd;padding:16px;text-align:center}}.show svg{{max-height:220px;max-width:100%}}
.dark{{background:#14181f}}ul{{padding-left:20px}}i{{display:inline-block;width:56px;height:28px;border:1px solid #ccc;
vertical-align:middle;margin-right:10px}}td{{padding:4px 18px 4px 0}}h2{{margin-top:44px}}</style>
<h1>{safe(name)}</h1><p>{safe(idea)}</p>
<h2>Logo</h2>{logos}
<h2>One colour</h2>{picture(primary.one_colour("#000000"))}{picture(primary.one_colour("#ffffff"), True)}
<h2>Space around it</h2><p>Keep a quarter of the logo's height empty on every side, as shown above.</p>
<h2>Colours</h2><ul>{swatches}</ul><table>{readable}</table>
<h2>Fonts</h2><ul>{fonts}</ul>
<h2>Rules</h2><ul>{rules}</ul></html>
"""


def reopen(folder: pathlib.Path) -> list[str]:
    """Open every delivered file again; a file that shows nothing is a fault."""
    faults = []
    for path in sorted(folder.rglob("*.svg")):
        svg = path.read_text(encoding="utf-8")
        shown = svg.replace("#ffffff", "#000000") if path.stem.endswith("-white") else svg
        faults += [f"{path.name}: {f.text}" for f in check(shown).findings if f.level == "stop"]
    for path in sorted(folder.rglob("*.png")):
        with Image.open(path) as picture:
            if not picture.convert("RGBA").getchannel("A").point(lambda v: v > 127 and 255).getbbox():
                faults.append(f"{path.name}: the picture is empty")
    return faults


def _write_icons(folder: pathlib.Path, base: str, logo: dict[str, Art]) -> None:
    icons = {size: _square(logo["small"] if size <= 32 else logo["symbol"], size) for size in ICONS}
    for size, picture in icons.items():
        picture.save(folder / "icons" / f"{base}-icon-{size}.png")
    icons[32].save(folder / "icons" / "favicon.ico", sizes=[(16, 16), (32, 32)],
                   append_images=[icons[16]])


def _write_list(folder: pathlib.Path, name: str, least: dict[str, int]) -> None:
    files = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(folder.rglob("*")) if p.is_file()}
    (folder / "files.json").write_text(json.dumps(
        {"name": name, "smallest_height_px": least, "sha256": files}, indent=1, ensure_ascii=False),
        encoding="utf-8")


def _pack(folder: pathlib.Path, base: str) -> None:
    with zipfile.ZipFile(folder.parent / f"{base}-logo-kit.zip", "w", zipfile.ZIP_DEFLATED) as pack:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                pack.write(path, f"{base}-logo-kit/{path.relative_to(folder).as_posix()}")


def build(name: str, idea: str, logo: dict[str, Art], system: dict[str, Any],
          folder: pathlib.Path) -> list[str]:
    """Write the kit; returns faults found when every file is reopened."""
    base = slug(name)
    for part in ("svg", "png", "pdf", "icons"):
        (folder / part).mkdir(parents=True, exist_ok=True)
    for role, art in logo.items():
        _write_role(folder, base, role, art, name)
    _write_icons(folder, base, logo)
    least = {role: smallest_height(art) for role, art in logo.items()}
    (folder / "guide.html").write_text(_guidelines(name, idea, logo, system, least), encoding="utf-8")
    _write_list(folder, name, least)
    faults = reopen(folder)
    if not faults:
        _pack(folder, base)
    return faults
