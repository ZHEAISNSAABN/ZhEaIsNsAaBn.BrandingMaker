"""Shapes with real curves, and the operations that combine them.

`a | b` joins, `a - b` cuts, `a & b` keeps the overlap. Every result
is cleaned: points sit on the outer edges of curves, straight runs are
one line, and nothing is ever approximated with short straight pieces.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Sequence
from typing import Any

import booleanOperations
import numpy as np
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.pointPen import PointToSegmentPen, SegmentToPointPen

from .bezier import (Point, Segment, direction_at, fit, length, missing_extremes, point_at,
                     smooth_closed, smooth_open, split_at_extremes, swept)

Contour = list[Segment]
ROUND = 0.5522847498
TINY = 0.05


class _Outline:
    """One contour in the form booleanOperations expects."""

    def __init__(self, contour: Contour) -> None:
        self.contour = contour

    def __len__(self) -> int:
        return len(self.contour)

    def draw(self, pen: Any) -> None:
        _draw_contour(self.contour, pen)

    def drawPoints(self, pen: Any) -> None:  # name set by booleanOperations
        self.draw(SegmentToPointPen(pen))


def _draw_contour(contour: Contour, pen: Any) -> None:
    pen.moveTo(contour[0][0])
    for segment in contour:
        if len(segment) == 2:
            pen.lineTo(segment[1])
        else:
            pen.curveTo(*segment[1:])
    pen.closePath()


class ShapePen:
    """Collects any fontTools drawing as contours of lines and cubics."""

    def __init__(self) -> None:
        self.contours: list[Contour] = []
        self._start: Point = (0.0, 0.0)
        self._at: Point = (0.0, 0.0)
        self._open: Contour = []

    def _add(self, *points: Any) -> None:
        segment = (self._at, *((float(x), float(y)) for x, y in points))
        self._at = segment[-1]
        if length(segment) > 1e-6:
            self._open.append(segment)

    def moveTo(self, point: Any) -> None:
        self.endPath()
        self._start = self._at = (float(point[0]), float(point[1]))

    def lineTo(self, point: Any) -> None:
        self._add(point)

    def curveTo(self, *points: Any) -> None:
        self._add(*points)

    def qCurveTo(self, *points: Any) -> None:
        if points[-1] is None:  # TrueType loop without an on-curve point
            first, last = points[0], points[-2]
            self.moveTo(((first[0] + last[0]) / 2, (first[1] + last[1]) / 2))
            points = (*points[:-1], self._start)
        for handle, end in decomposeQuadraticSegment(points):
            start = self._at
            self._add(*(tuple(p[k] + 2 / 3 * (handle[k] - p[k]) for k in (0, 1))
                        for p in (start, end)), end)

    def closePath(self) -> None:
        if self._open and math.dist(self._at, self._start) > 1e-6:
            self._add(self._start)
        self.endPath()

    def endPath(self) -> None:
        if self._open:
            self.contours.append(self._open)
        self._open = []


def _same_line(a: Segment, b: Segment) -> bool:
    if len(a) != 2 or len(b) != 2:
        return False
    first, second = direction_at(a, 1), direction_at(b, 0)
    return first[0] * second[0] + first[1] * second[1] > 0.9999995


def _snap(contour: Contour) -> Contour:
    """Drop specks and keep neighbours joined exactly."""
    kept = [segment for segment in contour if length(segment) > TINY]
    if len(kept) < 2:
        return kept
    joined: Contour = []
    for index, segment in enumerate(kept):
        start = kept[index - 1][-1]
        joined.append((start, *segment[1:]))
    return joined


def _merge_lines(contour: Contour) -> Contour:
    merged: Contour = []
    for segment in contour:
        if merged and _same_line(merged[-1], segment):
            merged[-1] = (merged[-1][0], segment[1])
        else:
            merged.append(segment)
    if len(merged) > 2 and _same_line(merged[-1], merged[0]):
        last = merged.pop()
        merged[0] = (last[0], merged[0][1])
    return merged


def _smooth_join(a: Segment, b: Segment) -> bool:
    first, second = direction_at(a, 1), direction_at(b, 0)
    return first[0] * second[0] + first[1] * second[1] > 0.9995


def _as_one(a: Segment, b: Segment, tolerance: float) -> Segment | None:
    """The single curve that replaces two, when nobody could tell."""
    if len(a) != 4 or len(b) != 4 or not _smooth_join(a, b):
        return None
    spots = [(a, i / 24) for i in range(25)] + [(b, i / 24) for i in range(1, 25)]
    found = fit(np.array([point_at(s, t) for s, t in spots]),
                np.array([direction_at(s, t) for s, t in spots]), tolerance)
    if len(found) != 1 or len(found[0]) != 4 or missing_extremes(found[0], tolerance):
        return None
    return (a[0], found[0][1], found[0][2], b[-1])


def _lighten(contour: Contour) -> Contour:
    """Join crowded points: fewer points, same visible outline."""
    around = sum(length(s, 6) for s in contour)
    index, light = 0, list(contour)
    while len(light) > 3 and index < len(light):
        after = (index + 1) % len(light)
        crowded = min(length(light[index]), length(light[after])) < around * 0.06
        one = _as_one(light[index], light[after], around * 0.0002) if crowded else None
        if one is None:
            index += 1
            continue
        light[index] = one
        del light[after]
        index = max(0, index - 2)
    return light


class Shape:
    """A filled shape made of closed contours."""

    def __init__(self, contours: Iterable[Contour] = ()) -> None:
        self.contours = [list(contour) for contour in contours if contour]

    # -- combining ------------------------------------------------------
    def _combine(self, other: Shape, operation: Callable[..., Any]) -> Shape:
        pen = ShapePen()
        operation([_Outline(c) for c in self.contours],
                  [_Outline(c) for c in other.contours], PointToSegmentPen(pen))
        return Shape(pen.contours).clean()

    def merged(self) -> Shape:
        """Overlapping contours become one outline."""
        if not self.contours:
            return Shape()
        pen = ShapePen()
        booleanOperations.union([_Outline(c) for c in self.contours], PointToSegmentPen(pen))
        return Shape(pen.contours).clean()

    def __or__(self, other: Shape) -> Shape:
        return Shape([*self.merged().contours, *other.merged().contours]).merged()

    def __sub__(self, other: Shape) -> Shape:
        if not other.contours:
            return self.merged()
        return self.merged()._combine(other.merged(), booleanOperations.difference)

    def __and__(self, other: Shape) -> Shape:
        if not self.contours or not other.contours:
            return Shape()
        return self.merged()._combine(other.merged(), booleanOperations.intersection)

    def clean(self) -> Shape:
        """Points on extremes, no specks, one line per straight run."""
        cleaned = []
        for contour in self.contours:
            pieces = [piece for segment in _snap(contour) for piece in split_at_extremes(segment)]
            pieces = _lighten(_merge_lines(_snap(pieces)))
            if len(pieces) > 1:
                cleaned.append(pieces)
        return Shape(cleaned)

    # -- moving ---------------------------------------------------------
    def _map(self, change: Callable[[Point], Point]) -> Shape:
        return Shape([[tuple(change(p) for p in segment) for segment in contour]
                      for contour in self.contours])

    def move(self, dx: float = 0, dy: float = 0) -> Shape:
        return self._map(lambda p: (p[0] + dx, p[1] + dy))

    def scale(self, x: float, y: float | None = None, around: Point | None = None) -> Shape:
        cx, cy = around or self.center
        sy = x if y is None else y
        moved = self._map(lambda p: (cx + (p[0] - cx) * x, cy + (p[1] - cy) * sy))
        return moved._reversed() if x * sy < 0 else moved

    def rotate(self, degrees: float, around: Point | None = None) -> Shape:
        """Clockwise on screen."""
        cx, cy = around or self.center
        cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        return self._map(lambda p: (cx + (p[0] - cx) * cos - (p[1] - cy) * sin,
                                    cy + (p[0] - cx) * sin + (p[1] - cy) * cos)).clean()

    def slant(self, degrees: float) -> Shape:
        """Lean to the right, standing on the bottom edge."""
        base, lean = self.bounds[3], math.tan(math.radians(degrees))
        return self._map(lambda p: (p[0] + (base - p[1]) * lean, p[1])).clean()

    def mirror(self, x: float | None = None) -> Shape:
        """Flip left to right around a vertical line."""
        line = self.center[0] if x is None else x
        return self._map(lambda p: (2 * line - p[0], p[1]))._reversed()

    def flip(self, y: float | None = None) -> Shape:
        """Flip top to bottom around a horizontal line."""
        line = self.center[1] if y is None else y
        return self._map(lambda p: (p[0], 2 * line - p[1]))._reversed()

    def _reversed(self) -> Shape:
        return Shape([[tuple(reversed(segment)) for segment in reversed(contour)]
                      for contour in self.contours])

    def fit(self, x: float, y: float, width: float, height: float) -> Shape:
        """Scale to fill a box without stretching, centred in it."""
        left, top, right, bottom = self.bounds
        size = min(width / ((right - left) or 1), height / ((bottom - top) or 1))
        scaled = self.scale(size, around=(left, top))
        cx, cy = scaled.center
        return scaled.move(x + width / 2 - cx, y + height / 2 - cy)

    def at(self, x: float, y: float) -> Shape:
        """Centre the shape's box on a point."""
        cx, cy = self.center
        return self.move(x - cx, y - cy)

    # -- measuring ------------------------------------------------------
    @property
    def bounds(self) -> tuple[float, float, float, float]:
        ends = [p for contour in self.contours for segment in contour
                for piece in split_at_extremes(segment, 0) for p in (piece[0], piece[-1])]
        if not ends:
            return (0.0, 0.0, 0.0, 0.0)
        xs, ys = zip(*ends)
        return (min(xs), min(ys), max(xs), max(ys))

    @property
    def width(self) -> float:
        return self.bounds[2] - self.bounds[0]

    @property
    def height(self) -> float:
        return self.bounds[3] - self.bounds[1]

    @property
    def center(self) -> Point:
        left, top, right, bottom = self.bounds
        return ((left + right) / 2, (top + bottom) / 2)

    @property
    def points(self) -> int:
        return sum(len(contour) for contour in self.contours)

    @property
    def area(self) -> float:
        """Filled area, exact; holes count against it."""
        return abs(sum(swept(s) for contour in self.contours for s in contour))

    def draw(self, pen: Any) -> None:
        for contour in self.contours:
            _draw_contour(contour, pen)


