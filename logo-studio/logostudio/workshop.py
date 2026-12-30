"""Runs the drawing scripts of a job and returns their artwork."""
from __future__ import annotations

import _thread
import os
import pathlib
import runpy
import threading
import traceback
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from .art import Art
from .structure import CODES

ROLES = ("primary", "symbol", "small", "stacked", "second", "dark")
NEEDED = ("primary", "symbol", "small")
LONGEST = 60  # seconds a drawing script may run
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


@contextmanager
def _limited(script: pathlib.Path) -> Iterator[None]:
    """Joining or cutting some curves takes the curve library a minute or more; stop it and say where."""
    if threading.current_thread() is not threading.main_thread():
        yield  # only the main thread can be stopped from outside
        return
    late = threading.Event()

    def stop() -> None:
        late.set()
        _thread.interrupt_main()

    clock = threading.Timer(LONGEST, stop)
    clock.daemon = True
    clock.start()
    try:
        yield
    except KeyboardInterrupt as error:
        if not late.is_set():
            raise
        raise ScriptError(f"{script.name}{_place(script, error)}: still busy after {LONGEST} seconds. Some curves take "
                          "far too long to join or cut; move a point a little, or use fewer points there") from error
    finally:
        clock.cancel()


def _place(script: pathlib.Path, error: BaseException) -> str:
    lines = [frame.lineno for frame in traceback.extract_tb(error.__traceback__) if frame.filename == str(script)]
    return f" (line {lines[-1]})" if lines else ""


def _run(script: pathlib.Path, root: pathlib.Path) -> dict[str, Any]:
    if not script.is_file():
        raise ScriptError(f"{script.name} does not exist yet")
    try:
        with _limited(script), _inside(root):
            return runpy.run_path(str(script))
    except ScriptError:
        raise
    except Exception as error:  # any fault in the script is reported, not raised
        raise ScriptError(f"{script.name}{_place(script, error)}: {type(error).__name__}: {error}") from error


def _artworks(found: Any, name: str, script: str) -> dict[str, Art]:
    if not isinstance(found, dict) or not found:
        raise ScriptError(f"{script} must set {name} = {{...}} with your artwork")
    for key, art in found.items():
        if not isinstance(art, Art) or not art.layers:
            raise ScriptError(f"{script}: {name}[{key!r}] is not finished artwork (an Art with shapes)")
    return {str(key): art for key, art in found.items()}


def drawings(script: pathlib.Path, root: pathlib.Path, name: str) -> dict[str, Art]:
    """IDEAS = {"01 rising sail": Art(), ...}, or SIX with the best of them"""
    return _artworks(_run(script, root).get(name), name, script.name)


@dataclass
class Mark:
    """What one logo script says and draws."""
    idea: str
    logo: dict[str, Art]
    unit: float
    meant: dict[str, str]
    finished: bool = True  # False: the shape alone, before the name and the small version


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


def _roles(logo: dict[str, Art], script: str, second: bool) -> None:
    """Every version that is needed, and nothing unknown."""
    missing = [role for role in NEEDED if role not in logo]
    unknown = [role for role in logo if role not in ROLES]
    if missing or unknown:
        raise ScriptError(f"{script}: LOGO needs {', '.join(NEEDED)} (stacked and dark are optional)"
                          + (f"; missing {', '.join(missing)}" if missing else "")
                          + (f"; unknown {', '.join(unknown)}" if unknown else ""))
    if second and "second" not in logo:
        raise ScriptError(f"{script}: LOGO needs {SECOND}")


def mark(script: pathlib.Path, root: pathlib.Path, second: bool = False) -> Mark:
    """IDEA = "one sentence"; UNIT = 120; LOGO = {"primary": ..., "symbol": ..., "small": ...}

    The first versions hold only `symbol`: the shape alone.
    """
    found = _run(script, root)
    logo = _artworks(found.get("LOGO"), "LOGO", script.name)
    finished = set(logo) != {"symbol"}
    if finished:
        _roles(logo, script.name, second)
    idea = str(found.get("IDEA") or "").strip()
    if len(idea.split()) < 4:
        raise ScriptError(f'{script.name}: set IDEA = "..." to one sentence that says the idea')
    unit = _unit(found.get("UNIT"), logo["primary"], script.name) if finished else 0.0
    return Mark(idea, logo, unit, _meant(found.get("MEANT"), script.name), finished)
