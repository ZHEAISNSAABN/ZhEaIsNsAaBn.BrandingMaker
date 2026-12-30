"""Measures the real logo file. Never reads a claim about it.

A finding has a level:
  stop  the file is not a usable logo
  fix   a craft fault a professional would correct
  note  worth a look; can be right on purpose
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from PIL import Image, ImageFilter

from .art import HEX, Art, Box, Drawing, Layer, Part, contrast, lightness, proportion, read, render
from .bezier import Point, Segment, direction_at, length, missing_extremes
from .shapes import Contour

FAKE_RUN = 6  # this many short straight pieces in a row is a fake curve


@dataclass
class Finding:
    level: str
    code: str
    text: str


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    facts: dict[str, Any] = field(default_factory=dict)

    def add(self, level: str, code: str, text: str) -> None:
        self.findings.append(Finding(level, code, text))

    def blocking(self) -> list[str]:
        return [f"{f.code}: {f.text}" for f in self.findings if f.level in ("stop", "fix")]

    def as_dict(self) -> dict[str, Any]:
        return {"findings": [vars(f) for f in self.findings], "facts": self.facts}


# --- pictures ----------------------------------------------------------

def silhouette(svg: str, size: int) -> np.ndarray:
    """Share of ink per pixel, longest side `size`; works on any backdrop."""
    ratio = proportion(svg)
    picture = render(svg, width=size) if ratio >= 1 else render(svg, width=max(1, round(size * ratio)))
    pixels = np.asarray(picture, dtype=float) / 255
    alpha = pixels[..., 3]
    if alpha.min() < 0.5:
        return _without_white(pixels, alpha)
    backdrop = pixels[0, 0, :3]
    return np.asarray(np.clip(np.abs(pixels[..., :3] - backdrop).max(axis=2) * 2, 0, 1))


def _without_white(pixels: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """White painted on top of a mark reads as a hole on white paper."""
    white = pixels[..., :3].min(axis=2) > 0.95
    return alpha if white.mean() > 0.6 * (alpha > 0.5).mean() else np.where(white, 0, alpha)


SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
CORNERS = (*SIDES, (1, 1), (1, -1), (-1, 1), (-1, -1))


def _regions(mask: np.ndarray, smallest: int, steps: tuple[tuple[int, int], ...]) -> int:
    """How many separate areas a mask has, ignoring specks."""
    left = mask.copy()
    found = 0
    height, width = mask.shape
    for y, x in zip(*np.nonzero(mask)):
        if not left[y, x]:
            continue
        stack, size = [(int(y), int(x))], 0
        left[y, x] = False
        while stack:
            cy, cx = stack.pop()
            size += 1
            for ny, nx in ((cy + dy, cx + dx) for dy, dx in steps):
                if 0 <= ny < height and 0 <= nx < width and left[ny, nx]:
                    left[ny, nx] = False
                    stack.append((ny, nx))
        found += size >= smallest
    return found


def pieces(svg: str) -> int:
    """Separate parts of a drawing, seen large."""
    return _structure(silhouette(svg, 192), 40)[0]


def _structure(ink: np.ndarray, smallest: int) -> tuple[int, int]:
    """Separate pieces, and holes inside them."""
    solid = np.pad(ink > 0.5, 1)
    return _regions(solid, smallest, CORNERS), _regions(~solid, smallest, SIDES) - 1


def thin_share(svg: str, target: int) -> float:
    """Share of the ink thinner than one pixel when shown at `target`."""
    size = 384
    ink = silhouette(svg, size) > 0.5
    if not ink.any():
        return 0.0
    kernel = max(3, round(size / target)) | 1
    picture = Image.fromarray(np.pad(ink, kernel).astype(np.uint8) * 255)
    opened = picture.filter(ImageFilter.MinFilter(kernel)).filter(ImageFilter.MaxFilter(kernel))
    return 1 - float((np.asarray(opened) > 127).sum() / ink.sum())


# --- outlines ----------------------------------------------------------

def _bend(a: Segment, b: Segment) -> float:
    """Signed turn between two pieces, in degrees."""
    first, second = direction_at(a, 1), direction_at(b, 0)
    return math.degrees(math.atan2(first[0] * second[1] - first[1] * second[0],
                                   first[0] * second[0] + first[1] * second[1]))


def _fake_curves(contour: Contour) -> int:
    """Curves imitated with many short straight pieces."""
    around = sum(length(s, 4) for s in contour) or 1
    found = run = 0
    for index, segment in enumerate(contour):
        turn = abs(_bend(contour[index - 1], segment))
        short = len(segment) == 2 and length(segment) < around * 0.08
        run = run + 1 if short and 0.2 < turn < 25 else 0
        found += run == FAKE_RUN
    return found


def _bumps(contour: Contour) -> list[Point]:
    """Joins that are almost smooth, so the edge shows a dent."""
    return [segment[0] for index, segment in enumerate(contour)
            if 1.5 < abs(_bend(contour[index - 1], segment)) < 9
            and 4 in (len(segment), len(contour[index - 1]))]


def _almost_straight(contour: Contour) -> int:
    found = 0
    for segment in contour:
        if len(segment) == 2 and length(segment) > 1:
            x, y = direction_at(segment, 0)
            off = math.degrees(math.asin(min(abs(x), abs(y))))
            found += 0.05 < off < 1.2
    return found


def _check_outline(part: Part, scale: float, where: dict[str, list[Point]]) -> dict[str, int]:
    count = {"points": part.shape.points, "curves": 0, "extremes": 0, "fake": 0,
             "bumps": 0, "specks": 0, "leaning": 0}
    if part.kind == "type":
        return count  # font outlines were drawn and tested by the foundry
    for contour in part.shape.contours:
        count["curves"] += sum(len(s) == 4 for s in contour)
        count["extremes"] += sum(bool(missing_extremes(s, scale * 0.002)) for s in contour)
        count["fake"] += _fake_curves(contour)
        for key, places in (("bumps", _bumps(contour)),
                            ("specks", [s[0] for s in contour if length(s, 4) < scale * 0.0008])):
            count[key] += len(places)
            where.setdefault(key, []).extend(places)
        count["leaning"] += _almost_straight(contour)
    return count


OUTLINE_RULES = (
    ("fake", "fix", "fake-curve", "{} curve(s) are made of short straight pieces; draw real curves"),
    ("extremes", "fix", "extremes", "{} curve(s) have no point at their outer edge; call .clean()"),
    ("bumps", "fix", "bump", "{} join(s) are almost smooth and show a dent; make them smooth or sharp"),
    ("specks", "fix", "speck", "{} piece(s) are too short to see; remove them"),
    ("leaning", "note", "almost-straight", "{} line(s) lean by about a degree; straighten or mean it"),
)


def _outlines(report: Report, drawing: Drawing, scale: float) -> None:
    total: dict[str, int] = {}
    where: dict[str, list[Point]] = {}
    for part in drawing.parts:
        for key, value in _check_outline(part, scale, where).items():
            total[key] = total.get(key, 0) + value
    for key, level, code, words in OUTLINE_RULES:
        if total.get(key):
            spots = ", ".join(f"({x:.0f}, {y:.0f})" for x, y in where.get(key, [])[:3])
            report.add(level, code, words.format(total[key]) + (f"; near {spots}" if spots else ""))
    report.facts.update(points=total.get("points", 0), curves=total.get("curves", 0))


# --- whole file --------------------------------------------------------

def _usable(report: Report, svg: str, drawing: Drawing) -> bool:
    for name in drawing.forbidden:
        report.add("stop", "not-outlines", f"the file contains <{name}>; a logo is outlines only")
    left, top, right, bottom = drawing.box
    if right <= left or bottom <= top:
        report.add("stop", "no-size", "the file has no viewBox, so it has no size")
        return False
    ink = silhouette(svg, 256)
    report.facts["ink"] = round(float((ink > 0.5).mean()), 4)
    if report.facts["ink"] < 0.004:
        report.add("stop", "empty", "nothing visible is drawn")
        return False
    return True


def _placement(report: Report, svg: str, drawing: Drawing, scale: float) -> None:
    left, top, right, bottom = drawing.box
    slack = scale * 0.002
    boxes = [part.shape.bounds for part in drawing.parts if part.shape.contours]
    if any(b[0] < left - slack or b[1] < top - slack or b[2] > right + slack
           or b[3] > bottom + slack for b in boxes):
        report.add("stop", "cut-off", "part of the drawing is outside the picture")
    ink = silhouette(svg, 256)
    rows, columns = np.nonzero(ink > 0.5)
    middle = ((columns.min() + columns.max()) / 2, (rows.min() + rows.max()) / 2)
    span = max(np.ptp(columns), np.ptp(rows)) or 1
    report.facts["balance"] = [round(float((columns.mean() - middle[0]) / span), 3),
                               round(float((rows.mean() - middle[1]) / span), 3)]


def _colours(report: Report, drawing: Drawing) -> None:
    fills = list(dict.fromkeys(p.fill.lower() for p in drawing.parts if p.fill != "none"))
    report.facts["colours"] = fills
    if any(part.outlined for part in drawing.parts):
        report.add("fix", "live-stroke", "lines still have a stroke setting; turn them into shapes")
    if any(fill.startswith("url(") for fill in fills):
        report.add("note", "gradient", "uses a gradient; it needs a flat version for one-colour print")
    plain = [fill for fill in fills if HEX.match(fill) and lightness(fill) <= 0.9]
    if len(plain) > 3:
        report.add("note", "many-colours", f"{len(plain)} colours; most lasting marks use 1 to 3")
    weak = [fill for fill in plain if contrast(fill, "#ffffff") < 1.5]
    if weak:
        report.add("fix", "faint", f"{', '.join(weak)} almost disappears on white")


def _small(report: Report, svg: str) -> None:
    """The small version is judged at 16 pixels, where it will live."""
    big, tiny = silhouette(svg, 192), silhouette(svg, 16)
    before, after = _structure(big, 40), _structure(tiny, 1)
    thin = thin_share(svg, 16)
    report.facts.update(pieces=before[0], holes=before[1], thin_at_16=round(thin, 2))
    if after[1] < before[1]:
        report.add("fix", "holes-close", f"{before[1]} opening(s) at full size, {after[1]} at 16 px; "
                                         "open them up or drop them")
    if after[0] < before[0]:
        report.add("fix", "parts-change", f"{before[0]} part(s) at full size, {after[0]} at 16 px; "
                                          "parts melt together or vanish")
    if thin > 0.35:
        report.add("fix", "too-thin", f"{thin:.0%} of the mark is thinner than one pixel at 16 px; "
                                      "draw the small version heavier")


def check(svg: str, small: bool = False) -> Report:
    """Measure one SVG. small=True adds the 16-pixel tests."""
    report = Report()
    try:
        drawing = read(svg)
    except ValueError as error:
        report.add("stop", "unreadable", str(error))
        return report
    if not _usable(report, svg, drawing):
        return report
    scale = max(drawing.box[2] - drawing.box[0], drawing.box[3] - drawing.box[1])
    _placement(report, svg, drawing, scale)
    _outlines(report, drawing, scale)
    _colours(report, drawing)
    if small:
        _small(report, svg)
    return report


def _near(a: Layer, b: Layer, whole: Box = (0, 0, 0, 0)) -> bool:
    """Boxes that meet, or almost meet for the size of the logo."""
    one, two = a.shape.bounds, b.shape.bounds
    slack = max(whole[2] - whole[0], whole[3] - whole[1]) * 0.03
    return (one[0] < two[2] + slack and two[0] < one[2] + slack
            and one[1] < two[3] + slack and two[1] < one[3] + slack)


def _crowded(art: Art, over: Layer, under: Layer) -> bool:
    """Less than about 2% of the logo's size between two layers."""
    left, top, right, bottom = art.bounds
    size = 200 / max(right - left, bottom - top)
    masks = []
    for layer in (over, under):
        placed = Art().add(layer.shape.scale(size, around=(left, top)).move(10 - left, 10 - top))
        body = placed.svg().split("<path", 1)[1]
        frame = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 220"><path{body}'
        masks.append(np.asarray(render(frame, width=220).getchannel("A").filter(
            ImageFilter.MaxFilter(5))) > 127)
    return bool((masks[0] & masks[1]).any())


