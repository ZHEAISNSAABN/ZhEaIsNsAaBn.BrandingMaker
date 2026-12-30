"""Pictures to look at. Judging a logo from its numbers does not work."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from .art import Drawing, number, parse, path_data, proportion, read, render

INK, PAPER, GREY = (24, 24, 24), (255, 255, 255), (120, 120, 120)
RGB = tuple[int, int, int]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return ImageFont.load_default(size)


def on_paper(svg: str, width: int, height: int, paper: RGB = PAPER, margin: float = 0.1,
             ink: RGB | None = None) -> Image.Image:
    """The logo centred on a page; `ink` repaints it in one colour."""
    space = (max(1, int(width * (1 - 2 * margin))), max(1, int(height * (1 - 2 * margin))))
    picture = render(svg, width=max(1, round(min(space[0], space[1] * proportion(svg)))))
    if ink:
        flat = Image.new("RGBA", picture.size, (*ink, 255))
        grey = ImageOps.invert(picture.convert("L"))
        clear = Image.composite(picture.getchannel("A"), Image.new("L", picture.size),
                                grey.point(lambda v: 255 if v > 15 else 0))
        flat.putalpha(clear)
        picture = flat
    page = Image.new("RGBA", (width, height), (*paper, 255))
    page.alpha_composite(picture, ((width - picture.width) // 2, (height - picture.height) // 2))
    return page.convert("RGB")


def _points_svg(drawing: Drawing) -> str:
    """Outline with its points (red) and handles (blue)."""
    left, top, right, bottom = drawing.box
    size = max(right - left, bottom - top) / 160
    marks, outlines = [], []
    for part in drawing.parts:
        outlines.append(f'<path d="{path_data(part.shape)}" fill="#e4e4e4" stroke="#555" '
                        f'stroke-width="{number(size / 4)}"/>')
        for segment in (s for contour in part.shape.contours for s in contour):
            x, y = segment[0]
            marks.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.2f}" fill="#d22"/>')
            handles = ((segment[0], segment[1]), (segment[3], segment[2])) \
                if len(segment) == 4 else ()
            for (ax, ay), (bx, by) in handles:
                marks.insert(0, f'<path d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}" stroke="#48f" '
                                f'stroke-width="{number(size / 4)}"/>')
    box = f"{left} {top} {right - left} {bottom - top}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">'
            f'{"".join(outlines)}{"".join(marks)}</svg>')


def _tiny(svg: str, size: int, zoom: int) -> Image.Image:
    """Real pixels at a small size, enlarged so they can be seen."""
    picture = on_paper(svg, size, size, margin=0.0)
    return picture.resize((size * zoom, size * zoom), Image.Resampling.NEAREST)


def _structure(sheet: Image.Image, guides: str, measures: list[str]) -> None:
    pen = ImageDraw.Draw(sheet)
    pen.text((12, 2026), "structure: symbol edges green, word edges red, one square is one unit",
             fill=GREY, font=_font(15))
    sheet.paste(on_paper(guides, 976, 430, margin=0.02), (12, 2048))
    for row, part in enumerate((measures[:4], measures[4:])):
        pen.text((12, 2484 + row * 20), "   ".join(part), fill=INK, font=_font(15))


def _tiles(svg: str, small: str, symbol: str, stacked: str | None) -> list[tuple[str, Image.Image]]:
    return [
        ("full size", on_paper(svg, 480, 360)),
        ("points and handles", on_paper(_points_svg(read(svg)), 480, 360, margin=0.04)),
        ("symbol alone", on_paper(symbol, 480, 360, margin=0.16)),
        ("stacked" if stacked else "no stacked version", on_paper(stacked or svg, 480, 360)),
        ("black", on_paper(svg, 480, 360, ink=(0, 0, 0))),
        ("on dark", on_paper(svg, 480, 360, (20, 24, 32), ink=(255, 255, 255))),
        ("blurred: what stays?", on_paper(svg, 480, 360).filter(ImageFilter.GaussianBlur(9))),
        ("upside down: balance and gaps", on_paper(svg, 480, 360, ink=(0, 0, 0)).rotate(180)),
        ("small version, 32 px x9", _tiny(small, 32, 9)),
        ("small version, 16 px x18", _tiny(small, 16, 18)),
    ]


def look(svg: str, small: str | None = None, title: str = "", symbol: str | None = None,
         stacked: str | None = None, structure: tuple[str, list[str]] | None = None,
         second: str | None = None) -> Image.Image:
    """One sheet with everything a designer checks by eye."""
    parse(svg)
    tiles = _tiles(svg, small or svg, symbol or svg, stacked)
    height = 2526 if structure else 2036
    sheet = Image.new("RGB", (1000, height + (400 if second else 0)), (238, 238, 238))
    pen = ImageDraw.Draw(sheet)
    pen.text((16, 10), title, fill=INK, font=_font(22))
    for index, (name, tile) in enumerate(tiles):
        x, y = 12 + index % 2 * 494, 46 + index // 2 * 396
        sheet.paste(tile, (x + (480 - tile.width) // 2, y + 22))
        pen.text((x, y), name, fill=GREY, font=_font(15))
    if structure:
        _structure(sheet, *structure)
    if second:
        pen.text((12, height), "second script", fill=GREY, font=_font(15))
        sheet.paste(on_paper(second, 976, 366), (12, height + 22))
    return sheet


def contact(marks: dict[str, str], columns: int = 4, title: str = "",
            size: tuple[int, int] = (330, 260), tiny: dict[str, str] | None = None) -> Image.Image:
    """Many marks side by side, all shown the same way."""
    columns = min(columns, len(marks)) or 1
    rows = -(-len(marks) // columns)
    width, height = size
    sheet = Image.new("RGB", (columns * (width + 12) + 12, rows * (height + 46) + 50),
                      (238, 238, 238))
    pen = ImageDraw.Draw(sheet)
    pen.text((14, 10), title, fill=INK, font=_font(22))
    for index, (name, svg) in enumerate(marks.items()):
        x, y = 12 + index % columns * (width + 12), 46 + index // columns * (height + 46)
        sheet.paste(on_paper(svg, width, height), (x, y + 26))
        pen.text((x + 2, y + 2), name, fill=INK, font=_font(18))
        if tiny:
            for step, pixels in enumerate((32, 16)):
                sheet.paste(on_paper(tiny.get(name, svg), pixels, pixels, margin=0),
                            (x + width - 44 - step * 26, y + height - 18))
    return sheet


# --- in use, so nobody has to imagine it -------------------------------

def _paint(page: Image.Image, svg: str, box: tuple[int, int, int, int], ink: RGB | None = None) -> None:
    """The logo in the middle of a box on the page, optionally in one colour."""
    x, y, width, height = box
    under = page.crop((x, y, x + width, y + height))
    paper = under.convert("RGB").getpixel((width // 2, height // 2))
    flat = paper if isinstance(paper, tuple) else PAPER
    page.paste(on_paper(svg, width, height, (flat[0], flat[1], flat[2]), 0.0, ink), (x, y))


def _icon(symbol: str, main: RGB) -> Image.Image:
    """On a phone, between other apps."""
    page = Image.new("RGB", (430, 250), (226, 232, 238))
    pen = ImageDraw.Draw(page)
    for index in range(8):
        x, y = 34 + index % 4 * 96, 24 + index // 4 * 112
        chosen = index == 1
        pen.rounded_rectangle((x, y, x + 76, y + 76), 18, fill=main if chosen else (203, 210, 218))
        if chosen:
            _paint(page, symbol, (x + 11, y + 11, 54, 54), PAPER)
        pen.rounded_rectangle((x + 14, y + 86, x + 62, y + 92), 3, fill=(180, 188, 197))
    return page


def _shop(logo: str, main: RGB) -> Image.Image:
    """On the sign of a shop."""
    page = Image.new("RGB", (430, 250), (238, 233, 225))
    pen = ImageDraw.Draw(page)
    pen.rectangle((0, 218, 430, 250), fill=(196, 190, 181))
    pen.rectangle((24, 104, 406, 218), fill=(214, 226, 230))
    for x in (24, 146, 284, 402):
        pen.rectangle((x, 104, x + 5, 218), fill=(120, 116, 110))
    pen.rectangle((12, 18, 418, 104), fill=main)
    _paint(page, logo, (75, 28, 280, 66), PAPER)
    return page


def _bag(logo: str, main: RGB) -> Image.Image:
    """Printed in one colour on a paper bag."""
    page = Image.new("RGB", (430, 250), (244, 244, 244))
    pen = ImageDraw.Draw(page)
    for x in (165, 225):
        pen.arc((x, 14, x + 40, 84), 180, 360, fill=(150, 116, 78), width=5)
    pen.rectangle((122, 48, 308, 242), fill=(214, 184, 146))
    pen.polygon(((308, 48), (332, 64), (332, 232), (308, 242)), fill=(190, 159, 120))
    _paint(page, logo, (134, 92, 162, 100), main)
    return page


def in_use(logos: dict[str, dict[str, str]], main: dict[str, RGB], title: str) -> Image.Image:
    """One column for each logo: on paper, then phone, shop, bag and the second script."""
    height = 1160 + (264 if any("second" in art for art in logos.values()) else 0)
    sheet = Image.new("RGB", (12 + len(logos) * 442, height), (238, 238, 238))
    pen = ImageDraw.Draw(sheet)
    pen.text((14, 10), title, fill=INK, font=_font(22))
    for index, (name, art) in enumerate(logos.items()):
        x, colour = 12 + index * 442, main[name]
        label = name if name.isascii() else f"{index + 1}"  # the sheet font has Latin letters only
        pen.text((x + 2, 46), label, fill=INK, font=_font(30))
        tiles = [on_paper(art["logo"], 430, 250), _icon(art["symbol"], colour),
                 _shop(art["logo"], colour), _bag(art["logo"], colour)]
        if "second" in art:
            tiles.append(on_paper(art["second"], 430, 250))
        for row, tile in enumerate(tiles):
            sheet.paste(tile, (x, 90 + row * 264))
    return sheet
