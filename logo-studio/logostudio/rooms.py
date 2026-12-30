"""Where ideas are born: a map of words, then four rooms that do not see each other.

What code can check here is the work: how many words, ideas and versions
there are, and that the notes answer the brief. Whether an idea is good
only an eye can say.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import sys

from . import papers
from .looking import ROOM_LETTERS, built, look_problems, shapes_drawn
from .measure import twins
from .papers import read, sections
from .record import FOLDER, Record

LESSONS = pathlib.Path(__file__).resolve().parents[1] / "lessons"
LEAST_WORDS = 40
LEAST_SEEN = 10
LEAST_IDEAS = 30  # really different ones, out of about 40
LEAST_SHAPES = 5  # really different drawings of the one logo
LEAST_THINGS = 6
LEAST_ROOMS = 3
TYPES = ("wordmark", "initials", "single letter", "symbol", "name + symbol", "emblem", "mascot")
LAYOUTS = ("side by side", "stacked", "built in", "inside", "alone")
PHONE_WORDS = 12
NOTES = (("Name", 1), ("Phone", 3), ("First", 1), ("Second", 1), ("Strangers", 5), ("Wrong", 4),
         ("Nearest", 4), ("Weak", 4))


def line_of(text: str, label: str) -> str:
    """The rest of a line `Label: ...`."""
    found = re.search(rf"^{re.escape(label)}:[ \t]*(\S.*)$", text, re.MULTILINE)
    return found[1].strip() if found else ""


# --- words -------------------------------------------------------------

def _words(text: str) -> tuple[set[str], set[str]]:
    """(all words, the ones marked * because you can see them)"""
    lines = (re.sub(r"^\s*[-*]\s+", "", line) for line in text.splitlines())
    found = [word.strip().casefold() for line in lines
             for word in re.sub(r"^[^:,]*:", "", line).split(",") if word.strip()]
    return {word.rstrip("* ") for word in found}, {word.rstrip("* ") for word in found if word.endswith("*")}


def starts(record: Record) -> dict[str, str]:
    """{"A": "raw meets cooked", ...}"""
    text = sections(read(record.work / "words.md")).get("Rooms", "")
    return {letter: start for letter in ROOM_LETTERS if (start := line_of(text, letter))}


def things(record: Record, letter: str) -> list[str]:
    """The nameable things a room starts from; only the starred ones count."""
    line = line_of(sections(read(record.work / "words.md")).get("Rooms", ""), f"Things {letter}")
    return [thing.strip(" *") for thing in line.split(",") if thing.strip().endswith("*")]


def need_words(record: Record) -> list[str]:
    words, seen = _words(sections(read(record.work / "words.md")).get("Words", ""))
    problems = []
    if len(words) < LEAST_WORDS:
        problems.append(f"words.md: {len(words)} different words; map at least {LEAST_WORDS} under `## Words`")
    if len(seen) < LEAST_SEEN:
        problems.append(f"words.md: mark at least {LEAST_SEEN} words you can see with a star: `kettle*`")
    found = starts(record)
    if len(found) < len(ROOM_LETTERS):
        return [*problems, "words.md: under `## Rooms` give the start of four rooms, A to D: `A: raw meets cooked`"]
    problems += [f"words.md: under room {letter} write `Things {letter}: ...` with at least {LEAST_THINGS} starred things "
                 f"from `{start}` that a child of ten could name and draw: `loaf*, knife*, fish*`"
                 for letter, start in found.items() if letter != ROOM_LETTERS[-1]
                 and len(things(record, letter)) < LEAST_THINGS]
    plain = [start.casefold() for start in found.values()]
    if not plain[-1].startswith("open"):
        problems.append("words.md: room D must start with the word open: it looks for the idea nobody expects")
    if len(set(plain)) < len(plain):
        problems.append("words.md: two rooms have the same start; each needs its own pair")
    again = sorted(set(plain[:-1]) & set(record.data.get("refused_starts") or []))
    if again:
        problems.append(f"the user already refused: {', '.join(again)}; find new pairs")
    return problems


# --- opening and closing rooms -----------------------------------------

def _things_line(record: Record, letter: str) -> str:
    """Room D gets none: it looks for its own."""
    found = things(record, letter)
    return f"\nThings to start with: {', '.join(found)}. Others are welcome, if a child of ten could name and draw them.\n" \
        if found else ""


def _start_page(record: Record, letter: str, found: dict[str, str]) -> str:
    """All one room may know. The other rooms are not in it."""
    brief, notes = sections(read(record.work / "brief.md")), sections(read(record.work / "research.md"))
    avoid = "\n".join(f"- Avoid {n}: {thing}" for n, thing in enumerate(papers.avoid(record.work), 1))
    others = "; ".join(start for name, start in found.items() if name != letter)
    taken = f"\nNot these, they are taken: {others}\n" if letter == ROOM_LETTERS[-1] else ""
    filled = {
        "letter": letter, "start": found[letter], "things": _things_line(record, letter), "taken": taken, "lessons": str(LESSONS), "root": str(record.root),
        "studio": f'"{sys.executable}" "{LESSONS.parent / "studio.py"}"', "avoid": avoid,
        "arabic": " The name is also Arabic: read `arabic.md` too." if "Arabic" in papers.names(record.work) else "",
        "brief": "\n\n".join(f"**{head}**\n{body}" for head, body in brief.items() if head != "Must avoid"),
        "repeated": notes.get("Repeated ideas to avoid", ""), "learned": notes.get("What we learned", "")}
    return re.sub(r"\{(\w+)\}", lambda name: filled[name[1]], read(LESSONS / "room-start.md"))


def _empty_room(record: Record, letter: str) -> None:
    """Put old work of a room away, so a new start really is new."""
    folder = record.work / "rooms" / letter
    if folder.exists():
        old = record.work / "shown"
        number = 1
        while (old / f"rooms-{number}" / letter).exists():
            number += 1
        place = old / f"rooms-{number}" / letter
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(folder, place)
        for name in (letter, f"{letter}-ideas", f"{letter}-six"):
            record.put_away_looks(name, place)
    shutil.rmtree(record.work / "build" / letter, ignore_errors=True)


def open_rooms(record: Record) -> None:
    found, before = starts(record), record.data["rooms"]
    for letter, start in found.items():
        if before.get(letter) != start:
            _empty_room(record, letter)
        page = record.work / "rooms" / letter / "START.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(_start_page(record, letter, found), encoding="utf-8")
    record.data["rooms"] = found
    record.save()


def refuse(record: Record, shown: list[str]) -> None:
    """The user said no to all: remember the starts and the drawings, and empty every room."""
    kept = record.root / FOLDER / "refused"
    kept.mkdir(exist_ok=True)
    for letter in shown:
        number = len(list(kept.glob("*.svg"))) + 1
        (kept / f"{number}.svg").write_text(built(record, letter)[0].logo["symbol"].svg(0.1), encoding="utf-8")
    starts_now = [start.casefold() for letter, start in record.data["rooms"].items() if letter != ROOM_LETTERS[-1]]
    record.data["refused_starts"] = sorted({*(record.data.get("refused_starts") or []), *starts_now})
    for letter in ROOM_LETTERS:
        _empty_room(record, letter)
    record.data["rooms"] = {}
    record.save()


def _refused_before(record: Record, letter: str) -> bool:
    old = {path.name: path.read_text(encoding="utf-8")
           for path in sorted((record.root / FOLDER / "refused").glob("*.svg"))}
    now = built(record, letter)[0].logo["symbol"].svg(0.1)
    return any(twins({"now": now, "old": svg}) for svg in old.values())


# --- what a finished room holds ----------------------------------------

def _sheet_problems(record: Record, letter: str) -> list[str]:
    """The rough drawings, then the best six."""
    for part, asked in (("ideas", "about 40 rough black drawings"), ("six", "your best six, larger,")):
        looks = record.looks(f"{letter}-{part}")
        if not looks:
            return [f"draw {asked} in logo/rooms/{letter}/{part}.py, then `look {letter} {part}`"]
        problems = list(looks[-1]["faults"])
        if part == "ideas" and looks[-1]["different"] < LEAST_IDEAS:
            problems.append(f"{looks[-1]['different']} different ideas; at least {LEAST_IDEAS} are needed")
        if problems:
            return problems
    return []


def notes_of(record: Record, letter: str) -> str:
    return read(record.work / "rooms" / letter / "notes.md")


def _double_image(text: str) -> list[str]:
    first, second = line_of(text, "First").casefold(), line_of(text, "Second").casefold()
    if first and first == second:
        return ["notes.md: First and Second are the same; a double image is two things"]
    if second.startswith("none") and len(second.split()) < 4:
        return ["notes.md: `Second: none` needs the reason why one image is stronger here"]
    return []


def _structure(text: str) -> list[str]:
    lines = [(label, known, line_of(text, label)) for label, known in (("Type", TYPES), ("Layout", LAYOUTS))]
    return [f"notes.md needs a line `{label}: ...` that starts with one of {', '.join(known)}, then says why"
            for label, known, line in lines if not line.lower().startswith(known) or len(line.split()) < 5]


def _note_problems(record: Record, letter: str) -> list[str]:
    text = notes_of(record, letter)
    problems = [f"notes.md needs a line `{label}: ...`" + (f" of {least} words or more" if least > 1 else "")
                for label, least in NOTES if len(line_of(text, label).split()) < least and label != "Strangers"]
    if len([word for word in line_of(text, "Strangers").split(",") if word.strip()]) < 5:
        problems.append("notes.md: `Strangers: ...` needs five words a stranger would use, with commas")
    if len(line_of(text, "Phone").split()) > PHONE_WORDS:
        problems.append(f"notes.md: `Phone` must be {PHONE_WORDS} words or fewer; "
                        "if it needs more, the idea is not clear yet")
    return problems + _double_image(text) + _structure(text) + _against_brief(record, text)


def _against_brief(record: Record, text: str) -> list[str]:
    """Every logo answers each thing the brief wants to avoid."""
    problems = []
    for number, thing in enumerate(papers.avoid(record.work), 1):
        line = line_of(text, f"Avoid {number}")
        if len(line.split()) < 3:
            problems.append(f"notes.md needs a line that starts with Avoid {number}: and says how it stays away from: {thing}")
        elif line.lower().startswith("breaks"):
            problems.append(f"notes.md: this breaks the brief ({thing}); change the logo, or go back to the brief "
                            "and let the user change that line")
    return problems


def _shape_problems(record: Record, letter: str) -> list[str]:
    count = shapes_drawn(record, letter)
    if count >= LEAST_SHAPES:
        return []
    return [f"{count} different shapes; draw at least {LEAST_SHAPES}: look, change the drawing itself, look again "
            f"(`look {letter}`). Moving, scaling or colouring it is not a new shape"]


def from_letters(record: Record, letter: str) -> bool:
    """The first thing people see is an initial, by the designer's own notes."""
    first = re.sub(r"^(A|An|The)\s+", "", line_of(notes_of(record, letter), "First"))
    name = str(record.data["name"])
    return bool(re.search(r"\b(letters?|monogram|initials?)\b", first, re.IGNORECASE)
                or re.search(rf"\b({re.escape(name[:1])}|{re.escape(name[:2])})\b", first))


def room_problems(record: Record, letter: str) -> list[str]:
    problems = _sheet_problems(record, letter) or _shape_problems(record, letter) \
        or look_problems(record, letter, 1) or _note_problems(record, letter)
    if not problems and _refused_before(record, letter):
        problems = ["too close to a logo the user refused; find another idea"]
    return [f"{letter}: {problem}" for problem in problems]


def finished(record: Record) -> list[str]:
    return [letter for letter in ROOM_LETTERS if not room_problems(record, letter)]


def need_rooms(record: Record) -> list[str]:
    """Three good rooms are enough; an empty one is not forced to deliver."""
    problems = {letter: room_problems(record, letter) for letter in ROOM_LETTERS}
    done = [letter for letter, found in problems.items() if not found]
    if len(done) >= LEAST_ROOMS:
        return []
    return [f"{len(done)} rooms are finished; at least {LEAST_ROOMS} are needed",
            *(problem for found in problems.values() for problem in found)]
