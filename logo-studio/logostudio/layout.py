"""Puts the name beside or under the symbol, so the lines meet and the gap follows the unit.

Designers of the first real job spent most of their looks moving the
name around. Code can do that; they should draw.
"""
from __future__ import annotations

from .art import Art, Box
from .shapes import Shape
from .structure import letter_lines


CLOSE = 0.78  # between this and equal, a width looks like a mistake; clearly narrower looks meant


def _resized(symbol: Art, height: float) -> Art:
    left, top, _, bottom = symbol.bounds
    return Art().put(symbol, 0, 0, height / ((bottom - top) or 1)) if symbol.layers else symbol


def _ready(symbol: Art, word: Shape, gap: float) -> None:
    if not symbol.layers or not word.contours:
        raise ValueError("a layout needs a symbol and a name")
    if gap <= 0 or gap * 2 != int(gap * 2):
        raise ValueError("the gap is counted in whole or half units, such as 1.5 or 2")


def _together(symbol: Art, word: Shape, ink: str, dx: float, dy: float) -> Art:
    return Art().put(symbol, 0, 0).add(word.move(dx, dy), ink, lettering=True)


def beside(symbol: Art, word: Shape, ink: str, unit: float, gap: float = 2, tall: float = 1.6) -> Art:
    """Symbol, then the name; their middles meet.

    tall: height of the symbol, counted in letter bodies.
    """
    _ready(symbol, word, gap)
    head, foot = letter_lines(word)
    mark = _resized(symbol, (foot - head) * tall)
    box: Box = mark.bounds
    return _together(mark, word, ink, box[2] - word.bounds[0] + gap * unit,
                     (box[1] + box[3] - head - foot) / 2)


def above(symbol: Art, word: Shape, ink: str, unit: float, gap: float = 2, tall: float = 3) -> Art:
    """Symbol over the name, both on one middle line."""
    _ready(symbol, word, gap)
    head, foot = letter_lines(word)
    mark = _resized(symbol, (foot - head) * tall)
    box: Box = mark.bounds
    left, top, right, _ = word.bounds
    if box[2] - box[0] > (right - left) * CLOSE and box[2] - box[0] < (right - left) / CLOSE:
        mark = _resized(symbol, (box[3] - box[1]) * CLOSE * (right - left) / (box[2] - box[0]))
        box = mark.bounds
    return _together(mark, word, ink, (box[0] + box[2] - left - right) / 2, box[3] - top + gap * unit)
