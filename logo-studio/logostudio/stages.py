"""The stages of a logo job, and what each must really contain."""
from __future__ import annotations

import json
import pathlib
import shutil
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from . import kit, papers, present, rooms, search
from .answers import NO
from .art import HEX
from .looking import alike, built, for_use, look_problems, script_of, sheets_of
from .papers import links, read, sections
from .record import Record, digest
from .rooms import finished, line_of, need_rooms, need_words

LEAST_FINAL_LOOKS = 2
MOST_SHOWN = 3
NONE_FITS = NO[1]
BRIEF = (("Name", 1), ("What it does", 5), ("Who it is for", 3), ("Should feel", 3),
         ("Must avoid", 3), ("Where it appears", 3))
RESEARCH = (("Competitors", 3), ("Repeated ideas to avoid", 6), ("What we learned", 12))
LEAST_COMPETITORS = 3
LIMITS = "Limits"


def _filled(path: pathlib.Path, wanted: tuple[tuple[str, int], ...]) -> list[str]:
    found = sections(read(path))
    return [f"{path.name}: write `## {name}` (at least {least} words)" for name, least in wanted
            if len(found.get(name, "").split()) < least]


# --- what each stage needs ---------------------------------------------

def need_brief(record: Record) -> list[str]:
    return _filled(record.work / "brief.md", BRIEF) or papers.brief_problems(record.work)


def need_research(record: Record) -> list[str]:
    """A finished SearchUnsearchable round, and notes that come from it."""
    verdict, problems = search.round_problems(record)
    path = record.work / "research.md"
    problems += _filled(path, RESEARCH)
    if digest(path) == record.data.get("notes_before"):
        problems.append("research.md: add what the deeper search found")
    if problems:
        return problems
    text = read(path)
    rivals = papers.rivals(text)
    if len(papers.never_draw(record.work)) < 3:
        return ["research.md: under `## Repeated ideas to avoid` add a line `Never draw: ...` with at least 3 things "
                "in one or two words each, such as `hexagon, bracket, twin arc`"]
    problems = _too_few(record, rivals, sections(text).get(LIMITS, "")) or [
        *(f"research.md: {link} was never opened in the search"
          for link in search.not_opened(record, links(text))),
        *papers.loose_claims(text, (*(name for name, _ in RESEARCH), LIMITS)),
        *(papers.seen_problems(record.root, rivals) or papers.picture_problems(rivals, text))]
    if not problems:
        search.keep_proof(record, verdict, papers.known_by(rivals))
    return problems


def _too_few(record: Record, rivals: list[papers.Rival], limits: str) -> list[str]:
    """Real competitors are known from their own pages, not from articles about them."""
    others = [rival.name for rival in rivals if not rival.own]
    own = len(rivals) - len(others)
    if own >= LEAST_COMPETITORS:
        return []
    last = search.depth(record) == search.LAST_DEPTH
    limits = "\n".join(line for line in limits.splitlines() if not line.startswith("Pictures:"))
    if last and rivals and len(limits.split()) >= 8:
        return []
    more = f"Nothing more to find at the last depth? Say so in 8 words or more, under the heading ## {LIMITS}" if last \
        else "Not enough data at this depth? Run deeper and say why"
    names = ", ".join(others) or "the others"
    return [f"research.md: only {own} link to the competitor's own site: {names} do not. "
            f"At least {LEAST_COMPETITORS} are needed. {more}"]


# --- choosing the two or three to show ---------------------------------

def shown(record: Record) -> list[str]:
    """Rooms whose logo goes to the user."""
    line = line_of(read(record.work / "choice.md"), "Show")
    return [part.strip().upper() for part in line.split(",") if part.strip()]


