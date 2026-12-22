"""Deterministic cubic Bezier ribbon/path builder (stdlib only).

Hero-form construction: a centreline of cubic Bezier segments with a width
profile becomes a closed ribbon outline; gradient stops give volume/light.
This rebuilds a selected explored form as clean vector geometry. It does not
invent the form, render pixels, or judge quality.
"""

import itertools
import math


def cubic_point(p0, p1, p2, p3, t):
    """Point on cubic Bezier at t in [0, 1]."""
    if not 0.0 <= t <= 1.0:
        raise ValueError("t must be in [0, 1]")
    u = 1.0 - t
    return tuple(
        u**3 * p0[i] + 3 * u * u * t * p1[i] + 3 * u * t * t * p2[i] + t**3 * p3[i]
        for i in (0, 1)
    )


def cubic_tangent(p0, p1, p2, p3, t):
    """Derivative (direction, not normalised) at t."""
    if not 0.0 <= t <= 1.0:
        raise ValueError("t must be in [0, 1]")
    u = 1.0 - t
    return tuple(
        3 * u * u * (p1[i] - p0[i])
        + 6 * u * t * (p2[i] - p1[i])
        + 3 * t * t * (p3[i] - p2[i])
        for i in (0, 1)
    )


def _normal(tangent):
    length = math.hypot(*tangent)
    if length == 0:
        raise ValueError("degenerate tangent: control points collapse")
    return (-tangent[1] / length, tangent[0] / length)


def _width_at(profile, t):
    """Linear interpolation over [(t, width), ...] sorted by t."""
    if not profile:
        raise ValueError("width profile must not be empty")
    pts = sorted(profile)
    if any(w <= 0 for _, w in pts):
        raise ValueError("widths must be positive")
    if t <= pts[0][0]:
        return pts[0][1]
    if t >= pts[-1][0]:
        return pts[-1][1]
    for (t0, w0), (t1, w1) in itertools.pairwise(pts):
        if t0 <= t <= t1:
            return w0 + (w1 - w0) * (t - t0) / (t1 - t0) if t1 > t0 else w0
    return pts[-1][1]


def ribbon_outline(segments, width_profile, samples_per_segment=24):
    """Closed outline points for a ribbon along chained cubic segments.

    segments: [(p0, p1, p2, p3), ...]; each segment starts where the last ended.
    Returns (left_points, right_points) sampled along the centreline.
    """
    if not segments:
        raise ValueError("at least one segment required")
    if samples_per_segment < 2:
        raise ValueError("samples_per_segment must be >= 2")
    left, right = [], []
    total = len(segments)
    for index, seg in enumerate(segments):
        if index and seg[0] != segments[index - 1][3]:
            raise ValueError("segments must chain: start must equal previous end")
        for step in range(samples_per_segment + 1):
            if index and step == 0:
                continue
            t = step / samples_per_segment
            global_t = (index + t) / total
            point = cubic_point(*seg, t)
            normal = _normal(cubic_tangent(*seg, t))
            half = _width_at(width_profile, global_t) / 2.0
            left.append((point[0] + normal[0] * half, point[1] + normal[1] * half))
            right.append((point[0] - normal[0] * half, point[1] - normal[1] * half))
    return left, right


def _fmt(point):
    return f"{point[0]:.2f} {point[1]:.2f}"


def ribbon_path_d(segments, width_profile, samples_per_segment=24):
    """SVG path data: left edge forward, right edge back, closed."""
    left, right = ribbon_outline(segments, width_profile, samples_per_segment)
    points = left + right[::-1]
    return "M " + " L ".join(_fmt(p) for p in points) + " Z"


def gradient_def(gradient_id, stops, x1=0, y1=0, x2=1, y2=1):
    """SVG linearGradient element. stops: [(offset 0..1, colour), ...]."""
    if len(stops) < 2:
        raise ValueError("gradient needs at least two stops")
    for offset, _ in stops:
        if not 0.0 <= offset <= 1.0:
            raise ValueError("stop offset must be in [0, 1]")
    inner = "".join(
        f'<stop offset="{offset:.3f}" stop-color="{colour}"/>'
        for offset, colour in stops
    )
    return (
        f'<linearGradient id="{gradient_id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        f"{inner}</linearGradient>"
    )


def ribbon_svg(segments, width_profile, stops, view_box, title, samples_per_segment=24):
    """Standalone accessible SVG: gradient-filled hero ribbon path."""
    path = ribbon_path_d(segments, width_profile, samples_per_segment)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" role="img">'
        f"<title>{title}</title><defs>{gradient_def('hero', stops)}</defs>"
        f'<path d="{path}" fill="url(#hero)"/></svg>'
    )
