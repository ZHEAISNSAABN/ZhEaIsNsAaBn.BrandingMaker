"""Real letters as shapes. HarfBuzz joins Arabic and applies kerning.

Letters come from a font file you are allowed to use. The result is
outlines, so the logo never depends on an installed font.
"""
from __future__ import annotations

import pathlib
from collections.abc import Mapping
from typing import Any

import uharfbuzz as hb
from fontTools.pens.transformPen import TransformPen

from .shapes import Shape, ShapePen

KASHIDA = "\u0640"


def is_arabic(text: str) -> bool:
    return any("\u0600" <= letter <= "\u08ff" or "\ufb50" <= letter <= "\ufeff"
               for letter in text)


def _font(path: str, weight: float | None) -> Any:
    file = pathlib.Path(path)
    if not file.is_file():
        raise ValueError(f"font file not found: {path}")
    font = hb.Font(hb.Face(file.read_bytes()))
    if weight is not None:
        font.set_variations({"wght": float(weight)})
    return font


def _shaped(font: Any, text: str, features: Mapping[str, bool]) -> tuple[Any, Any]:
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, dict(features))
    return buffer.glyph_infos, buffer.glyph_positions


def _outline(font: Any, glyph: int, size: float, x: float, y: float) -> Shape:
    pen = ShapePen()
    font.draw_glyph_with_pen(glyph, TransformPen(pen, (size, 0, 0, -size, x, y)))
    return Shape(pen.contours)


def _stretched(text: str, kashida: Mapping[int, int]) -> str:
    """Add joining strokes after the letters named by position (0 = first)."""
    return "".join(letter + KASHIDA * kashida.get(index, 0)
                   for index, letter in enumerate(text))


def letters(text: str, font: str, size: float = 400, weight: float | None = None,
            spacing: float = 0, kern: Mapping[int, float] | None = None,
            kashida: Mapping[int, int] | None = None,
            features: Mapping[str, bool] | None = None) -> list[Shape]:
    """One shape per letter form, left to right, standing on y = 0.

    spacing: extra space between all letters, in 1/1000 of the size.
    kern: extra space after one letter, by its place from the left.
    kashida: Arabic only, how many joining strokes after a letter.
    """
    if not text.strip():
        raise ValueError("no text to draw")
    if is_arabic(text) and (spacing or kern):
        raise ValueError("Arabic letters join: spacing would break them; use kashida")
    face = _font(font, weight)
    infos, positions = _shaped(face, _stretched(text, kashida or {}), features or {})
    if any(info.codepoint == 0 for info in infos):
        raise ValueError(f"the font has no shape for some letter of {text!r}; choose another font")
    unit = size / face.face.upem
    x, forms = 0.0, []
    for index, (info, place) in enumerate(zip(infos, positions)):
        form = _outline(face, info.codepoint, unit, x + place.x_offset * unit,
                        -place.y_offset * unit)
        forms.append(form)
        x += place.x_advance * unit + ((kern or {}).get(index, 0) + spacing) * size / 1000
    return forms


def text(words: str, font: str, size: float = 400, weight: float | None = None,
         spacing: float = 0, kern: Mapping[int, float] | None = None,
         kashida: Mapping[int, int] | None = None,
         features: Mapping[str, bool] | None = None) -> Shape:
    """A word as one clean outline; joined Arabic letters are merged."""
    forms = letters(words, font, size, weight, spacing, kern, kashida, features)
    return Shape([contour for form in forms for contour in form.contours]).merged()


def heights(font: str, size: float = 400, weight: float | None = None) -> dict[str, float]:
    """Measured heights above the line, to pair two scripts by eye."""
    face = _font(font, weight)
    found = {}
    for name, letter in (("capital", "H"), ("small", "x"), ("alef", "\u0627"),
                         ("tooth", "\u0633")):
        infos, _ = _shaped(face, letter, {})
        if infos[0].codepoint:
            shape = _outline(face, infos[0].codepoint, size / face.face.upem, 0, 0)
            found[name] = round(-shape.bounds[1], 1)
    return found