def _choice(record: Record) -> list[str]:
    """What choice.md must say before anyone is asked."""
    text, chosen, done = read(record.work / "choice.md"), shown(record), finished(record)
    if not 2 <= len(set(chosen)) <= MOST_SHOWN or len(set(chosen)) != len(chosen):
        return ["choice.md: `Show: A, B, D` names the 2 or 3 rooms the user will see"]
    problems = [f"choice.md: room {letter} is not finished" for letter in chosen if letter not in done]
    best = line_of(text, "Best")
    if best[:1].upper() not in chosen or len(best.split()) < 6:
        problems.append("choice.md needs a line `Best: ...` with the letter of your pick, then why, in plain words")
    problems += [f"choice.md needs a line `Left out {letter}: ...` that says why" for letter in done
                 if letter not in chosen and len(line_of(text, f"Left out {letter}").split()) < 4]
    return problems + [problem for letter in chosen for problem in _lookalike(text, letter)]


def _lookalike(text: str, letter: str) -> list[str]:
    """A look around for similar logos, or a plain no; never a trademark check."""
    line = line_of(text, f"Lookalike {letter}")
    if not line.lower().startswith(("searched", "not searched")) or len(line.split()) < 4:
        return [f"choice.md needs a line `Lookalike {letter}: ...` that starts with `searched` or "
                "`not searched`, then what you found or why not"]
    if line.lower().startswith("searched") and not links(line):
        return [f"choice.md: `Lookalike {letter}: searched` needs the link you opened"]
    return []


def need_pick(record: Record) -> list[str]:
    problems = _choice(record)
    if problems:
        return problems
    letters = [name for name in shown(record) if rooms.from_letters(record, name)]
    if len(letters) > 1:
        return [f"{' and '.join(letters)} both start from letters; show one of them at most. "
                "Initials are the first idea everybody has"]
    logos = {name: built(record, name)[0].logo for name in shown(record)}
    return [f"{a} and {b} look the same; show really different logos"
            for a, b in alike(logos, "primary", "symbol")]


def need_refine(record: Record) -> list[str]:
    problems = [f"final: {problem}" for problem in look_problems(record, "final", LEAST_FINAL_LOOKS)]
    if not problems and built(record, "final")[1] == built(record, record.data["picked"])[1]:
        return ["final: nothing was refined since the pick"]
    return problems


def _complete(rows: Any, fields: tuple[str, ...], least: int) -> bool:
    return isinstance(rows, list) and len(rows) >= least and all(
        isinstance(row, dict) and all(str(row.get(f) or "").strip() for f in fields) for row in rows)


def _system_shape(system: Any) -> list[str]:
    found = system if isinstance(system, dict) else {}
    problems = [f"system.json: `{key}` needs {least}+ entries with {', '.join(fields)}"
                for key, fields, least in (("colours", ("name", "hex", "role"), 2),
                                           ("fonts", ("name", "role", "licence"), 1))
                if not _complete(found.get(key), fields, least)]
    rules = found.get("rules")
    if not isinstance(rules, list) or len(rules) < 3:
        problems.append("system.json: `rules` needs at least 3 short rules")
    return problems


def need_system(record: Record) -> list[str]:
    path = record.work / "system.json"
    try:
        system = json.loads(read(path) or "{}")
    except ValueError as error:
        return [f"system.json is not valid JSON: {error}"]
    problems = _system_shape(system)
    if problems:
        return problems
    codes = {str(c["hex"]).lower() for c in system["colours"]}
    problems = [f"system.json: {code} is not a #rrggbb colour" for code in codes if not HEX.match(code)]
    if problems:
        return problems
    used = {colour for art in built(record, "final")[0].logo.values() for colour in art.colours}
    problems = [f"system.json: the logo uses {c}, which is not listed" for c in sorted(used - codes)]
    if not any(ratio >= 4.5 for _, _, ratio in kit.pairs(system)):
        problems.append("system.json: no two colours are readable together (4.5:1); add one")
    return problems


def deliver(record: Record) -> list[str]:
    final, _ = built(record, "final")
    system = json.loads(read(record.work / "system.json"))
    folder = record.work / "kit"
    if folder.exists():
        shutil.rmtree(folder)
    return kit.build(str(record.data["name"]), final.idea, final.logo, system, folder)


