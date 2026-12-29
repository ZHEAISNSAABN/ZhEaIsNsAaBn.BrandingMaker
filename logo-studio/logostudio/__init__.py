"""Logo Studio: draw real shapes, look at them, fix them.

A drawing script needs only this:

    from logostudio import *
"""
from .art import Art, contrast, lightness
from .lettering import heights, letters, text
from .shapes import (Shape, circle, corner, curve, ellipse, join, polygon, rect, repeat, ring,
                     stroke, toward)

__version__ = "0.3.1"
__all__ = ["Art", "Shape", "circle", "contrast", "corner", "curve", "ellipse", "heights", "join",
           "letters", "lightness", "polygon", "rect", "repeat", "ring", "stroke", "text", "toward"]