# --- basic shapes ------------------------------------------------------

def ellipse(cx: float, cy: float, rx: float, ry: float) -> Shape:
    kx, ky = rx * ROUND, ry * ROUND
    top, right, bottom, left = (cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)
    return Shape([[
        (top, (cx + kx, cy - ry), (cx + rx, cy - ky), right),
        (right, (cx + rx, cy + ky), (cx + kx, cy + ry), bottom),
        (bottom, (cx - kx, cy + ry), (cx - rx, cy + ky), left),
        (left, (cx - rx, cy - ky), (cx - kx, cy - ry), top)]])


def circle(cx: float, cy: float, r: float) -> Shape:
    return ellipse(cx, cy, r, r)


def rect(x: float, y: float, width: float, height: float, radius: float = 0) -> Shape:
    corners = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
    return polygon(corners, min(radius, width / 2, height / 2))


def _rounded_corner(before: Point, corner: Point, after: Point, radius: float) -> Segment:
    ahead = direction_at((corner, after), 0)
    back = direction_at((corner, before), 0)
    cos = max(-1.0, min(1.0, ahead[0] * back[0] + ahead[1] * back[1]))
    inner = math.acos(cos)
    cut = radius / math.tan(inner / 2)
    cut = min(cut, math.dist(before, corner) / 2, math.dist(corner, after) / 2)
    turn = math.pi - inner
    handle = 4 / 3 * math.tan(turn / 4) * cut * math.tan(inner / 2)
    start = (corner[0] + back[0] * cut, corner[1] + back[1] * cut)
    end = (corner[0] + ahead[0] * cut, corner[1] + ahead[1] * cut)
    return (start, (start[0] - back[0] * handle, start[1] - back[1] * handle),
            (end[0] - ahead[0] * handle, end[1] - ahead[1] * handle), end)