SAME_DARKNESS = 1.4  # contrast below which two touching colours read as one in grey


def _colours_meet(report: Report, art: Art, over: Layer, under: Layer, shared: float) -> None:
    """Two different colours that overlap or touch."""
    if shared > 0.9:
        report.add("fix", "needs-colour", f"{over.colour} sits on {under.colour} and vanishes "
                                          "in one colour; cut it out with `-`")
    elif contrast(over.colour, under.colour) < SAME_DARKNESS and _crowded(art, over, under):
        report.add("note", "same-darkness", f"{over.colour} and {under.colour} are equally dark; where they "
                                            "meet, the edge disappears in grey")
    elif shared > 0.03:
        report.add("note", "overlap", f"{over.colour} overlaps {under.colour}; "
                                      "check the black version still reads")


def _check_pair(report: Report, art: Art, over: Layer, under: Layer) -> None:
    """Two layers that share space can crash or lose their edge."""
    if not _near(over, under, art.bounds) or lightness(over.colour) > 0.9:
        return
    shared = (over.shape & under.shape).area / (min(over.shape.area, under.shape.area) or 1)
    if over.kind == under.kind == "type" and shared > 0:
        report.add("fix", "words-touch", "two lines of lettering run into each other; move them apart")
    elif over.colour != under.colour:
        _colours_meet(report, art, over, under, shared)