# --- questions ---------------------------------------------------------

@dataclass
class Question:
    text: str
    options: list[str]
    shown: list[pathlib.Path]
    made_by: list[pathlib.Path] = field(default_factory=list)
    say: list[str] = field(default_factory=list)


def ask_brief(record: Record) -> Question:
    return Question("Is this logo brief right?", ["Yes, start", "Change it"], [record.work / "brief.md"])


def _sheet(record: Record, name: str) -> pathlib.Path:
    path = record.work / "sheets" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def ask_pick(record: Record) -> Question:
    """Black first, then colour, then in use; the designer's favourite is named, the user decides."""
    choice, letters = read(record.work / "choice.md"), shown(record)
    best, scene = line_of(choice, "Best")[0].upper(), papers.scene(record.work)
    arts, options, sheets, say = {}, [], [_sheet(record, "pick.png")], []
    for letter in letters:
        drawing, notes = built(record, letter)[0], rooms.notes_of(record, letter)
        name = f"{letter}. {line_of(notes, 'Name')}"
        options.append(name + (" (Recommended)" if letter == best else ""))
        say.append(f"{name}: {drawing.idea}. Weak point: {line_of(notes, 'Weak')}")
        arts[letter] = for_use(drawing.logo)
        sheets.append(_sheet(record, f"concept-{letter}.png"))
        present.concept(*arts[letter], scene, letter).save(sheets[-1])
    present.together(arts).save(sheets[0])
    return Question("Which logo should I finish?", [*options, NONE_FITS], sheets,
                    [record.work / "choice.md", *(record.work / f"rooms/{letter}/{file}" for letter in letters
                                                  for file in ("mark.py", "notes.md"))],
                    [*say, *_unseen(record), f"my pick: {line_of(choice, 'Best')}"])


def _unseen(record: Record) -> list[str]:
    why = papers.no_pictures(read(record.work / "research.md"))
    return [f"pictures: no logo of a competitor was seen, because {why}"] if why else []


def ask_refine(record: Record) -> Question:
    used = _sheet(record, "final-in-use.png")
    present.concept(*for_use(built(record, "final")[0].logo), papers.scene(record.work), "Final").save(used)
    return Question("Is this the final logo?", ["Yes, final", "Change it"],
                    [used, sheets_of(record, "final") / f"look-{len(record.looks('final'))}.png"])


@dataclass
class Stage:
    name: str
    lesson: str
    make: str
    need: Callable[[Record], list[str]]
    ask: Callable[[Record], Question] | None = None


def nothing(record: Record) -> list[str]:
    del record
    return []


STAGES = (
    Stage("brief", "1-brief.md", "logo/brief.md", need_brief, ask_brief),
    Stage("research", "2-research.md", "logo/research.md", need_research),
    Stage("words", "3-words.md", "logo/words.md", need_words),
    Stage("rooms", "4-rooms.md", "one finished logo in each room of logo/rooms", need_rooms),
    Stage("pick", "6-pick.md", "logo/choice.md, then ask the user", need_pick, ask_pick),
    Stage("refine", "7-refine.md", "logo/final.py, with look final after each change",
          need_refine, ask_refine),
    Stage("system", "8-system.md", "logo/system.json", need_system),
    Stage("deliver", "9-deliver.md", "nothing: code builds the kit", nothing),
    Stage("done", "9-deliver.md", "nothing", nothing),
)
NAMES = [stage.name for stage in STAGES]


def current(record: Record) -> Stage:
    return STAGES[NAMES.index(record.stage)]


def accept(record: Record, chosen: list[str]) -> None:
    """Carry the user's answer into the job."""
    if record.stage == "pick":
        letter = chosen[0][0]
        record.data["picked"] = letter
        shutil.copyfile(script_of(record, letter), record.work / "final.py")
        record.put_away_looks("final", record.work / "shown" / f"final-{len(record.data['answers'])}")
