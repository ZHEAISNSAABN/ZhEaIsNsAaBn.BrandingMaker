"""Runs the drawing scripts of a job and returns their artwork."""
from __future__ import annotations

import os
import pathlib
import runpy
import traceback
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from .art import Art
from .structure import CODES

ROLES = ("primary", "symbol", "small", "stacked", "second")
NEEDED = ("primary", "symbol", "small")
SECOND = "`second`: the same logo with the name in the other script of the brief"


class ScriptError(Exception):
    """The drawing script cannot be used; the text says why."""


@contextmanager
def _inside(folder: pathlib.Path) -> Iterator[None]:
    before = pathlib.Path.cwd()
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(before)


def _run(script: pathlib.Path, root: pathlib.Path) -> dict[str, Any]:
    if not script.is_file():
        raise ScriptError(f"{script.name} does not exist yet")
    try:
        with _inside(root):
            return runpy.run_path(str(script))
    except Exception as error:  # any fault in the script is reported, not raised
        lines = [f"line {frame.lineno}" for frame in traceback.extract_tb(error.__traceback__)
                 if frame.filename == str(script)]
        where = f" ({lines[-1]})" if lines else ""
        raise ScriptError(f"{script.name}{where}: {type(error).__name__}: {error}") from error


def _artworks(found: Any, name: str, script: str) -> dict[str, Art]:
    if not isinstance(found, dict) or not found:
        raise ScriptError(f"{script} must set {name} = {{...}} with your artwork")
    for key, art in found.items():
        if not isinstance(art, Art) or not art.layers:
            raise ScriptError(f"{script}: {name}[{key!r}] is not finished artwork (an Art with shapes)")
    return {str(key): art for key, art in found.items()}


def ideas(script: pathlib.Path, root: pathlib.Path) -> dict[str, Art]:
    """IDEAS = {"01 rising sail": Art(), ...}"""
    return _artworks(_run(script, root).get("IDEAS"), "IDEAS", script.name)


@dataclass
class Mark:
    """What one logo script says and draws."""
    idea: str
    logo: dict[str, Art]
    unit: float
    meant: dict[str, str]


def _unit(found: Any, primary: Art, script: str) -> float:
    left, top, right, bottom = primary.bounds
    size = min(right - left, bottom - top)
    if not isinstance(found, (int, float)) or not size / 30 <= found <= size / 2:
        raise ScriptError(f"{script}: set UNIT, the one size the logo is built from, usually its main "
                          f"stroke; between {size / 30:.0f} and {size / 2:.0f} for this drawing")
    return float(found)


def _meant(found: Any, script: str) -> dict[str, str]:
    """Structure rules broken on purpose: {"weight": "why"}."""
    reasons = found if isinstance(found, dict) else {}
    wrong = [str(code) for code, why in reasons.items()
             if code not in CODES or len(str(why).split()) < 4]
    if wrong or found not in (None, reasons):
        raise ScriptError(f"{script}: MEANT needs a rule and a reason of 4 words or more; rules: "
                          f"{', '.join(CODES)}" + (f"; wrong: {', '.join(wrong)}" if wrong else ""))
    return {str(code): str(why) for code, why in reasons.items()}


def sketches(script: pathlib.Path, root: pathlib.Path, second: bool = False) -> dict[str, dict[str, Art]]:
    """SKETCHES = {"Tower": {"logo": Art(), "symbol": Art()}, ...}, one for each direction"""
    found = _run(script, root).get("SKETCHES")
    if not isinstance(found, dict) or not found:
        raise ScriptError(f'{script.name} must set SKETCHES = {{"direction": {{"logo": ..., "symbol": ...}}}}')
    drawn = {str(name): _artworks(pair, f"SKETCHES[{name!r}]", script.name)
             for name, pair in found.items()}
    for name, pair in drawn.items():
        if second and "second" not in pair:
            raise ScriptError(f"{script.name}: SKETCHES[{name!r}] needs {SECOND}")
        if set(pair) - {"second"} != {"logo", "symbol"}:
            raise ScriptError(f"{script.name}: SKETCHES[{name!r}] needs `logo` and `symbol`")
    return drawn


def _roles(logo: dict[str, Art], script: str, second: bool) -> None:
    """Every version that is needed, and nothing unknown."""
    missing = [role for role in NEEDED if role not in logo]
    unknown = [role for role in logo if role not in ROLES]
    if missing or unknown:
        raise ScriptError(f"{script}: LOGO needs {', '.join(NEEDED)} (stacked is optional)"
                          + (f"; missing {', '.join(missing)}" if missing else "")
                          + (f"; unknown {', '.join(unknown)}" if unknown else ""))
    if second and "second" not in logo:
        raise ScriptError(f"{script}: LOGO needs {SECOND}")


def mark(script: pathlib.Path, root: pathlib.Path, second: bool = False) -> Mark:
    """IDEA = "one sentence"; UNIT = 120; LOGO = {"primary": ..., "symbol": ..., "small": ...}"""
    found = _run(script, root)
    logo = _artworks(found.get("LOGO"), "LOGO", script.name)
    _roles(logo, script.name, second)
    idea = str(found.get("IDEA") or "").strip()
    if len(idea.split()) < 4:
        raise ScriptError(f'{script.name}: set IDEA = "..." to one sentence that says the idea')
    return Mark(idea, logo, _unit(found.get("UNIT"), logo["primary"], script.name),
                _meant(found.get("MEANT"), script.name))
