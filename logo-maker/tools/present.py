"""Present finalists: validate, render the sheet, write a receipt.

M4 enforcement (v0.21): presentation is a gated step, not prose.
present.py runs the gate validator through G6 itself and refuses
on failure, renders the visual sheet from the candidate files
(each mark as an image at 64/32/16px plus a derived one-colour
version, open defect flags printed on the sheet), and writes a receipt hashing the sheet,
each candidate, the evidence log, the open flags, and the
validator version. The finalist picker and the enforcement hook
recompute that receipt; a stale receipt blocks.

Usage:
  python3 present.py --ledger run.jsonl --sheet-out sheet.md \
      --receipt-out receipt.json [--decision select-finalist]
Exit 0 = sheet + receipt written. Exit 1 = refused, reasons printed.
Record the receipt in the ledger as a present_receipt event with
the receipt artifact path+sha256, and a visual_pick_sheet event
with the sheet artifact, before the finalist picker.
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import subprocess
import sys

VALIDATOR_VERSION = "0.33.0"
VALIDATOR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "gate_validator.py")


def load_events(path):
    events = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                events.append(json.loads(line))
    return events


def _flag_names(value):
    names = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, dict):
            if str(item.get("status") or "open").lower() in \
                    ("closed", "resolved", "fixed"):
                continue
            item = item.get("name") or item.get("flag")
        if str(item or "").strip():
            names.append(str(item).strip())
    return names


def _event_flag_names(event):
    names = []
    for field in ("open_flags", "defect_flags", "flags"):
        names += _flag_names(event.get(field))
    if str(event.get("origin") or "").lower() == "traced-suspect":
        names.append("traced-suspect")
    if event.get("kind") == "checker_skip" and event.get("tool"):
        names.append("checker-skip:" + str(event["tool"]))
    return names


def _comparison_flag_names(event):
    names = []
    if event.get("kind") != "comparison":
        return names
    for entry in event.get("candidates") or []:
        names += _flag_names(entry.get("open_flags"))
        if str(entry.get("origin") or "").lower() == \
                "traced-suspect":
            names.append("traced-suspect")
    return names


def open_flags(events):
    """Open defect flags, same computation the validator checks."""
    flags = []
    for event in events:
        for name in _event_flag_names(event) + \
                _comparison_flag_names(event):
            if name not in flags:
                flags.append(name)
    return flags


def _validator_problems(ledger_path):
    """Run the gate validator itself through G6 (M4)."""
    result = subprocess.run(
        [sys.executable, VALIDATOR, "--through", "G6",
         ledger_path],
        capture_output=True, text=True, check=False,
        shell=False)
    return [line[len("BLOCKED: "):]
            for line in result.stdout.splitlines()
            if line.startswith("BLOCKED: ")]


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _candidate_entries(events):
    for event in events:
        if event.get("kind") == "comparison":
            return [e for e in event.get("candidates") or []
                    if isinstance(e, dict)]
    return []


def _read_candidate(entry, base_dir):
    artifact = entry.get("artifact") or {}
    path = str(artifact.get("path") or "")
    full = path if os.path.isabs(path) else os.path.join(base_dir, path)
    try:
        with open(full, "rb") as handle:
            return path, handle.read()
    except OSError:
        return path, b""


SHEET_SIZES = (64, 32, 16)
IMAGE_TYPES = {".svg": "image/svg+xml", ".png": "image/png",
               ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".webp": "image/webp"}
_PAINT = re.compile(
    r"""(?P<head>\b(?:fill|stroke|stop-color|color)\s*(?:=\s*["']|:)\s*)"""
    r"""(?P<paint>#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|[a-zA-Z]+)""")
_KEEP_PAINT = {"none", "transparent", "inherit", "url", "white",
               "#fff", "#ffffff"}


def one_colour_svg(text):
    """Every paint becomes black; white stays as the knockout."""
    def flat(match):
        paint = match["paint"]
        return match[0] if paint.lower() in _KEEP_PAINT \
            else match["head"] + "#000000"
    return _PAINT.sub(flat, text)


def _image(data, mime, size, alt):
    """An image tag also keeps scripts inside an SVG from running."""
    encoded = base64.b64encode(data).decode("ascii")
    return (f'<img src="data:{mime};base64,{encoded}" '
            f'width="{size}" height="{size}" alt="{alt}">')


def _mark_lines(label, path, data):
    mime = IMAGE_TYPES.get(os.path.splitext(path)[1].lower())
    if not data or mime is None:
        return ["not rendered: candidate file is missing or is "
                "not an image"]
    name = html.escape(label, quote=True)
    lines = [f"{size}px: " + _image(data, mime, size,
                                    f"{name} at {size}px")
             for size in SHEET_SIZES]
    if mime != "image/svg+xml":
        return [*lines, "one-colour: not rendered (raster file; "
                        "needs a vector)"]
    flat = one_colour_svg(data.decode("utf-8", errors="replace"))
    return [*lines, "one-colour: " + " ".join(
        _image(flat.encode("utf-8"), mime, size,
               f"{name} one-colour at {size}px")
        for size in SHEET_SIZES)]


def render_sheet(events, base_dir, decision):
    """Sheet text: marks first, flags printed, never hidden."""
    flags = open_flags(events)
    lines = [f"# Visual pick sheet: {decision}", ""]
    if flags:
        lines.append("Open defect flags: " + ", ".join(flags))
    else:
        lines.append("Open defect flags: none")
    lines.append("")
    candidates = {}
    for entry in _candidate_entries(events):
        label = str(entry.get("candidate"))
        path, data = _read_candidate(entry, base_dir)
        digest = _sha256_bytes(data) if data else str(
            (entry.get("artifact") or {}).get("sha256") or "")
        candidates[label] = digest
        lines.append(f"## {label} - {entry.get('design_type', 'mark')}")
        lines.append(f"artifact: {path} sha256: {digest}")
        lines.append("")
        for line in _mark_lines(label, path, data):
            lines += [line, ""]
    return "\n".join(lines), candidates, flags


def present(ledger_path, sheet_out, receipt_out,
            decision="select-finalist"):
    """Validate through G6, render sheet, write receipt.

    Returns (problems, receipt_dict_or_None). On any validator
    problem nothing is written: presentation refuses.
    """
    base_dir = os.path.dirname(os.path.abspath(ledger_path))
    with open(ledger_path, "rb") as handle:
        ledger_bytes = handle.read()
    events = load_events(ledger_path)
    problems = _validator_problems(ledger_path)
    # Receipt/finalist checks belong to presentation itself; a
    # missing prior receipt is what present.py is here to create.
    problems = [p for p in problems
                if "present_receipt" not in p]
    if problems:
        return problems, None
    sheet_text, candidates, flags = render_sheet(
        events, base_dir, decision)
    sheet_bytes = sheet_text.encode("utf-8")
    with open(sheet_out, "wb") as handle:
        handle.write(sheet_bytes)
    receipt = {
        "decision": decision,
        "validator_version": VALIDATOR_VERSION,
        "generated_by": "present.py",
        "sheet": {"path": sheet_out,
                  "sha256": _sha256_bytes(sheet_bytes)},
        "candidates": candidates,
        "evidence_log_sha256": _sha256_bytes(ledger_bytes),
        "open_flags": flags,
    }
    with open(receipt_out, "w", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return [], receipt


SKETCH_LABEL = ("SKETCHES - exploration only. Not candidates: no name "
                "clearance, contrast check or similarity search was "
                "done, and there is no kit.")


def sketch_problems(files):
    """files: list of (path, bytes)."""
    problems = [f"sketch {os.path.basename(path)} is not a drawn SVG"
                for path, data in files
                if path.lower().endswith(".svg")
                and b"<svg" not in data.lower()]
    distinct = {hashlib.sha256(data).hexdigest()
                for _path, data in files if data}
    if len(distinct) < 3:
        problems.append("sketch: need 3 different image files, found "
                        f"{len(distinct)}")
    return problems


def sketch_sheet(folder, sheet_out):
    """One labelled page with every sketch at real sizes."""
    files = []
    for name in sorted(os.listdir(folder)):
        if os.path.splitext(name)[1].lower() in IMAGE_TYPES:
            path = os.path.join(folder, name)
            with open(path, "rb") as handle:
                files.append((path, handle.read()))
    problems = sketch_problems(files)
    if problems:
        return problems
    body = [f"<h1>{SKETCH_LABEL}</h1>"]
    for path, data in files:
        label = os.path.splitext(os.path.basename(path))[0]
        body.append(f"<h2>Sketch: {html.escape(label)}</h2>")
        body += [f"<p>{line}</p>"
                 for line in _mark_lines(label, path, data)]
    with open(sheet_out, "w", encoding="utf-8") as handle:
        handle.write('<!DOCTYPE html>\n<html lang="en"><head>'
                     '<meta charset="utf-8"><title>Sketches</title>'
                     '</head>\n<body>\n' + "\n".join(body)
                     + "\n</body></html>\n")
    return []


def _print_problems(problems):
    for problem in problems:
        print(f"BLOCKED: {problem}")
    return 1 if problems else 0


def main(argv):
    if "--sketches" in argv:
        return sketch_main(argv)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", required=True)
    parser.add_argument("--sheet-out", required=True)
    parser.add_argument("--receipt-out", required=True)
    parser.add_argument("--decision", default="select-finalist")
    args = parser.parse_args(argv[1:])
    problems, receipt = present(args.ledger, args.sheet_out,
                                args.receipt_out, args.decision)
    if problems:
        return _print_problems(problems)
    print(f"OK: sheet {args.sheet_out} receipt {args.receipt_out} "
          f"open_flags={receipt['open_flags']}")
    return 0


def sketch_main(argv):
    parser = argparse.ArgumentParser(prog="present.py")
    parser.add_argument("--sketches", required=True)
    parser.add_argument("--sheet-out", required=True)
    args = parser.parse_args(argv[1:])
    return _print_problems(sketch_sheet(args.sketches, args.sheet_out))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
