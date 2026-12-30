"""Pictures to look at. Judging a logo from its numbers does not work."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from .art import Drawing, number, parse, path_data, proportion, read, render

INK, PAPER, GREY = (24, 24, 24), (255, 255, 255), (120, 120, 120)
RGB = tuple[int, int, int]


def sheet_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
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


def _structure(sheet: Image.Image, top: int, guides: str, measures: list[str]) -> None:
    pen = ImageDraw.Draw(sheet)
    pen.text((12, top), "structure: symbol edges green, word edges red, one square is one unit",
             fill=GREY, font=sheet_font(15))
    sheet.paste(on_paper(guides, 976, 430, margin=0.02), (12, top + 22))
    for row, part in enumerate((measures[:4], measures[4:])):
        pen.text((12, top + 458 + row * 20), "   ".join(part), fill=INK, font=sheet_font(15))


def _on_dark(logo: dict[str, str]) -> Image.Image:
    own = logo.get("dark")
    return on_paper(own or logo["primary"], 480, 360, (20, 24, 32), ink=None if own else PAPER)


def _tiles(logo: dict[str, str], last: str | None) -> list[tuple[str, Image.Image]]:
    svg, symbol, stacked = logo["primary"], logo["symbol"], logo.get("stacked")
    black = on_paper(symbol, 480, 360, margin=0.16, ink=(0, 0, 0))
    return [
        ("the version before" if last else "first version",
         on_paper(last or symbol, 480, 360, margin=0.16 if not last else 0.1)),
        ("now: better, or only different?", on_paper(symbol, 480, 360, margin=0.16)),
        ("full size", on_paper(svg, 480, 360)),
        ("points and handles", on_paper(_points_svg(read(symbol)), 480, 360, margin=0.04)),
        ("mirrored: any other picture in it?", ImageOps.mirror(black)),
        ("upside down: any other picture in it?", black.rotate(180)),
        ("black", on_paper(svg, 480, 360, ink=(0, 0, 0))),
        ("on dark, own version" if "dark" in logo else "on dark", _on_dark(logo)),
        ("blurred: what stays?", on_paper(svg, 480, 360).filter(ImageFilter.GaussianBlur(9))),
        ("stacked" if stacked else "no stacked version", on_paper(stacked or svg, 480, 360)),
        ("small version, 32 px x9", _tiny(logo["small"], 32, 9)),
        ("small version, 16 px x18", _tiny(logo["small"], 16, 18)),
    ]


def look_shape(symbol: str, title: str, last: str | None) -> Image.Image:
    """The shape alone, large, beside the version before; the name comes later."""
    black = on_paper(symbol, 480, 360, margin=0.16, ink=(0, 0, 0))
    return _grid([
        ("the version before" if last else "first version", on_paper(last or symbol, 480, 360, margin=0.1)),
        ("now: better, or only different?", on_paper(symbol, 480, 360, margin=0.16)),
        ("mirrored: any other picture in it?", ImageOps.mirror(black)),
        ("upside down: any other picture in it?", black.rotate(180)),
        ("blurred: what stays?", black.filter(ImageFilter.GaussianBlur(9))),
        ("points and handles", on_paper(_points_svg(read(symbol)), 480, 360, margin=0.04)),
        ("32 px x9", _tiny(symbol, 32, 9)), ("16 px x18", _tiny(symbol, 16, 18))], title)


def _grid(tiles: list[tuple[str, Image.Image]], title: str, more: int = 0) -> Image.Image:
    """Tiles in two columns, with `more` empty space under them."""
    sheet = Image.new("RGB", (1000, _foot(tiles) + more), (238, 238, 238))
    pen = ImageDraw.Draw(sheet)
    pen.text((16, 10), title, fill=INK, font=sheet_font(22))
    for index, (name, tile) in enumerate(tiles):
        x, y = 12 + index % 2 * 494, 46 + index // 2 * 396
        sheet.paste(tile, (x + (480 - tile.width) // 2, y + 22))
        pen.text((x, y), name, fill=GREY, font=sheet_font(15))
    return sheet


def _foot(tiles: list[tuple[str, Image.Image]]) -> int:
    return 50 + len(tiles) // 2 * 396


def look(logo: dict[str, str], title: str = "", structure: tuple[str, list[str]] | None = None,
         last: str | None = None) -> Image.Image:
    """One sheet with everything a designer checks by eye.

    logo: the SVG of each version, `primary`, `symbol` and `small` at least.
    """
    parse(logo["primary"])
    tiles = _tiles(logo, last)
    foot = _foot(tiles)
    height = foot + (510 if structure else 0)
    sheet = _grid(tiles, title, height - foot + (400 if "second" in logo else 0))
    pen = ImageDraw.Draw(sheet)
    if structure:
        _structure(sheet, foot, *structure)
    if "second" in logo:
        pen.text((12, height), "second script", fill=GREY, font=sheet_font(15))
        sheet.paste(on_paper(logo["second"], 976, 366), (12, height + 22))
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
    pen.text((14, 10), title, fill=INK, font=sheet_font(22))
    for index, (name, svg) in enumerate(marks.items()):
        x, y = 12 + index % columns * (width + 12), 46 + index // columns * (height + 46)
        sheet.paste(on_paper(svg, width, height), (x, y + 26))
        pen.text((x + 2, y + 2), name, fill=INK, font=sheet_font(18))
        if tiny:
            for step, pixels in enumerate((32, 16)):
                sheet.paste(on_paper(tiny.get(name, svg), pixels, pixels, margin=0),
                            (x + width - 44 - step * 26, y + height - 18))
    return sheet
