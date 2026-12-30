"""Artwork: coloured shapes, written as SVG and read back.

Reading works on any SVG, so logos made elsewhere are measured with
the same ruler.
"""
from __future__ import annotations

import io
import math
import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from xml.etree import ElementTree

import resvg_py
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib import SVGPath
from PIL import Image

from .shapes import Shape, ShapePen

SVG = "{http://www.w3.org/2000/svg}"
HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
DRAWN = ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line")
Box = tuple[float, float, float, float]


def channels(colour: str) -> tuple[int, int, int]:
    code = colour.lstrip("#")
    if len(code) == 3:
        code = "".join(c * 2 for c in code)
    return (int(code[:2], 16), int(code[2:4], 16), int(code[4:6], 16))


def lightness(colour: str) -> float:
    """Relative luminance (WCAG): 0 black, 1 white."""
    parts = [c / 255 for c in channels(colour)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(one: str, two: str) -> float:
    high, low = sorted((lightness(one), lightness(two)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def number(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".") if value else "0"


def path_data(shape: Shape) -> str:
    pen = SVGPathPen(None, ntos=number)
    shape.draw(pen)
    return str(pen.getCommands())


@dataclass
class Layer:
    shape: Shape
    colour: str
    kind: str = "shape"


class Art:
    """Layers from back to front. `lettering=True` marks font outlines."""

    def __init__(self) -> None:
        self.layers: list[Layer] = []

    def add(self, shape: Shape, colour: str = "#111111", lettering: bool = False) -> Art:
        if not HEX.match(colour):
            raise ValueError(f"write colours as #rrggbb, not {colour!r}")
        if not shape.contours:
            raise ValueError("this shape is empty; nothing would be drawn")
        self.layers.append(Layer(shape, colour.lower(), "type" if lettering else "shape"))
        return self

    def put(self, other: Art, dx: float = 0, dy: float = 0, scale: float = 1) -> Art:
        """Place another piece of artwork, scaled from its top left."""
        left, top, _, _ = other.bounds
        for layer in other.layers:
            shape = layer.shape.scale(scale, around=(left, top)).move(dx - left, dy - top)
            self.layers.append(Layer(shape, layer.colour, layer.kind))
        return self

    @property
    def bounds(self) -> Box:
        if not self.layers:
            return (0.0, 0.0, 0.0, 0.0)
        boxes = [layer.shape.bounds for layer in self.layers]
        return (min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))

    @property
    def colours(self) -> list[str]:
        return list(dict.fromkeys(layer.colour for layer in self.layers))

    def one_colour(self, colour: str) -> Art:
        """Every layer in one colour; near-white layers become holes."""
        everything = Shape()
        for layer in self.layers:
            everything = everything - layer.shape if lightness(layer.colour) > 0.9 \
                else everything | layer.shape
        return Art().add(everything, colour)

    def painted(self, colour: str) -> Art:
        """The same layers, each in one colour; letters stay letters."""
        art = Art()
        art.layers = [Layer(layer.shape, colour, layer.kind) for layer in self.layers]
        return art

    def svg(self, margin: float = 0.0, title: str = "") -> str:
        """margin: empty space on each side, as a share of the height."""
        left, top, right, bottom = self.bounds
        space = (bottom - top) * margin
        box = " ".join(number(v) for v in (left - space, top - space, right - left + 2 * space,
                                            bottom - top + 2 * space))
        name = f"<title>{_escape(title)}</title>" if title else ""
        paths = "".join(f'<path data-kind="{layer.kind}" fill="{layer.colour}" '
                        f'd="{path_data(layer.shape)}"/>' for layer in self.layers)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{name}{paths}</svg>\n'


def _escape(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@dataclass
class Part:
    """One drawn element of an SVG file."""
    shape: Shape
    fill: str
    outlined: bool
    kind: str


@dataclass
class Drawing:
    """What an SVG file really contains."""
    box: Box
    parts: list[Part]
    forbidden: list[str]


def parse(svg: str) -> ElementTree.Element:
    if "<!DOCTYPE" in svg or "<!ENTITY" in svg:
        raise ValueError("the file declares a document type; logos never need one")
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError as error:
        raise ValueError(f"not a readable SVG: {error}") from error
    if root.tag not in ("svg", SVG + "svg"):
        raise ValueError("not an SVG file")
    return root


def _style(node: ElementTree.Element, name: str) -> str:
    found = re.search(rf"(?:^|;)\s*{name}\s*:\s*([^;]+)", node.get("style") or "")
    return (found.group(1) if found else node.get(name) or "").strip()


def _box(root: ElementTree.Element) -> Box:
    values = _numbers(root.get("viewBox") or "")
    if len(values) == 4:
        x, y, width, height = values
    else:
        sizes = [re.match(r"[\d.]+", root.get(k) or "") for k in ("width", "height")]
        x, y = 0.0, 0.0
        width, height = (float(s.group()) if s else 0.0 for s in sizes)
    return (x, y, x + width, y + height)


def _walk(node: ElementTree.Element, fill: str, line: str, moves: tuple[str, ...]
          ) -> Iterator[tuple[ElementTree.Element, str, str, tuple[str, ...]]]:
    fill, line = _style(node, "fill") or fill, _style(node, "stroke") or line
    if node.get("transform"):
        moves = (*moves, str(node.get("transform")))
    name = node.tag.split("}")[-1]
    if name in ("defs", "clipPath", "mask", "symbol", "pattern", "marker"):
        return
    yield node, fill, line, moves
    for child in node:
        yield from _walk(child, fill, line, moves)


def _numbers(value: str) -> list[float]:
    return [float(n) for n in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", value)]


def _rotated(v: list[float]) -> Transform:
    x, y = (v[1], v[2]) if len(v) == 3 else (0, 0)
    return Transform().translate(x, y).rotate(math.radians(v[0])).translate(-x, -y)


TURNS: dict[str, Callable[[list[float]], Transform]] = {
    "matrix": lambda v: Transform(*v),
    "translate": lambda v: Transform().translate(*(v + [0])[:2]),
    "scale": lambda v: Transform().scale(*(v + v)[:2]),
    "rotate": _rotated,
    "skewX": lambda v: Transform().skew(math.radians(v[0]), 0),
    "skewY": lambda v: Transform().skew(0, math.radians(v[0])),
}


def _turned(name: str, v: list[float]) -> Transform:
    """One SVG transform; an unknown one is an error, not a guess."""
    if name not in TURNS or not v or (name == "matrix" and len(v) != 6):
        raise ValueError(f"cannot read the transform {name}({v})")
    return TURNS[name](v)


def _placed(moves: tuple[str, ...]) -> Transform:
    whole = Transform()
    for move in moves:
        for name, values in re.findall(r"(\w+)\s*\(([^)]*)\)", move):
            whole = whole.transform(_turned(name, _numbers(values)))
    return whole


def _outline(node: ElementTree.Element, moves: tuple[str, ...]) -> Shape:
    kept = {k: v for k, v in node.attrib.items() if k not in ("transform", "style", "class")}
    root = ElementTree.Element(SVG + "svg")
    ElementTree.SubElement(root, SVG + node.tag.split("}")[-1], kept)
    pen = ShapePen()
    SVGPath.fromstring(ElementTree.tostring(root)).draw(TransformPen(pen, _placed(moves)))
    pen.endPath()
    return Shape(pen.contours)


def read(svg: str) -> Drawing:
    root = parse(svg)
    parts, forbidden = [], []
    for node, fill, line, moves in _walk(root, "", "", ()):
        name = node.tag.split("}")[-1]
        if name in ("text", "image", "foreignObject", "script", "use"):
            forbidden.append(name)
        if name in DRAWN:
            shape = _outline(node, moves)
            parts.append(Part(shape, fill or "#000000", line not in ("", "none"),
                              node.get("data-kind") or "shape"))
    return Drawing(_box(root), parts, sorted(set(forbidden)))


def render(svg: str, width: int | None = None, height: int | None = None) -> Image.Image:
    """Picture of an SVG with a clear background.

    Our logos never need installed fonts; a logo with live text is
    shown with them, so it is judged as its maker saw it.
    """
    data = resvg_py.svg_to_bytes(svg_string=svg, width=width, height=height,
                                 skip_system_fonts="<text" not in svg)
    return Image.open(io.BytesIO(bytes(data))).convert("RGBA")


def proportion(svg: str) -> float:
    """Width divided by height, without drawing the file."""
    left, top, right, bottom = _box(parse(svg))
    if right <= left or bottom <= top:
        raise ValueError("the file has no viewBox, so it has no size")
    return (right - left) / (bottom - top)
