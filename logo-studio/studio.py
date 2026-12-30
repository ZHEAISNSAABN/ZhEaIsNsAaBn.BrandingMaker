"""Logo Studio command line. Run it from the folder you work in.

  start "Name"            begin a job
  status                  where the job is and what is missing (status A: one room only)
  look A ideas            the rough drawings of room A on one sheet
  look A six              its best six, side by side
  look A|B|C|D|final      the logo beside its last version (--fixed "...")
  ask                     the exact question for the user
  next                    check the stage and move on (--said "..." without a hook)
  back STAGE --why "..."  go back and redo
  deeper --why "..."      4 more layers of search, when data or ideas are not good enough
  font "Cairo"            fetch an open-licence font into logo/fonts
  check FILE.svg          measure any SVG (--small for the 16 px tests)
  report                  write logo/report.md, sendable at any time
  compare start NAME=FILE.svg ...   blind side-by-side test
  compare reveal --pick 2           open it after the user picked
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    from logostudio import answers, compare, fonts, looking, measure, report, rooms, search, stages
    from logostudio.record import Record
    from logostudio.workshop import ScriptError
except ImportError as missing:
    print(f"BLOCKED: {missing}. Install the libraries first: "
          f'"{sys.executable}" -m pip install -r "{HERE / "requirements.txt"}"')
    raise SystemExit(1) from missing

BRIEF_TEMPLATE = """# Logo brief

## Name
{name}

## What it does
<!-- one or two plain sentences -->

## Who it is for
<!-- the people who must recognise it -->

## Should feel
<!-- 3 words, each with why -->

## Must avoid
<!-- one `- ` line for each shape, colour or meaning that would hurt -->

## Letters
<!-- the name in every script it needs, the leading one first:
Latin: Naseem
Arabic: نسيم -->