def check_art(art: Art, small: bool = False) -> Report:
    """Measure artwork, and whether it survives in one colour."""
    report = check(art.svg(0.1), small)
    if any(f.level == "stop" for f in report.findings):
        return report
    for index, over in enumerate(art.layers):
        for under in art.layers[:index]:
            _check_pair(report, art, over, under)
            if "type" in (over.kind, under.kind) and _near(over, under, art.bounds) \
                    and _crowded(art, over, under):
                report.add("fix", "crowded", "lettering is almost touching its neighbour; "
                                             "give it clear space")
    return report


LETTER_PIXELS = 9  # a word line lower than this cannot be read


def smallest_height(art: Art) -> int:
    """Lowest height in pixels at which it still holds and can be read."""
    svg = art.svg()
    whole = _structure(silhouette(svg, 384), 60)
    height = art.bounds[3] - art.bounds[1]
    lines = [layer.shape.height for layer in art.layers if layer.kind == "type"]
    readable = LETTER_PIXELS * height / min(lines) if lines else 0
    ratio = max(1.0, proportion(svg))
    for pixels in (16, 20, 24, 32, 40, 48, 64, 80, 96):
        longest = round(pixels * ratio)
        now = _structure(silhouette(svg, longest), 1)
        if pixels >= readable and now[0] >= whole[0] and now[1] >= whole[1] \
                and thin_share(svg, longest) < 0.35:
            return pixels
    return 128


