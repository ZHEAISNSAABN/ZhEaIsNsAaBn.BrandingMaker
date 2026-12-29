"""Curve maths: split, measure, fit, and smooth curves through points.

A segment is (start, end) for a line or (start, handle, handle, end)
for a curve. Units are the drawing's own; y points down as in SVG.
"""
from __future__ import annotations

import math

import numpy as np

Point = tuple[float, float]
Segment = tuple[Point, ...]


def point_at(segment: Segment, t: float) -> Point:
    points = list(segment)
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                  for a, b in zip(points, points[1:])]
    return points[0]


def direction_at(segment: Segment, t: float) -> Point:
    """Unit direction of travel; falls back when a handle has no length."""
    if len(segment) == 4:
        a, b, c, d = segment
        s = 1 - t
        x, y = (3 * (s * s * (b[k] - a[k]) + 2 * s * t * (c[k] - b[k])
                     + t * t * (d[k] - c[k])) for k in (0, 1))
        size = math.hypot(x, y)
        if size > 1e-9:
            return (x / size, y / size)
        step = 1e-3
        near, far = max(0.0, t - step), min(1.0, t + step)
        a, b = point_at(segment, near), point_at(segment, far)
    else:
        a, b = segment
    size = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / size, (b[1] - a[1]) / size)


def split(segment: Segment, t: float) -> tuple[Segment, Segment]:
    left, right = [segment[0]], [segment[-1]]
    points = list(segment)
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                  for a, b in zip(points, points[1:])]
        left.append(points[0])
        right.append(points[-1])
    return tuple(left), tuple(reversed(right))


def length(segment: Segment, steps: int = 16) -> float:
    if len(segment) == 2:
        return math.dist(segment[0], segment[1])
    points = [point_at(segment, i / steps) for i in range(steps + 1)]
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def swept(segment: Segment) -> float:
    """Signed area between the origin and the piece (exact, by Green)."""
    if len(segment) == 2:
        (x0, y0), (x1, y1) = segment
        return (x0 * y1 - x1 * y0) / 2
    a, b, c, d = segment
    total = 0.0
    for t, weight in ((0.5 - math.sqrt(0.15), 5 / 18), (0.5, 8 / 18), (0.5 + math.sqrt(0.15), 5 / 18)):
        x, y = point_at(segment, t)
        s = 1 - t
        dx, dy = (3 * (s * s * (b[k] - a[k]) + 2 * s * t * (c[k] - b[k]) + t * t * (d[k] - c[k]))
                  for k in (0, 1))
        total += weight * (x * dy - y * dx) / 2
    return total


def _axis_turns(a: float, b: float, c: float, d: float) -> list[float]:
    """Where a curve stops moving along one axis."""
    qa, qb, qc = -a + 3 * b - 3 * c + d, 2 * (a - 2 * b + c), b - a
    if abs(qa) < 1e-9:
        return [-qc / qb] if abs(qb) > 1e-9 else []
    root = qb * qb - 4 * qa * qc
    if root < 0:
        return []
    return [(-qb + sign * math.sqrt(root)) / (2 * qa) for sign in (1, -1)]


def missing_extremes(segment: Segment, tolerance: float) -> list[float]:
    """Positions where the curve bulges past both of its end points."""
    if len(segment) != 4:
        return []
    found = []
    for axis in (0, 1):
        for t in _axis_turns(*(p[axis] for p in segment)):
            if not 0.001 < t < 0.999:
                continue
            reach = point_at(segment, t)[axis]
            low, high = sorted((segment[0][axis], segment[3][axis]))
            if reach < low - tolerance or reach > high + tolerance:
                found.append(t)
    return sorted(set(found))


def split_at_extremes(segment: Segment, tolerance: float = 0.05) -> list[Segment]:
    pieces, done = [], 0.0
    rest = segment
    for t in missing_extremes(segment, tolerance):
        local = (t - done) / (1 - done)
        if not 0.001 < local < 0.999:
            continue
        head, rest = split(rest, local)
        pieces.append(head)
        done = t
    return [*pieces, rest]


# --- smooth curves through points (Hobby's method, as in METAFONT) -----

def _wrap(angle: float) -> float:
    return math.remainder(angle, 2 * math.pi)


def _reach(theta: float, phi: float) -> float:
    top = 2 + math.sqrt(2) * (math.sin(theta) - math.sin(phi) / 16) * (
        math.sin(phi) - math.sin(theta) / 16) * (math.cos(theta) - math.cos(phi))
    return top / (3 * (1 + (math.sqrt(5) - 1) / 2 * math.cos(theta)
                       + (3 - math.sqrt(5)) / 2 * math.cos(phi)))


def _hobby_piece(a: Point, b: Point, theta: float, phi: float) -> Segment:
    start, end = complex(*a), complex(*b)
    chord = end - start
    first = start + chord * np.exp(1j * theta) * _reach(theta, phi)
    second = end - chord * np.exp(-1j * phi) * _reach(phi, theta)
    return (a, (float(first.real), float(first.imag)),
            (float(second.real), float(second.imag)), b)


def _chords(points: list[Point]) -> tuple[list[float], list[float]]:
    pairs = list(zip(points, points[1:]))
    return ([math.dist(a, b) for a, b in pairs],
            [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in pairs])


