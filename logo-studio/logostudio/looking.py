"""Builds a logo from its script, measures it and draws the sheet to look at."""
from __future__ import annotations

import functools
import hashlib
import pathlib

from . import papers
from .art import Art, channels, contrast
from .measure import check_art, twins
from .record import Record, digest
from .sheets import contact, look
from .structure import check_structure, guides, measures, sort_out
from .workshop import Mark, ScriptError, drawings, mark

PLAIN_DARK = "#181818"
BLACK_LOOKS = 4  # colour comes only after these
ROOM_LETTERS = ("A", "B", "C", "D")


def two_scripts(record: Record) -> bool:
    """The brief names the brand in two scripts, so every logo needs both."""
    return len(papers.names(record.work)) == 2


def script_of(record: Record, name: str) -> pathlib.Path:
    return record.work / "final.py" if name == "final" else record.work / "rooms" / name / "mark.py"


def sheets_of(record: Record, name: str) -> pathlib.Path:
    """A room keeps its own sheets, so no room sees what another one drew."""
    return record.work / "sheets" / "final" if name == "final" else record.work / "rooms" / name / "sheets"


def built(record: Record, name: str) -> tuple[Mark, str]:
    """(the logo, digest of what it draws) for a room's logo or the final."""
    script = script_of(record, name)
    return _build(script, digest(script), record.root, record.work / "build" / name,
                  str(record.data["name"]), two_scripts(record))


@functools.lru_cache(maxsize=16)
def _build(script: pathlib.Path, version: str, root: pathlib.Path, folder: pathlib.Path,
           title: str, second: bool) -> tuple[Mark, str]:
    """Draw it once for each version of the script; one command asks for it many times."""
    del version
    drawing = mark(script, root, second)
    logo = drawing.logo
    folder.mkdir(parents=True, exist_ok=True)
    seal = hashlib.sha256()
    for role in sorted(logo):
        svg = logo[role].svg(0.1, title)
        (folder / f"{role}.svg").write_text(svg, encoding="utf-8")
        seal.update(role.encode() + svg.encode())
    seal.update(f"{drawing.unit}{sorted(drawing.meant.items())}".encode())
    return drawing, seal.hexdigest()


def faults(drawing: Mark) -> tuple[list[str], list[str]]:
    """(must fix, worth a look) over all versions of one logo."""
    fix: list[str] = []
    notes: list[str] = []
    for role, art in drawing.logo.items():
        shown = art.painted("#000000") if role == "dark" else art  # light colours are right there
        for finding in check_art(shown, small=role == "small").findings:
            line = f"{role}: {finding.code}: {finding.text}"
            (notes if finding.level == "note" else fix).append(line)
        if role in ("primary", "second", "stacked"):
            broken, kept = sort_out(check_structure(art, drawing.unit), drawing.meant)
            fix += [f"{role}: {line}" for line in broken]
            notes += [f"{role}: {line}" for line in kept]
    return fix, notes


def _dark(inks: set[str]) -> bool:
    return all(contrast(ink, "#ffffff") >= 12 for ink in inks)


def _black_only(logo: dict[str, Art]) -> None:
    inks = {colour for art in logo.values() for colour in art.colours}
    if len(inks) > 1 or not _dark(inks):
        raise ScriptError(f"the first {BLACK_LOOKS} versions are drawn in one black or almost black colour; "
                          "colour can hide a weak shape")


def _draw_sheet(drawing: Mark, title: str, last: pathlib.Path, sheet: pathlib.Path) -> None:
    logo = drawing.logo
    sheet.parent.mkdir(parents=True, exist_ok=True)
    look({role: art.svg(0.1 if role in ("primary", "stacked", "second") else 0) for role, art in logo.items()},
         title, (guides(logo["primary"], drawing.unit), measures(logo["primary"], drawing.unit)),
         last.read_text(encoding="utf-8") if last.is_file() else None).save(sheet)


