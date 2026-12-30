"""How the parts of a logo sit together, measured on the drawing.

These are choices, not laws: a designer may break one on purpose. So a
finding must be fixed, or explained in the script with MEANT. The
limits below are this tool's own starting values, not a standard.
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from .art import Art, Box, number, path_data, render
from .bezier import length
from .shapes import Shape

CODES = {
    "weight": "symbol and letters have very different thickness",
    "no-shared-line": "symbol and words share no line",
    "lines-apart": "two lines of words share no edge and no middle",
    "almost-line": "two edges almost line up",
    "gap": "a space does not follow the base unit",
}
SAME = 0.03  # share of the height that still reads as one line (round shapes overshoot)
ALMOST = 0.09  # beyond SAME and up to here an edge looks like a mistake
HEAVIER = 1.75  # how many times thicker one may be than the other, side by side
HEAVIER_ABOVE = 2.8  # a symbol above the words is drawn larger, so its lines are too
STROKE_LIKE = 2.2  # outline squared over area; a disc is 1, a square 1.3
STEP_SLACK = 0.12  # of a unit


@dataclass
class Fault:
    code: str
    text: str


@dataclass
class Blocks:
    """The symbol as one shape, and each line of words."""
    symbol: Shape
    words: list[Shape]


def around(shape: Shape) -> float:
    return sum(length(segment, 6) for contour in shape.contours for segment in contour)


def thickness(shape: Shape) -> float:
    """Average stroke thickness; exact for a long even stroke."""
    outline = around(shape)
    return 2 * shape.area / outline if outline else 0.0


def is_stroke(shape: Shape) -> bool:
    """Drawn like a line, not a solid spot; only lines have a weight to match."""
    part = _largest(shape)
    return part.area > 0 and around(part) ** 2 / (4 * math.pi * part.area) > STROKE_LIKE


def _largest(shape: Shape) -> Shape:
    """The largest part with its holes; several solid spots together are still no line."""
    if not shape.contours:
        return shape
    whole = max((Shape([contour]) for contour in shape.contours), key=lambda part: part.area)
    left, top, right, bottom = whole.bounds
    boxes = [(contour, Shape([contour]).bounds) for contour in shape.contours]
    return Shape([contour for contour, box in boxes
                  if left <= box[0] and top <= box[1] and box[2] <= right and box[3] <= bottom])


def blocks(art: Art) -> Blocks:
    symbol = Shape([c for layer in art.layers if layer.kind == "shape" for c in layer.shape.contours])
    words = [layer.shape for layer in art.layers if layer.kind == "type"]
    return Blocks(symbol, sorted(words, key=lambda shape: shape.bounds[1]))


def _joined(boxes: list[Box]) -> Box:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def letter_lines(shape: Shape) -> tuple[float, float]:
    """Top and foot of the letter bodies, without dots and tails."""
    top, bottom = shape.bounds[1], shape.bounds[3]
    picture = render(Art().add(shape).svg(), height=200).getchannel("A")
    rows = (np.asarray(picture, dtype=float) / 255).sum(axis=1)
    full = np.nonzero(rows > rows.max() * 0.45)[0]
    scale = (bottom - top) / len(rows)
    return top + full[0] * scale, top + (full[-1] + 1) * scale


def _beside(one: Box, two: Box) -> bool:
    """Next to each other, not above each other."""
    return one[2] <= two[0] or two[2] <= one[0]


def _apart(one: Box, two: Box) -> float:
    """Empty space between two boxes; negative when they overlap."""
    return max(two[0] - one[2], one[0] - two[2], two[1] - one[3], one[1] - two[3])


def _three(low: float, high: float) -> tuple[float, float, float]:
    return low, (low + high) / 2, high


def _weight(symbol: Shape, words: list[Shape], main: Art, most: float) -> list[Fault]:
    drawn = max((layer.shape for layer in main.layers if layer.kind == "shape"),
                key=lambda shape: shape.area)
    if not is_stroke(drawn) or drawn.area < symbol.area * 0.5:
        return []
    letters = max(thickness(line) for line in words)
    ratio = thickness(drawn) / letters if letters else 1.0
    if 1 / HEAVIER <= ratio <= most:
        return []
    side = "thicker" if ratio > 1 else "thinner"
    return [Fault("weight", f"the symbol is {max(ratio, 1 / ratio):.1f} times {side} than the letters; "
                            "change its size, its stroke or the font weight, one at a time")]


def _shared_line(symbol: Box, words: list[Shape]) -> list[Fault]:
    """Beside each other: an edge of the symbol meets any edge of the words, or middles meet.

    A middle on an edge is chance, not a line: counting those too would
    pass most random placements.
    """
    whole = _joined([line.bounds for line in words])
    spans = [(whole[1], whole[3]), *((line.bounds[1], line.bounds[3]) for line in words),
             *(letter_lines(line) for line in words)]
    height = max(symbol[3] - symbol[1], whole[3] - whole[1])
    offsets = [edge - mine for span in spans for edge in span for mine in (symbol[1], symbol[3])]
    offsets += [(top + foot - symbol[1] - symbol[3]) / 2 for top, foot in spans]
    nearest = min(offsets, key=abs)
    if abs(nearest) <= height * SAME:
        return []
    way = "down" if nearest > 0 else "up"
    return [Fault("no-shared-line", "top, middle and foot of the symbol all miss the words; "
                                    f"nearest: move the symbol {way} by {abs(nearest):.0f}")]


def _stacked_edges(boxes: list[Box]) -> list[Fault]:
    faults = []
    for above, below in zip(boxes, boxes[1:]):
        width = max(above[2] - above[0], below[2] - below[0])
        offsets = [abs(a - b) / width for a, b in zip(_three(above[0], above[2]),
                                                     _three(below[0], below[2]))]
        if min(offsets) > SAME:
            faults.append(Fault("lines-apart", "two parts above each other share no left edge, right "
                                               "edge or middle; line up one of them"))
        for side, offset in (("left", offsets[0]), ("right", offsets[2])):
            if SAME < offset <= ALMOST:
                faults.append(Fault("almost-line", f"two {side} edges miss by {offset * width:.0f}; "
                                                   "line them up, or make the difference clear"))
    return faults


def _gaps(boxes: list[tuple[str, Box, Box]], unit: float) -> list[Fault]:
    faults = []
    for name, one, two in boxes:
        steps = _apart(one, two) / unit
        whole = max(0.5, round(steps * 2) / 2)
        if steps > 0 and abs(steps - whole) > STEP_SLACK:
            faults.append(Fault("gap", f"the space between {name} is {steps:.2f} units; make it "
                                       f"{whole:g} (change it by {(whole - steps) * unit:+.0f})"))
    return faults


def _pairs(parts: Blocks) -> list[tuple[str, Box, Box]]:
    lines = [line.bounds for line in parts.words]
    found = [("two lines of words", a, b) for a, b in zip(lines, lines[1:])]
    if parts.symbol.contours and lines:
        found.insert(0, ("symbol and words", parts.symbol.bounds, _joined(lines)))
    return found


def check_structure(art: Art, unit: float) -> list[Fault]:
    """Only what applies: a lone symbol or an emblem has no layout to test."""
    parts = blocks(art)
    if not parts.words:
        return []
    lines = [line.bounds for line in parts.words]
    stack, faults = lines, []
    if parts.symbol.contours:
        box, whole = parts.symbol.bounds, _joined(lines)
        above = _apart(box, whole) >= 0 and not _beside(box, whole)
        faults += _weight(parts.symbol, parts.words, art, HEAVIER_ABOVE if above else HEAVIER)
        if _apart(box, whole) < 0:
            return faults  # built into the letters, or words inside the symbol
        if _beside(box, whole):
            faults += _shared_line(box, parts.words)
        else:
            stack = sorted([box, *lines], key=lambda b: b[1])
    return faults + _stacked_edges(stack) + _gaps(_pairs(parts), unit)


def sort_out(faults: list[Fault], meant: Mapping[str, str]) -> tuple[list[str], list[str]]:
    """(to fix, broken on purpose with the reason)"""
    fix = [f"{f.code}: {f.text}" for f in faults if f.code not in meant]
    kept = [f"{f.code}: on purpose: {meant[f.code]}" for f in faults if f.code in meant]
    return fix, kept


# --- the picture -------------------------------------------------------

def measures(art: Art, unit: float) -> list[str]:
    """The logo in units, to read beside the guide lines."""
    parts = blocks(art)
    said = [f"unit = {number(unit)}"]
    if parts.symbol.contours:
        said.append(f"symbol height {parts.symbol.height / unit:.1f}")
    for index, line in enumerate(parts.words, 1):
        said.append(f"line {index}: height {line.height / unit:.1f}, stroke {thickness(line) / unit:.2f}")
    return said + [f"space between {name} {_apart(one, two) / unit:.2f}"
                   for name, one, two in _pairs(parts)]


def guides(art: Art, unit: float) -> str:
    """The logo in grey on its unit grid, with the edges of every part."""
    left, top, right, bottom = art.bounds
    pad, thin = unit * 2, max(right - left, bottom - top) / 700
    x0, y0, x1, y1 = left - pad, top - pad, right + pad, bottom + pad
    grid, step = [], unit * max(1, math.ceil((right - left) / unit / 60))
    for index in range(int((x1 - x0) / step) + 1):
        grid.append(f"M{x0 + index * step:.1f} {y0:.1f}V{y1:.1f}")
    for index in range(int((y1 - y0) / step) + 1):
        grid.append(f"M{x0:.1f} {y0 + index * step:.1f}H{x1:.1f}")
    parts, edges = blocks(art), []
    for colour, shapes in (("#0a8f5b", [parts.symbol] if parts.symbol.contours else []),
                           ("#d22", parts.words)):
        for shape in shapes:
            a, b, c, d = shape.bounds
            edges.append(f'<path d="M{x0:.1f} {b:.1f}H{x1:.1f}M{x0:.1f} {d:.1f}H{x1:.1f}M{a:.1f} {y0:.1f}'
                         f'V{y1:.1f}M{c:.1f} {y0:.1f}V{y1:.1f}" stroke="{colour}" '
                         f'stroke-width="{thin * 1.6:.2f}" fill="none"/>')
    drawn = "".join(f'<path d="{path_data(layer.shape)}" fill="#8a8a8a"/>' for layer in art.layers)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} '
            f'{y1 - y0:.1f}"><path d="{"".join(grid)}" stroke="#cfe0f5" stroke-width="{thin:.2f}" '
            f'fill="none"/>{drawn}{"".join(edges)}</svg>')
