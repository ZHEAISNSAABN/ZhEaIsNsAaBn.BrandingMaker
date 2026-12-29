"""Side-by-side test of logos made different ways, judged blind.

The maker of each logo is hidden behind 1, 2, 3 until the user has
picked. The measurements are shown only after that, so they cannot
steer the choice.
"""
from __future__ import annotations

import json
import pathlib
import secrets
from typing import Any

from PIL import Image

from .art import read
from .measure import check
from .record import now
from .sheets import contact, on_paper


def _load(path: pathlib.Path) -> str:
    if not path.is_file() or path.suffix.lower() != ".svg":
        raise ValueError(f"{path} is not an SVG file")
    return path.read_text(encoding="utf-8")


def _order(names: list[str]) -> list[str]:
    left, order = list(names), []
    while left:
        order.append(left.pop(secrets.randbelow(len(left))))
    return order


def _sheet(marks: dict[str, str]) -> Image.Image:
    """Same paper, sizes and order for everyone; no names."""
    top = contact(marks, columns=len(marks), title="Which logo is best?", size=(420, 330))
    page = Image.new("RGB", (top.width, top.height + 330), (238, 238, 238))
    page.paste(top, (0, 0))
    for index, svg in enumerate(marks.values()):
        x = 12 + index * 432
        page.paste(on_paper(svg, 420, 200, ink=(0, 0, 0)), (x, top.height))
        strip = Image.new("RGB", (420, 108), (255, 255, 255))
        for left, size in ((16, 96), (170, 48), (280, 32), (370, 16)):
            strip.paste(on_paper(svg, size, size, margin=0), (left, (108 - size) // 2))
        page.paste(strip, (x, top.height + 212))
    return page


def start(entries: dict[str, pathlib.Path], folder: pathlib.Path) -> pathlib.Path:
    """entries: {"old skill": logo.svg, "new skill": ..., "plain Claude": ...}"""
    if not 2 <= len(entries) <= 4:
        raise ValueError("compare 2 to 4 logos")
    marks = {name: _load(path) for name, path in entries.items()}
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "sealed.json").exists():
        raise ValueError(f"{folder} already holds a comparison; use another folder")
    order = _order(list(marks))
    blind = {str(number): marks[name] for number, name in enumerate(order, 1)}
    for number, svg in blind.items():
        (folder / f"{number}.svg").write_text(svg, encoding="utf-8")
    _sheet(blind).save(folder / "blind.png")
    (folder / "sealed.json").write_text(json.dumps(
        {"made": now(), "who": {str(n): name for n, name in enumerate(order, 1)}, "pick": None},
        ensure_ascii=False, indent=1), encoding="utf-8")
    return folder / "blind.png"


def _row(number: str, name: str, svg: str) -> str:
    report = check(svg)
    facts: dict[str, Any] = report.facts
    try:
        lines = sum(len(s) == 2 for p in read(svg).parts for c in p.shape.contours for s in c)
    except ValueError:
        lines = 0
    faults = "; ".join(f.code for f in report.findings if f.level != "note") or "none"
    return (f"| {number} | {name} | {facts.get('points', 0)} | {facts.get('curves', 0)} | {lines} | "
            f"{len(facts.get('colours', []))} | {faults} |")


def reveal(folder: pathlib.Path, pick: str) -> pathlib.Path:
    """Open the seal after the pick and write what differs."""
    path = folder / "sealed.json"
    if not path.is_file():
        raise ValueError(f"no comparison in {folder}")
    sealed = json.loads(path.read_text(encoding="utf-8"))
    if sealed["pick"] is None:
        if pick not in sealed["who"]:
            raise ValueError(f"the pick must be one of {', '.join(sealed['who'])}")
        sealed.update(pick=pick, picked=now())
        path.write_text(json.dumps(sealed, ensure_ascii=False, indent=1), encoding="utf-8")
    elif pick != sealed["pick"]:
        raise ValueError(f"the pick was already {sealed['pick']}; it cannot change after the reveal")
    rows = [_row(number, name, (folder / f"{number}.svg").read_text(encoding="utf-8"))
            for number, name in sealed["who"].items()]
    result = folder / "result.md"
    result.write_text("\n".join([
        "# Blind comparison", "", f"Picked blind: **{pick}**, made by **{sealed['who'][pick]}**.", "",
        "Measured from the files, after the pick:", "",
        "| No. | Made by | Points | Curves | Straight pieces | Colours | Faults |",
        "|---|---|---|---|---|---|---|", *rows, "",
        "Points in font lettering count as points but are not checked for faults.", ""]),
        encoding="utf-8")
    return result