def polygon(points: Sequence[Point], radius: float = 0) -> Shape:
    """Straight sides, optionally with evenly rounded corners."""
    count = len(points)
    if count < 3:
        raise ValueError("a polygon needs at least 3 points")
    if radius <= 0:
        return Shape([[(points[k], points[(k + 1) % count]) for k in range(count)]]).clean()
    corners = [_rounded_corner(points[k - 1], points[k], points[(k + 1) % count], radius)
               for k in range(count)]
    contour: Contour = []
    for index, corner in enumerate(corners):
        contour += [corner, (corner[-1], corners[(index + 1) % count][0])]
    return Shape([contour]).clean()


# --- free curves -------------------------------------------------------

class Node:
    """A point on a free curve.

    corner(x, y)      the line may turn sharply here
    toward(x, y, a)   smooth, leaving in direction a (degrees: 0 right,
                      90 down, 180 left, 270 up)
    a plain (x, y)    smooth, direction chosen for you
    """

    def __init__(self, x: float, y: float, kind: str, angle: float = 0) -> None:
        self.at = (float(x), float(y))
        self.kind = kind
        self.angle = math.radians(angle)


def corner(x: float, y: float) -> Node:
    return Node(x, y, "corner")


def toward(x: float, y: float, degrees: float) -> Node:
    return Node(x, y, "toward", degrees)


