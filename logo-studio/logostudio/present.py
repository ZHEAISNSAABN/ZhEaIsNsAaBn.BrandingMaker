"""The sheets the user chooses from: the shape in black, then colour, then in use."""
from __future__ import annotations

from PIL import Image, ImageDraw

from .scenes import NIGHT, TILE, tiles
from .sheets import GREY, INK, PAPER, RGB, on_paper, sheet_font

DESK = (232, 232, 230)
GAP = 12


def concept(art: dict[str, str], main: RGB, scene: str, title: str) -> Image.Image:
    """One finished logo with room to breathe."""
    wide, high = TILE
    width = 2 * wide + 3 * GAP
    second = "second" in art
    page = Image.new("RGB", (width, 1270 + (262 if second else 0)), DESK)
    pen = ImageDraw.Draw(page)
    pen.text((GAP + 2, 10), title, fill=INK, font=sheet_font(30))
    page.paste(on_paper(art["big"], wide, 330, margin=0.14, ink=(0, 0, 0)), (GAP, 54))
    page.paste(on_paper(art["logo"], wide, 330, margin=0.12), (wide + 2 * GAP, 54))
    page.paste(PAPER, (GAP, 396, wide + GAP, 396 + 90))
    x = GAP + 24
    for size in (64, 48, 32, 16):
        page.paste(on_paper(art["symbol"], size, size, margin=0), (x, 441 - size // 2))
        x += size + 34
    pen.text((x + 10, 432), "real sizes", fill=GREY, font=sheet_font(16))
    dark = on_paper(art.get("dark", art["logo"]), wide, 90, NIGHT, 0.12, None if "dark" in art else PAPER)
    page.paste(dark, (wide + 2 * GAP, 396))
    top = 498
    if second:
        page.paste(on_paper(art["second"], width - 2 * GAP, high), (GAP, top))
        top += high + GAP
    pen.text((GAP + 2, top + 4), "in use", fill=GREY, font=sheet_font(16))
    for index, tile in enumerate(tiles(scene, art, main)):
        page.paste(tile, (GAP + index % 2 * (wide + GAP), top + 30 + index // 2 * (high + GAP)))
    return page.crop((0, 0, width, top + 30 + 2 * (high + GAP)))


def together(logos: dict[str, tuple[dict[str, str], RGB]]) -> Image.Image:
    """The logos side by side, each shown the same way: black, colour, one sign."""
    width, step = 460, 460 + GAP
    page = Image.new("RGB", (GAP + len(logos) * step, 850), DESK)
    pen = ImageDraw.Draw(page)
    for index, (name, (art, main)) in enumerate(logos.items()):
        x = GAP + index * step
        pen.text((x + 2, 10), name, fill=INK, font=sheet_font(30))
        page.paste(on_paper(art["big"], width, 400, margin=0.14, ink=(0, 0, 0)), (x, 54))
        page.paste(on_paper(art["logo"], width, 210, margin=0.12), (x, 466))
        page.paste(on_paper(art["logo"], width, 150, main, 0.2, PAPER), (x, 688))
    return page