PLAIN = 0.94  # share of its own outer line a shape fills; a square is 1


def is_plain(svg: str) -> bool:
    """A blob, bar or leaf: one filled outline with nothing in it to find."""
    rows, columns = np.nonzero(silhouette(svg, 128) > 0.5)
    outer = _outer_line(sorted(zip(columns.tolist(), rows.tolist())))
    steps = list(zip(outer, outer[1:] + outer[:1]))
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in steps)) / 2
    whole = area + sum(math.dist(a, b) for a, b in steps) / 2 + 1  # points are middles of pixels
    return len(rows) / whole > PLAIN


def _outer_line(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Convex hull."""
    def side(row: list[tuple[int, int]]) -> list[tuple[int, int]]:
        kept: list[tuple[int, int]] = []
        for point in row:
            while len(kept) > 1 and (kept[-1][0] - kept[-2][0]) * (point[1] - kept[-2][1]) <= \
                    (kept[-1][1] - kept[-2][1]) * (point[0] - kept[-2][0]):
                kept.pop()
            kept.append(point)
        return kept[:-1]
    return side(points) + side(points[::-1])


# --- comparing marks ---------------------------------------------------

def _normal(svg: str) -> np.ndarray:
    ink = silhouette(svg, 128)
    rows, columns = np.nonzero(ink > 0.5)
    if not len(rows):
        return np.zeros((48, 48))
    cut = ink[rows.min():rows.max() + 1, columns.min():columns.max() + 1]
    side = max(cut.shape)
    square = np.zeros((side, side))
    y, x = (side - cut.shape[0]) // 2, (side - cut.shape[1]) // 2
    square[y:y + cut.shape[0], x:x + cut.shape[1]] = cut
    picture = Image.fromarray((square * 255).astype(np.uint8)).resize((48, 48))
    return np.asarray(np.asarray(picture, dtype=float) / 255)


def _shared(a: np.ndarray, b: np.ndarray) -> float:
    whole = np.maximum(a, b).sum()
    return float(np.minimum(a, b).sum() / whole) if whole else 1.0


def likeness(one: str, two: str) -> float:
    """0 nothing shared, 1 the same silhouette."""
    return _shared(_normal(one), _normal(two))


def twins(marks: dict[str, str], limit: float = 0.86) -> list[tuple[str, str]]:
    """Pairs that are really the same idea drawn twice."""
    shapes = {name: _normal(svg) for name, svg in marks.items()}
    names = list(marks)
    return [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
            if _shared(shapes[a], shapes[b]) >= limit]