def _nodes(points: Sequence[Any]) -> list[Node]:
    return [p if isinstance(p, Node) else Node(p[0], p[1], "smooth") for p in points]


def _runs(nodes: list[Node]) -> list[list[Node]]:
    """Pieces between nodes that fix a corner or a direction."""
    runs, current = [], [nodes[0]]
    for node in nodes[1:]:
        current.append(node)
        if node.kind != "smooth":
            runs.append(current)
            current = [node]
    if len(current) > 1:
        runs.append(current)
    return runs


def _run_segments(run: list[Node]) -> list[Segment]:
    first, last = run[0], run[-1]
    return smooth_open([node.at for node in run],
                       first.angle if first.kind == "toward" else None,
                       last.angle if last.kind == "toward" else None)


def line_through(points: Sequence[Any]) -> list[Segment]:
    """An open line through points; the centre line for `stroke`."""
    return [s for run in _runs(_nodes(points)) for s in _run_segments(run)]


def curve(points: Sequence[Any]) -> Shape:
    """A closed shape that passes smoothly through every point."""
    nodes = _nodes(points)
    if len(nodes) < 3:
        raise ValueError("a closed curve needs at least 3 points")
    fixed = next((i for i, node in enumerate(nodes) if node.kind != "smooth"), None)
    if fixed is None:
        return Shape([smooth_closed([node.at for node in nodes])]).clean()
    turned = nodes[fixed:] + nodes[:fixed + 1]
    return Shape([[s for run in _runs(turned) for s in _run_segments(run)]]).clean()


# --- strokes with real curved edges ------------------------------------

def _slopes(steps: list[float], rises: list[float]) -> list[float]:
    """Slope at each width so that swelling never shows a corner."""
    inner = [0.0 if a * b <= 0 else 3 * (h + k) / ((2 * k + h) / a + (k + 2 * h) / b)
             for h, k, a, b in zip(steps, steps[1:], rises, rises[1:])]
    return [rises[0] if len(rises) == 1 else 0.0, *inner, rises[-1] if len(rises) == 1 else 0.0]


def _width_at(widths: Any, t: float) -> float:
    """Width along the line; between given widths it changes smoothly."""
    if isinstance(widths, (int, float)):
        return float(widths)
    places, values = zip(*sorted(widths))
    if len(places) < 2 or t <= places[0]:
        return float(values[0])
    if t >= places[-1]:
        return float(values[-1])
    steps = [b - a for a, b in zip(places, places[1:])]
    slopes = _slopes(steps, [(b - a) / h for a, b, h in zip(values, values[1:], steps)])
    k = next(i for i in range(len(steps)) if t <= places[i + 1])
    u = (t - places[k]) / steps[k]
    return float((1 + 2 * u) * (1 - u) ** 2 * values[k] + u * (1 - u) ** 2 * steps[k] * slopes[k]
                 + u * u * (3 - 2 * u) * values[k + 1] + u * u * (u - 1) * steps[k] * slopes[k + 1])


def _edge(run: list[Segment], sizes: Callable[[float], float], side: int) -> list[Segment]:
    """One side of a smooth run, fitted with few curves."""
    lengths = [length(s) for s in run]
    total, done = sum(lengths) or 1.0, 0.0
    edge: list[Segment] = []
    for segment, size in zip(run, lengths):
        steps = 48
        rows = []
        for index in range(steps + 1):
            t = index / steps
            x, y = point_at(segment, t)
            dx, dy = direction_at(segment, t)
            half = sizes((done + size * t) / total) / 2 * side
            rows.append((x - dy * half, y + dx * half))
        points = np.array(rows)
        if len(segment) == 2 and sizes(done / total) == sizes((done + size) / total):
            edge.append((rows[0], rows[-1]))
        else:
            travel = np.gradient(points, axis=0, edge_order=2)
            sizes_of = np.linalg.norm(travel, axis=1, keepdims=True)
            sizes_of[sizes_of < 1e-12] = 1
            edge += fit(points, travel / sizes_of, max(0.02, total * 0.0004))
        done += size
    return edge