## Where it appears
<!-- app icon, shop sign, truck, stamp ... and one line that decides the pictures you will see:
Scene: shop
The other scenes are in lesson 1 -->
"""


def _blocked(problems: list[str]) -> int:
    for problem in problems:
        print(f"BLOCKED: {problem}")
    return 1


def _card(record: Record) -> None:
    stage = stages.current(record)
    print(f"STAGE {stage.name} ({stages.NAMES.index(stage.name) + 1} of {len(stages.NAMES)})")
    print(f"READ  {HERE / 'lessons' / stage.lesson}")
    print(f"MAKE  {stage.make}")
    if stage.name == "research":
        print(f"SEARCH with the search-unsearchable skill, to depth {search.depth(record)}. "
              f"From this folder, before the first search:")
        for line in search.commands(record):
            print(f"      {line}")
    if stage.name == "rooms":
        for letter in looking.ROOM_LETTERS:
            print(f"ROOM  {letter} = one helper alone, given only {record.work / 'rooms' / letter / 'START.md'}")
    if stage.ask:
        print("THEN  `ask`, show the files, put the question to the user, `next`")
    elif stage.name != "done":
        print("THEN  `next`")


def start(options: argparse.Namespace, root: pathlib.Path) -> int:
    if Record.load(root):
        return _blocked(["a job already lives in this folder; use `status`, or start in a new folder"])
    if not options.name.strip():
        return _blocked(["name the brand"])
    skill = search.find()
    (root / "logo").mkdir(parents=True, exist_ok=True)
    brief = root / "logo" / "brief.md"
    if not brief.exists():
        brief.write_text(BRIEF_TEMPLATE.format(name=options.name.strip()), encoding="utf-8")
    record = Record.create(root, options.name.strip(), "brief")
    record.note("search skill", f"SearchUnsearchable {skill.label}")
    _card(record)
    return 0


def status(options: argparse.Namespace, record: Record) -> int:
    if options.room and options.room not in looking.ROOM_LETTERS:
        return _blocked(["a room is A, B, C or D"])
    if options.room:
        todo = rooms.room_problems(record, options.room)
    else:
        _card(record)
        todo = stages.current(record).need(record)
        if record.stage == "rooms" and not todo:  # enough rooms, but the others are still told
            todo = [line for letter in looking.ROOM_LETTERS for line in rooms.room_problems(record, letter)]
    for problem in todo:
        print(f"TODO  {problem}")
    if options.room and not todo:
        print(f"DONE  room {options.room} is finished")
    return 0


def look(options: argparse.Namespace, record: Record) -> int:
    name, part = options.what, options.part
    if name not in (*looking.ROOM_LETTERS, "final") or (part and name == "final"):
        return _blocked(["look at A, B, C, D or final; in a room also `look A ideas` and `look A six`"])
    sheet, fix, notes = looking.look_many(record, name, part) if part \
        else looking.look_mark(record, name, options.fixed)
    print(f"LOOK  open this picture now: {sheet}")
    for line in fix:
        print(f"FIX   {line}")
    for line in notes:
        print(f"NOTE  {line}")
    return 0


def ask(options: argparse.Namespace, record: Record) -> int:
    del options
    stage = stages.current(record)
    if stage.ask is None:
        return _blocked([f"the {stage.name} stage has no question; run `next`"])
    problems = stage.need(record)
    if problems:
        return _blocked(problems)
    question = stage.ask(record)
    ready = answers.ask(record, question.text, question.options, question.shown, question.made_by)
    print("SHOW  send these to the user as pictures, before the question: " + ", ".join(str(path) for path in question.shown))
    for line in question.say:
        print(f"SAY   {line}")
    print("ASK   exactly this, with the host's picker:")
    print(json.dumps({"questions": [ready]}, ensure_ascii=False))
    return 0


def _none_fits(record: Record) -> int:
    """All logos refused: search 4 layers deeper once, then new words and empty rooms."""
    rooms.refuse(record, stages.shown(record))
    (record.work / "choice.md").unlink()
    print("TELL  the user: in one line, what did not fit? Use the reply in the next round")
    if search.depth(record) >= search.LAST_DEPTH:
        print(f"DEPTH {search.LAST_DEPTH} is already searched, so only the words and rooms start again")
        record.data.update(stage="words", pending=None)
        record.note("refused", "all logos; back to words")
    else:
        search.deepen(record, "the user refused all the logos")
        print("DEEPER the user refused all the logos, so the search goes 4 layers deeper")
    _card(record)
    return 0


def deeper(options: argparse.Namespace, record: Record) -> int:
    if stages.NAMES.index(record.stage) < stages.NAMES.index("research"):
        return _blocked(["finish the brief first"])
    if len(options.why.split()) < 3:
        return _blocked(['say what is missing: deeper --why "..."'])
    search.deepen(record, options.why)
    _card(record)
    return 0


def _not_ready(record: Record) -> list[str]:
    stage = stages.current(record)
    if stage.name == "done":
        return ["this job is finished"]
    if stages.NAMES.index(stage.name) > stages.NAMES.index("research") \
            and not record.data.get("research"):
        return ['the research was never proven: `back research --why "..."`']
    return stage.need(record)


def _refused(record: Record, answer: str) -> int:
    if record.stage == "pick":
        return _none_fits(record)
    return _blocked([f"the user said '{answer}': change the work, or `back`, then `ask`"])


def step(options: argparse.Namespace, record: Record) -> int:
    stage = stages.current(record)
    problems = _not_ready(record)
    if problems:
        return _blocked(problems)
    if stage.ask:
        chosen, problems = answers.answer(record, options.said)
        if problems:
            return _blocked(problems)
        refused = [label for label in chosen if label in answers.NO]
        if refused:
            return _refused(record, refused[0])
        stages.accept(record, chosen)
    if stage.name == "words":
        rooms.open_rooms(record)
    if stage.name == "deliver":
        problems = stages.deliver(record)
        if problems:
            return _blocked(problems)
    record.note("passed")
    record.data["stage"] = stages.NAMES[stages.NAMES.index(stage.name) + 1]
    record.save()
    _card(record)
    return 0


def back(options: argparse.Namespace, record: Record) -> int:
    if options.stage not in stages.NAMES[:stages.NAMES.index(record.stage)]:
        return _blocked([f"go back to an earlier stage than {record.stage}"])
    if len(options.why.split()) < 3:
        return _blocked(['say why: back STAGE --why "..."'])
    record.note("back", f"to {options.stage}: {options.why}")
    record.data.update(stage=options.stage, pending=None)
    record.save()
    _card(record)
    return 0


def font(options: argparse.Namespace, root: pathlib.Path) -> int:
    for path in fonts.fetch(options.family, root / "logo" / "fonts"):
        print(f"FONT  {path.relative_to(root).as_posix()}")
    return 0


def check(options: argparse.Namespace, root: pathlib.Path) -> int:
    del root
    path = pathlib.Path(options.file)
    if not path.is_file():
        return _blocked([f"no such file: {path}"])
    result = measure.check(path.read_text(encoding="utf-8"), options.small)
    print(json.dumps(result.as_dict(), ensure_ascii=False, indent=1))
    return 1 if result.blocking() else 0


def tell(options: argparse.Namespace, record: Record) -> int:
    del options
    path = record.work / "report.md"
    path.write_text(report.write(record), encoding="utf-8")
    print(f"REPORT {path}")
    return 0


def versus(options: argparse.Namespace, root: pathlib.Path) -> int:
    folder = root / options.folder
    if options.action == "start":
        entries = {}
        for item in options.logos:
            name, _, file = item.partition("=")
            entries[name.strip()] = pathlib.Path(file.strip())
        print(f"SHOW  {compare.start(entries, folder)}")
        print("ASK   which number is best, before anything is revealed. Do not read sealed.json.")
    else:
        print(f"RESULT {compare.reveal(folder, options.pick)}")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("start").add_argument("name")
    commands.add_parser("status").add_argument("room", nargs="?", default="")
    seeing = commands.add_parser("look")
    seeing.add_argument("what")
    seeing.add_argument("part", nargs="?", choices=("ideas", "six"))
    seeing.add_argument("--fixed", default="")
    commands.add_parser("ask")
    commands.add_parser("next").add_argument("--said", default="")
    going = commands.add_parser("back")
    going.add_argument("stage")
    going.add_argument("--why", default="")
    commands.add_parser("deeper").add_argument("--why", default="")
    commands.add_parser("font").add_argument("family")
    checking = commands.add_parser("check")
    checking.add_argument("file")
    checking.add_argument("--small", action="store_true")
    commands.add_parser("report")
    comparing = commands.add_parser("compare")
    comparing.add_argument("action", choices=("start", "reveal"))
    comparing.add_argument("logos", nargs="*")
    comparing.add_argument("--pick", default="")
    comparing.add_argument("--folder", default="compare")
    return parser


FREE = {"start": start, "font": font, "check": check, "compare": versus}
JOB = {"status": status, "look": look, "ask": ask, "next": step, "back": back,
       "deeper": deeper, "report": tell}
NEED_SEARCH = ("look", "ask", "next", "deeper")  # reading and going back always work


def main(arguments: list[str] | None = None) -> int:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure:
        reconfigure(encoding="utf-8")  # Windows consoles default to another one
    options = _parser().parse_args(arguments)
    root = pathlib.Path.cwd()
    try:
        if options.command in FREE:
            return FREE[options.command](options, root)
        record = Record.load(root)
        if record is None:
            return _blocked(['no job in this folder; run `start "Name"`'])
        if options.command in NEED_SEARCH:
            search.find()
        return JOB[options.command](options, record)
    except (ScriptError, ValueError) as error:
        return _blocked([str(error)])


if __name__ == "__main__":
    raise SystemExit(main())