def look_mark(record: Record, name: str, fixed: str) -> tuple[pathlib.Path, list[str], list[str]]:
    """Draw the look sheet of one logo, beside its last version, and record the look."""
    drawing, seal = built(record, name)
    logo, before = drawing.logo, record.looks(name)
    new = not before or before[-1]["seal"] != seal
    if before and new and len(fixed.split()) < 4:
        raise ScriptError(f'say what you saw last time and changed: look {name} --fixed "..."')
    number = len(before) + int(new)
    if name in ROOM_LETTERS and number <= BLACK_LOOKS:
        _black_only(logo)
    fix, notes = faults(drawing)
    kept = record.work / "build" / name / "versions"
    kept.mkdir(parents=True, exist_ok=True)
    (kept / f"{number}.svg").write_text(logo["symbol"].svg(0.1), encoding="utf-8")
    sheet = sheets_of(record, name) / f"look-{number}.png"
    _draw_sheet(drawing, f"{name}, look {number}", kept / f"{number - 1}.svg", sheet)
    record.add_look(name, {"seal": seal, "faults": fix, "notes": notes, "fixed": fixed.strip()})
    return sheet, fix, notes


def look_many(record: Record, room: str, part: str) -> tuple[pathlib.Path, list[str], list[str]]:
    """All rough ideas of a room, or its best six, on one sheet."""
    six = part == "six"
    script = record.work / "rooms" / room / f"{part}.py"
    drawn = drawings(script, record.root, part.upper())
    svgs = {name: art.svg(0.1) for name, art in drawn.items()}
    fix = [f"{name}: {f.text}" for name, art in drawn.items() for f in check_art(art).findings if f.level == "stop"]
    if any(len(art.colours) > 1 or not _dark(set(art.colours)) for art in drawn.values()):
        fix.append("colour comes last: draw every idea in one black or almost black colour")
    if six and len(svgs) != 6:
        fix.append(f"put exactly 6 side by side, not {len(svgs)}")
    same = [f"{a} and {b} are the same idea" for a, b in twins(svgs)]
    sheet = sheets_of(record, room) / f"{part}.png"
    sheet.parent.mkdir(parents=True, exist_ok=True)
    title = f"{room}: best six, compare in pairs, keep 2" if six else f"{room}: rough ideas, judge the idea only"
    contact(svgs, columns=3 if six else 6, title=title, size=(460, 380) if six else (240, 200),
            tiny=svgs if six else None).save(sheet)
    twice = {pair.split(" and ")[1] for pair in same}
    record.add_look(f"{room}-{part}", {
        "seal": hashlib.sha256("".join(svgs.values()).encode()).hexdigest(), "names": list(svgs),
        "different": len(svgs) - len(twice), "faults": fix, "notes": same, "fixed": ""})
    return sheet, fix, same


def look_problems(record: Record, name: str, least: int) -> list[str]:
    """Enough different versions seen, the last one current and without faults."""
    try:
        _, seal = built(record, name)
    except ScriptError as error:
        return [str(error)]
    looks = record.looks(name)
    seen = len({entry["seal"] for entry in looks})
    if seen < least:
        return [f"{seen} different versions; draw at least {least}: look at it, change one thing, "
                f"and look again (`look {name}`)"]
    if looks[-1]["seal"] != seal:
        return [f"changed since the last look; look {name} again"]
    return list(looks[-1]["faults"])


def main_colour(art: Art) -> str:
    """The colour with the most ink that still shows a white logo on it; else a plain dark."""
    ink: dict[str, float] = {}
    for layer in art.layers:
        if contrast(layer.colour, "#ffffff") >= 3:
            ink[layer.colour] = ink.get(layer.colour, 0) + layer.shape.area
    return max(ink, key=lambda colour: ink[colour]) if ink else PLAIN_DARK


def for_use(logo: dict[str, Art]) -> tuple[dict[str, str], tuple[int, int, int]]:
    """The versions a scene needs, and the colour that carries the brand."""
    art = {"logo": logo["primary"].svg(), "symbol": logo["small"].svg(), "big": logo["symbol"].one_colour("#000000").svg()}
    art |= {role: logo[role].svg() for role in ("second", "dark") if role in logo}
    return art, channels(main_colour(logo["symbol"]))


def alike(logos: dict[str, dict[str, Art]], *roles: str) -> list[tuple[str, str]]:
    """Same in every role: one name beside two different symbols is two logos."""
    found = [set(twins({name: logo[role].svg(0.1) for name, logo in logos.items()})) for role in roles]
    return sorted(set.intersection(*found))