def _ribbon(run: list[Segment], sizes: Callable[[float], float], round_ends: bool,
            closed: bool) -> Shape:
    left, right = _edge(run, sizes, -1), _edge(run, sizes, 1)
    back = [tuple(reversed(s)) for s in reversed(right)]
    if closed:
        return Shape([left, back]).clean()
    contour = [*left, (left[-1][-1], back[0][0]), *back, (back[-1][-1], left[0][0])]
    shape = Shape([contour]).clean()
    if round_ends:
        for point, t in ((run[0][0], 0.0), (run[-1][-1], 1.0)):
            if sizes(t) > 0.1:
                shape = shape | circle(point[0], point[1], sizes(t) / 2)
    return shape


def _smooth_runs(line: list[Segment]) -> list[list[Segment]]:
    runs = [[line[0]]]
    for before, after in zip(line, line[1:]):
        a, b = direction_at(before, 1), direction_at(after, 0)
        if a[0] * b[0] + a[1] * b[1] > 0.9998:
            runs[-1].append(after)
        else:
            runs.append([after])
    return runs


def _miter(at: Point, before: Point, after: Point, half: float) -> Shape:
    """Fill the outer corner where two strokes meet."""
    cross = before[0] * after[1] - before[1] * after[0]
    dot = before[0] * after[0] + before[1] * after[1]
    side = -1 if cross > 0 else 1
    a = (at[0] - before[1] * half * side, at[1] + before[0] * half * side)
    b = (at[0] - after[1] * half * side, at[1] + after[0] * half * side)
    if dot < -0.75:  # very sharp: a full spike would stick out
        return polygon([at, a, b])
    reach = half * math.tan(math.acos(max(-1.0, min(1.0, dot))) / 2)
    return polygon([at, a, (a[0] + before[0] * reach, a[1] + before[1] * reach), b])


def _joint(before: Segment, after: Segment, half: float, joins: str) -> Shape:
    at = before[-1]
    if joins == "round":
        return circle(at[0], at[1], half)
    return _miter(at, direction_at(before, 1), direction_at(after, 0), half)


def _jointed(runs: list[list[Segment]], width: Any, ends: str, joins: str, closed: bool) -> Shape:
    """Smooth pieces of a stroke, put together at their corners."""
    sizes = [sum(length(s) for s in run) for run in runs]
    total, done, result = sum(sizes) or 1.0, 0.0, Shape()
    for index, (run, size) in enumerate(zip(runs, sizes)):
        def here(t: float, start: float = done, size: float = size) -> float:
            return _width_at(width, (start + size * t) / total)

        result = result | _ribbon(run, here, ends == "round" and len(runs) == 1, False)
        done += size
        if index + 1 < len(runs) or closed:
            half = _width_at(width, done / total) / 2
            result = result | _joint(run[-1], runs[(index + 1) % len(runs)][0], half, joins)
    if ends == "round" and len(runs) > 1 and not closed:
        for at, t in ((runs[0][0][0], 0), (runs[-1][-1][-1], 1)):
            result = result | circle(at[0], at[1], _width_at(width, t) / 2)
    return result


def stroke(points: Sequence[Any], width: Any, ends: str = "flat", joins: str = "sharp",
           closed: bool = False) -> Shape:
    """A line drawn with thickness, returned as a filled outline.

    width: a number, or [(0, w), (0.5, w), (1, w)] to swell and taper.
    ends: "flat" or "round". joins: "sharp" or "round".
    """
    if ends not in ("flat", "round") or joins not in ("sharp", "round"):
        raise ValueError('ends are "flat" or "round"; joins are "sharp" or "round"')
    nodes = _nodes(points)
    if closed and all(node.kind == "smooth" for node in nodes):
        loop = smooth_closed([node.at for node in nodes])
        return _ribbon(loop, lambda t: _width_at(width, t), False, True).merged()
    line = line_through([*nodes, nodes[0]] if closed else nodes)
    return _jointed(_smooth_runs(line), width, ends, joins, closed)


def ring(cx: float, cy: float, outer: float, inner: float) -> Shape:
    return circle(cx, cy, outer) - circle(cx, cy, inner)


def join(*shapes: Shape) -> Shape:
    result = Shape()
    for shape in shapes:
        result = result | shape
    return result


def repeat(shape: Shape, count: int, around: Point) -> Shape:
    """Copies spaced evenly around a point."""
    return join(*(shape.rotate(360 / count * k, around) for k in range(count)))
