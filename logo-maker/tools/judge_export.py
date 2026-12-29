"""Write the judge export: one Markdown file holding a whole run.

Code copies every byte from disk; nothing here is typed by a model.
Candidates come first and in label order; the picks, approvals and
the ledger come last, so a judge can look before being told.

Files over PART_BYTES are split into numbered parts. A file that is
split says so, and its pieces joined give the original bytes back.
"""
import hashlib
import os
import re

PART_BYTES = 300_000
WITHHELD = re.compile(r"secret|credential|\.env|\.pem$|\.key$",
                      re.IGNORECASE)
STATE_FOLDERS = (".branding-run", ".logo-run", "export")


def relative_to(path, root):
    """Path inside root, or the full path when Windows keeps the
    two on different drives and no relative path exists."""
    try:
        return os.path.relpath(path, root)
    except ValueError:
        return os.path.abspath(path)


def is_exportable(root, path):
    """Inside the run folder, not run state, not a key."""
    real_root = os.path.realpath(root)
    relative = relative_to(os.path.realpath(path), real_root)
    parts = relative.split(os.sep)
    return os.path.isfile(path) and not os.path.isabs(relative) \
        and parts[0] != os.pardir \
        and parts[0] not in STATE_FOLDERS \
        and not WITHHELD.search(relative)


def _text(data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if "\0" in text else text


def _fence(text):
    longest = max((len(run) for run in re.findall(r"`+", text)),
                  default=0)
    return "`" * max(3, longest + 1)


def _code(text, language):
    fence = _fence(text)
    end = "" if text.endswith("\n") else "\n"
    return f"{fence}{language}\n{text}{end}{fence}\n\n"


def _pieces(text, limit):
    """Cut on line ends where possible; joined pieces == text."""
    pieces, current, size = [], [], 0
    step = max(1, limit // 4)
    for line in text.splitlines(keepends=True):
        for at in range(0, len(line), step):
            chunk = line[at:at + step]
            weight = len(chunk.encode())
            if current and size + weight > limit:
                pieces.append("".join(current))
                current, size = [], 0
            current.append(chunk)
            size += weight
    if current or not pieces:
        pieces.append("".join(current))
    return pieces


def _text_blocks(heading, note, text, language, limit):
    pieces = _pieces(text, limit)
    blocks = []
    for number, piece in enumerate(pieces, 1):
        extra = "" if len(pieces) == 1 else (
            f"Piece {number} of {len(pieces)}. Join the pieces to "
            "get the original file back.\n\n")
        blocks.append(f"### {heading}\n\n{note}{extra}"
                      + _code(piece, language))
    return blocks


def file_blocks(root, path, limit=PART_BYTES // 2):
    """One file in full, with its path, size and SHA-256."""
    name = os.path.relpath(path, root).replace(os.sep, "/")
    with open(path, "rb") as handle:
        data = handle.read()
    note = (f"- Size: {len(data)} bytes\n"
            f"- SHA-256: {hashlib.sha256(data).hexdigest()}\n\n")
    text = _text(data)
    if text is None:
        return [f"### {name}\n\n{note}Binary file: not shown here.\n\n"]
    suffix = os.path.splitext(name)[1].lower().lstrip(".")
    language = {"svg": "xml", "jsonl": "json"}.get(suffix, suffix)
    return _text_blocks(name, note, text, language, limit)


def list_block(items, empty="None."):
    return "\n".join(f"- {item}" for item in items or [empty]) \
        + "\n\n"


def ledger_blocks(text, limit=PART_BYTES // 2):
    return _text_blocks("Ledger, line by line", "", text, "json", limit)


def _pack(blocks, limit):
    parts, current, size = [], [], 0
    for block in blocks:
        weight = len(block.encode())
        if current and size + weight > limit:
            parts.append("".join(current))
            current, size = [], 0
        current.append(block)
        size += weight
    parts.append("".join(current))
    return parts


def write(folder, run_id, sections, limit=PART_BYTES):
    """sections: [(title, [block, ...])]. Returns the file names."""
    blocks = []
    for title, body in sections:
        first, *rest = body or ["None.\n\n"]
        blocks += [f"## {title}\n\n{first}", *rest]
    parts = _pack(blocks, limit)
    names = []
    for number, body in enumerate(parts, 1):
        single = len(parts) == 1
        name = "judge-export.md" if single \
            else f"judge-export-part-{number}-of-{len(parts)}.md"
        which = "" if single else f" (part {number} of {len(parts)})"
        with open(os.path.join(folder, name), "w",
                  encoding="utf-8", newline="") as handle:
            handle.write(
                f"# Judge export{which}\n\nRun {run_id}. "
                "**NOT A DELIVERY**: evidence only. Being in this "
                "file does not mean a check passed.\n\n" + body)
        names.append(name)
    return names
