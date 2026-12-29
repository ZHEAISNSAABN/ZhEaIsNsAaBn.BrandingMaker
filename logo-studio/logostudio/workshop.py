"""Runs the drawing scripts of a job and returns their artwork."""
from __future__ import annotations

import os
import pathlib
import runpy
import traceback
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from .art import Art

ROLES = ("primary", "symbol", "small", "stacked")
NEEDED = ("primary", "symbol", "small")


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


def mark(script: pathlib.Path, root: pathlib.Path) -> tuple[str, dict[str, Art]]:
    """IDEA = "one sentence"; LOGO = {"primary": ..., "symbol": ..., "small": ...}"""
    found = _run(script, root)
    logo = _artworks(found.get("LOGO"), "LOGO", script.name)
    missing = [role for role in NEEDED if role not in logo]
    unknown = [role for role in logo if role not in ROLES]
    if missing or unknown:
        raise ScriptError(f"{script.name}: LOGO needs {', '.join(NEEDED)} (stacked is optional)"
                          + (f"; missing {', '.join(missing)}" if missing else "")
                          + (f"; unknown {', '.join(unknown)}" if unknown else ""))
    idea = str(found.get("IDEA") or "").strip()
    if len(idea.split()) < 4:
        raise ScriptError(f'{script.name}: set IDEA = "..." to one sentence that says the idea')
    return idea, logo
