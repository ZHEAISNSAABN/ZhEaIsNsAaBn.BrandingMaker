"""The logo where people will really meet it, so nobody has to imagine it."""
from __future__ import annotations

from collections.abc import Callable

from PIL import Image, ImageDraw

from .sheets import PAPER, RGB, on_paper

TILE = (430, 250)
NIGHT = (20, 24, 32)
LINE = (214, 219, 225)


def _new(colour: RGB) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    page = Image.new("RGB", TILE, colour)
    return page, ImageDraw.Draw(page)


def _paint(page: Image.Image, svg: str, box: tuple[int, int, int, int], ink: RGB | None = None) -> None:
    """The logo in the middle of a box on the page, optionally in one colour."""
    x, y, width, height = box
    paper = page.convert("RGB").getpixel((x + width // 2, y + height // 2))
    flat = paper if isinstance(paper, tuple) else PAPER
    page.paste(on_paper(svg, width, height, (flat[0], flat[1], flat[2]), 0.0, ink), (x, y))


def _bars(pen: ImageDraw.ImageDraw, x: int, y: int, widths: tuple[int, ...], colour: RGB = LINE,
          step: int = 16) -> None:
    """Grey lines that stand for text."""
    for row, width in enumerate(widths):
        pen.rounded_rectangle((x, y + row * step, x + width, y + row * step + 7), 3, fill=colour)


def _badge(page: Image.Image, symbol: str, box: tuple[int, int, int], main: RGB) -> None:
    """A round profile picture."""
    x, y, size = box
    ImageDraw.Draw(page).ellipse((x, y, x + size, y + size), fill=main)
    edge = round(size * 0.22)
    _paint(page, symbol, (x + edge, y + edge, size - 2 * edge, size - 2 * edge), PAPER)


def _night(page: Image.Image, art: dict[str, str], box: tuple[int, int, int, int]) -> None:
    """On dark: the version drawn for it, or the logo in white."""
    if "dark" in art:
        _paint(page, art["dark"], box)
    else:
        _paint(page, art["logo"], box, PAPER)


# --- streets and shops -------------------------------------------------

def _sign(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new((238, 233, 225))
    pen.rectangle((0, 218, 430, 250), fill=(196, 190, 181))
    pen.rectangle((24, 104, 406, 218), fill=(214, 226, 230))
    for x in (24, 146, 284, 402):
        pen.rectangle((x, 104, x + 5, 218), fill=(120, 116, 110))
    pen.rectangle((12, 18, 418, 104), fill=main)
    _paint(page, art["logo"], (75, 28, 280, 66), PAPER)
    return page


def _bag(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new((244, 244, 244))
    for x in (165, 225):
        pen.arc((x, 14, x + 40, 84), 180, 360, fill=(150, 116, 78), width=5)
    pen.rectangle((122, 48, 308, 242), fill=(214, 184, 146))
    pen.polygon(((308, 48), (332, 64), (332, 232), (308, 242)), fill=(190, 159, 120))
    _paint(page, art["logo"], (134, 92, 162, 100), main)
    return page


def _cup(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new((240, 238, 233))
    pen.polygon(((150, 48), (280, 48), (262, 236), (168, 236)), fill=main)
    pen.rounded_rectangle((140, 30, 290, 54), 8, fill=(252, 252, 250))
    _paint(page, art["symbol"], (180, 96, 70, 78), PAPER)
    return page


def _phone(art: dict[str, str], main: RGB) -> Image.Image:
    """An app icon between other apps."""
    page, pen = _new((226, 232, 238))
    for index in range(8):
        x, y = 34 + index % 4 * 96, 24 + index // 4 * 112
        chosen = index == 1
        pen.rounded_rectangle((x, y, x + 76, y + 76), 18, fill=main if chosen else (203, 210, 218))
        if chosen:
            _paint(page, art["symbol"], (x + 11, y + 11, 54, 54), PAPER)
        pen.rounded_rectangle((x + 14, y + 86, x + 62, y + 92), 3, fill=(180, 188, 197))
    return page


def _card(art: dict[str, str], main: RGB) -> Image.Image:
    """A business card, front and back."""
    page, pen = _new((226, 223, 217))
    pen.rectangle((16, 14, 246, 150), fill=PAPER)
    _paint(page, art["logo"], (46, 32, 170, 60))
    _bars(pen, 46, 112, (90, 60), step=14)
    pen.rectangle((184, 108, 414, 240), fill=main)
    _paint(page, art["symbol"], (259, 134, 80, 80), PAPER)
    return page


# --- software ----------------------------------------------------------

def _tab(art: dict[str, str], main: RGB) -> Image.Image:
    """A browser tab at real size: 16 pixels, nothing enlarged."""
    del main
    page, pen = _new((222, 225, 230))
    for index, x in enumerate((10, 148, 286)):
        pen.rounded_rectangle((x, 12, x + 132, 52), 8, fill=PAPER if index == 1 else (206, 211, 218))
        if index == 1:
            _paint(page, art["symbol"], (x + 10, 21, 16, 16))
        else:
            pen.ellipse((x + 10, 21, x + 26, 37), fill=(176, 183, 192))
        _bars(pen, x + 34, 26, (70,), (150, 157, 166))
    pen.rectangle((0, 44, 430, 250), fill=PAPER)
    _paint(page, art["logo"], (24, 66, 150, 46))
    _bars(pen, 24, 134, (300, 350, 250, 320, 180), step=22)
    return page


def _repository(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new(PAPER)
    _badge(page, art["symbol"], (24, 24, 84), main)
    _bars(pen, 126, 40, (150, 230, 190), step=20)
    for x in (24, 220):
        pen.rounded_rectangle((x, 130, x + 184, 226), 8, outline=LINE, width=2)
        _bars(pen, x + 16, 148, (90, 140, 120), step=20)
    return page


def _package(art: dict[str, str], main: RGB) -> Image.Image:
    """In a list of packages, between others, at 32 pixels."""
    page, pen = _new(PAPER)
    for row in range(4):
        y = 14 + row * 58
        if row == 1:
            pen.rectangle((0, y - 7, 430, y + 49), fill=(243, 246, 250))
            _paint(page, art["symbol"], (24, y + 4, 32, 32))
        else:
            pen.rounded_rectangle((24, y + 4, 56, y + 36), 6, fill=(208, 214, 221))
        _bars(pen, 76, y + 8, (130, 280), main if row == 1 else LINE, step=18)
    return page


def _dark_page(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new(NIGHT)
    _night(page, art, (75, 50, 280, 84))
    _bars(pen, 125, 164, (180,), (70, 78, 92))
    pen.rounded_rectangle((165, 194, 265, 222), 8, fill=main)
    return page


# --- video channel -----------------------------------------------------

def _channel(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new(PAPER)
    pen.rectangle((0, 0, 430, 100), fill=main)
    _paint(page, art["logo"], (115, 18, 200, 64), PAPER)
    _badge(page, art["symbol"], (24, 118, 76), main)
    _bars(pen, 118, 132, (140, 200, 110), step=20)
    pen.rounded_rectangle((24, 212, 144, 238), 13, fill=(30, 30, 30))
    return page


def _videos(art: dict[str, str], main: RGB) -> Image.Image:
    """In a list of videos, where the profile picture is 32 pixels."""
    page, pen = _new(PAPER)
    for index, x in enumerate((16, 224)):
        pen.rounded_rectangle((x, 16, x + 190, 122), 8, fill=(190, 197, 205) if index else (52, 60, 72))
        if index:
            pen.ellipse((x, 136, x + 32, 168), fill=(208, 214, 221))
        else:
            _badge(page, art["symbol"], (x, 136, 32), main)
        _bars(pen, x + 44, 140, (130, 96, 70), step=18)
    return page


def _title_card(art: dict[str, str], main: RGB) -> Image.Image:
    del main
    page, _ = _new(NIGHT)
    _night(page, art, (65, 60, 300, 130))
    return page


def _postcard(art: dict[str, str], main: RGB) -> Image.Image:
    page, pen = _new((206, 201, 192))
    pen.rectangle((40, 28, 390, 222), fill=(250, 247, 240))
    pen.line((222, 48, 222, 202), fill=LINE, width=2)
    pen.rectangle((322, 44, 374, 104), fill=main)
    _paint(page, art["symbol"], (330, 54, 36, 40), PAPER)
    _bars(pen, 244, 130, (120, 100, 120), step=22)
    _paint(page, art["logo"], (58, 82, 146, 86))
    return page


SCENES: dict[str, tuple[Callable[[dict[str, str], RGB], Image.Image], ...]] = {
    "shop": (_sign, _bag, _cup, _phone),
    "developer": (_repository, _tab, _package, _dark_page),
    "channel": (_channel, _videos, _title_card, _postcard),
    "general": (_phone, _card, _sign, _dark_page),
}


def tiles(scene: str, art: dict[str, str], main: RGB) -> list[Image.Image]:
    return [draw(art, main) for draw in SCENES[scene]]