def smooth_open(points: list[Point], start_angle: float | None = None,
                end_angle: float | None = None) -> list[Segment]:
    """Smooth curve through points; end directions in radians, or free."""
    if len(points) == 2 and start_angle is None and end_angle is None:
        return [(points[0], points[1])]
    lengths, angles = _chords(points)
    last = len(points) - 1
    turns = [0.0] + [_wrap(angles[k] - angles[k - 1]) for k in range(1, last)] + [0.0]
    left, right = np.zeros((last + 1, last + 1)), np.zeros(last + 1)
    left[0, 0] = left[last, last] = 1
    if start_angle is not None:
        right[0] = _wrap(start_angle - angles[0])
    else:
        left[0, 1], right[0] = 1, -turns[1]
    if end_angle is not None:
        right[last] = _wrap(end_angle - angles[-1])
    else:
        left[last, last - 1] = 1
    for k in range(1, last):
        back, ahead = 1 / lengths[k - 1], 1 / lengths[k]
        left[k, k - 1:k + 2] = (back, 2 * back + 2 * ahead, ahead)
        right[k] = -2 * back * turns[k] - ahead * turns[k + 1]
    theta = np.linalg.solve(left, right)
    return [_hobby_piece(points[k], points[k + 1], float(theta[k]),
                         float(-turns[k + 1] - theta[k + 1]))
            for k in range(last)]


def smooth_closed(points: list[Point]) -> list[Segment]:
    count = len(points)
    lengths, angles = _chords([*points, points[0]])
    turns = [_wrap(angles[k] - angles[k - 1]) for k in range(count)]
    left, right = np.zeros((count, count)), np.zeros(count)
    for k in range(count):
        after = (k + 1) % count
        back, ahead = 1 / lengths[k - 1], 1 / lengths[k]
        left[k, k - 1] += back
        left[k, k] += 2 * back + 2 * ahead
        left[k, after] += ahead
        right[k] = -2 * back * turns[k] - ahead * turns[after]
    theta = np.linalg.solve(left, right)
    return [_hobby_piece(points[k], points[(k + 1) % count], float(theta[k]),
                         float(-turns[(k + 1) % count] - theta[(k + 1) % count]))
            for k in range(count)]


# --- fit few curves to many sampled points (Schneider) -----------------

def _least_squares(points: np.ndarray, u: np.ndarray, start: np.ndarray,
                   end: np.ndarray) -> np.ndarray:
    first, last = points[0], points[-1]
    b0, b1 = (1 - u) ** 3, 3 * u * (1 - u) ** 2
    b2, b3 = 3 * u * u * (1 - u), u ** 3
    a1, a2 = np.outer(b1, start), np.outer(b2, end)
    gap = points - np.outer(b0 + b1, first) - np.outer(b2 + b3, last)
    square = np.array([[np.sum(a1 * a1), np.sum(a1 * a2)],
                       [np.sum(a1 * a2), np.sum(a2 * a2)]])
    side = np.array([np.sum(a1 * gap), np.sum(a2 * gap)])
    chord = float(np.linalg.norm(last - first))
    reach = [chord / 3, chord / 3]
    if abs(np.linalg.det(square)) > 1e-12:
        solved = np.linalg.solve(square, side)
        if min(solved) > chord * 1e-3:
            reach = [float(solved[0]), float(solved[1])]
    return np.array([first, first + start * reach[0], last + end * reach[1], last])


def _on_curve(curve: np.ndarray, u: np.ndarray) -> np.ndarray:
    weights = np.stack([(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3], 1)
    return np.asarray(weights @ curve)


def _improve(curve: np.ndarray, points: np.ndarray, u: np.ndarray) -> np.ndarray:
    first = 3 * (curve[1:] - curve[:-1])
    second = 2 * (first[1:] - first[:-1])
    speed = np.stack([(1 - u) ** 2, 2 * u * (1 - u), u * u], 1) @ first
    bend = np.stack([1 - u, u], 1) @ second
    gap = _on_curve(curve, u) - points
    bottom = np.sum(speed * speed, 1) + np.sum(gap * bend, 1)
    bottom[np.abs(bottom) < 1e-12] = 1e-12
    return np.asarray(np.clip(u - np.sum(gap * speed, 1) / bottom, 0, 1))


def _segment(rows: np.ndarray) -> Segment:
    return tuple((float(x), float(y)) for x, y in rows)


def fit(points: np.ndarray, directions: np.ndarray, tolerance: float) -> list[Segment]:
    """Fewest curves that follow the points; directions are unit travel."""
    steps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    total = float(steps.sum())
    if len(points) < 3 or total < 1e-9:
        return [_segment(points[[0, -1]])]
    u = np.concatenate([[0], np.cumsum(steps) / total])
    curve = _least_squares(points, u, directions[0], -directions[-1])
    worst, where = np.inf, len(points) // 2
    for _ in range(12):
        miss = np.linalg.norm(_on_curve(curve, u) - points, axis=1)
        worst, where = float(miss.max()), int(miss.argmax())
        if worst <= tolerance:
            return [_segment(curve)]
        u = _improve(curve, points, u)
        curve = _least_squares(points, u, directions[0], -directions[-1])
    middle = min(max(where, 2), len(points) - 3)
    if len(points) < 6:
        return [_segment(curve)]
    return (fit(points[:middle + 1], directions[:middle + 1], tolerance)
            + fit(points[middle:], directions[middle:], tolerance))
