"""Grid-based clean SVG construction primitives (stdlib only).

Deterministic construction: the mark is built from declared geometry on a
base-unit grid, so every element is exclusive, editable, and reproducible.
This is a builder, not a designer - mechanism choice stays with the stage
modules and guards. Optical corrections are applied by the caller and
recorded; the grid documents construction, it does not prove quality.
"""

from dataclasses import dataclass, field


def _fmt(value):
    """Stable number formatting: integers bare, fractions trimmed."""
    if float(value) == int(value):
        return str(int(value))
    return f"{float(value):.3f}".rstrip("0").rstrip(".")


@dataclass
class Grid:
    """Base-unit grid. Coordinates are in units; render scales to px."""

    unit: float = 8.0
    width_units: float = 16.0
    height_units: float = 16.0

    def x(self, units):
        return units * self.unit

    def y(self, units):
        return units * self.unit

    @property
    def view_box(self):
        return f"0 0 {_fmt(self.x(self.width_units))} {_fmt(self.y(self.height_units))}"


@dataclass
class Element:
    """One constructed element. fill/stroke are colourway roles, not hex."""

    tag: str
    attrs: dict
    role: str = "primary"  # primary | secondary | accent | ground

    def render(self, colourway):
        attrs = dict(self.attrs)
        for key in ("fill", "stroke"):
            if attrs.get(key) == "role":
                attrs[key] = colourway[self.role]
        rendered = " ".join(f'{k}="{v}"' for k, v in attrs.items())
        return f"<{self.tag} {rendered}/>"


# Colourways: role -> paint. One-colour and reversed are construction
# proofs, not afterthoughts (black-and-white first is a house rule).
COLOURWAYS = {
    "one-colour": {
        "primary": "#000000",
        "secondary": "#000000",
        "accent": "#000000",
        "ground": "none",
    },
    "reversed": {
        "primary": "#ffffff",
        "secondary": "#ffffff",
        "accent": "#ffffff",
        "ground": "#000000",
    },
}


def colourway(primary, secondary=None, accent=None, ground="none"):
    return {
        "primary": primary,
        "secondary": secondary or primary,
        "accent": accent or primary,
        "ground": ground,
    }


@dataclass
class Mark:
    """A constructed mark: grid + elements + declared stroke/gap rules."""

    grid: Grid
    elements: list = field(default_factory=list)
    stroke_units: float = 1.0
    min_gap_units: float = 0.5

    def _stroke(self):
        return _fmt(self.grid.x(self.stroke_units))

    def rect(self, x, y, w, h, role="primary", rx=0.0):
        attrs = {
            "x": _fmt(self.grid.x(x)),
            "y": _fmt(self.grid.y(y)),
            "width": _fmt(self.grid.x(w)),
            "height": _fmt(self.grid.y(h)),
            "fill": "role",
        }
        if rx:
            attrs["rx"] = _fmt(self.grid.x(rx))
        self.elements.append(Element("rect", attrs, role))
        return self

    def circle(self, cx, cy, r, role="primary", filled=True):
        attrs = {
            "cx": _fmt(self.grid.x(cx)),
            "cy": _fmt(self.grid.y(cy)),
            "r": _fmt(self.grid.x(r)),
            "fill": "role" if filled else "none",
        }
        if not filled:
            attrs["stroke"] = "role"
            attrs["stroke-width"] = self._stroke()
        self.elements.append(Element("circle", attrs, role))
        return self

    def line(self, x1, y1, x2, y2, role="primary"):
        attrs = {
            "x1": _fmt(self.grid.x(x1)),
            "y1": _fmt(self.grid.y(y1)),
            "x2": _fmt(self.grid.x(x2)),
            "y2": _fmt(self.grid.y(y2)),
            "stroke": "role",
            "stroke-width": self._stroke(),
            "stroke-linecap": "square",
        }
        self.elements.append(Element("line", attrs, role))
        return self

    def polygon(self, points, role="primary", filled=True):
        pts = " ".join(
            f"{_fmt(self.grid.x(px))},{_fmt(self.grid.y(py))}" for px, py in points
        )
        attrs = {"points": pts, "fill": "role" if filled else "none"}
        if not filled:
            attrs["stroke"] = "role"
            attrs["stroke-width"] = self._stroke()
            attrs["stroke-linejoin"] = "miter"
        self.elements.append(Element("polygon", attrs, role))
        return self

    def path(self, commands, role="primary", filled=True):
        """commands: list of (letter, [unit coords...]) e.g. ("M", [2, 2]), ("L", [6, 2]), ("Z", [])."""
        parts = []
        for letter, coords in commands:
            scaled = [_fmt(self.grid.x(c)) for c in coords]
            parts.append(letter + " ".join(scaled))
        attrs = {"d": " ".join(parts), "fill": "role" if filled else "none"}
        if not filled:
            attrs["stroke"] = "role"
            attrs["stroke-width"] = self._stroke()
        self.elements.append(Element("path", attrs, role))
        return self

    def validate(self):
        """Declared-rule checks only: stroke/gap floors, element count.

        Returns warnings; survival at 16/32px is proven by rendering and
        the checkers, not by this declaration."""
        warnings = []
        if not self.elements:
            warnings.append("empty mark: no constructed elements")
        if self.stroke_units < self.min_gap_units:
            warnings.append(
                "stroke thinner than declared min gap: likely to close up small"
            )
        if len(self.elements) > 24:
            warnings.append("many elements: detail-soup risk, justify or simplify")
        return warnings

    def render(self, colourway_name="one-colour", colourway_map=None, title=None):
        paint = colourway_map or COLOURWAYS[colourway_name]
        body = "".join(el.render(paint) for el in self.elements)
        ground = ""
        if paint.get("ground") not in (None, "none"):
            ground = (
                f'<rect width="{_fmt(self.grid.x(self.grid.width_units))}" '
                f'height="{_fmt(self.grid.y(self.grid.height_units))}" fill="{paint["ground"]}"/>'
            )
        label = f"<title>{title}</title>" if title else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{self.grid.view_box}" '
            f'role="img">{label}{ground}{body}</svg>'
        )
