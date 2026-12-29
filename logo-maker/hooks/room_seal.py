"""Keep rooms and judges from reading each other's files.

A sub-agent carries an agent_id in every hook call; the main
conversation has none and may read everything. The first sub-agent
to write a file under a sealed folder owns it. Any other sub-agent
is refused. Reads names only, so a wildcard over a parent folder in
a shell command is missed.
"""
import hashlib
import json
import os
import re

OWNERS = "room-owners.jsonl"
OPEN_STAGES = ("deliver", "done", "stopped")
SHELLS = ("bash", "powershell")
CREATORS = SHELLS + ("write", "edit", "multiedit", "notebookedit")
_FOLDER_TOKEN = re.compile(
    r"[^\s\"'|;&<>()=]*(?:/(?:rooms|judges)\b|\b(?:rooms|judges)/)"
    r"[^\s\"'|;&<>()]*", re.IGNORECASE)


def _real(path):
    return os.path.normcase(os.path.realpath(path))


def _inside(path, folder):
    return path == folder or path.startswith(folder + os.sep)


def _sealed_folders(root, marker):
    stage = marker.get("stage")
    if marker.get("mode") == "sketch" or stage in OPEN_STAGES:
        return []
    names = ["judges"] + (["rooms"] if stage == "rooms" else [])
    return [_real(os.path.join(root, "out", name)) for name in names]


def _owner(run_dir, path):
    try:
        with open(os.path.join(run_dir, OWNERS),
                  encoding="utf-8") as handle:
            claims = [json.loads(line) for line in handle
                      if line.strip()]
    except OSError:
        return ""
    return next((claim["agent"] for claim in claims
                 if claim.get("path") == path), "")


def _claim(run_dir, path, agent):
    with open(os.path.join(run_dir, OWNERS), "a",
              encoding="utf-8") as handle:
        handle.write(json.dumps({"path": path, "agent": agent}) + "\n")


def _shell_targets(tool_input):
    command = str(tool_input.get("command") or "").replace("\\", "/")
    only_mkdir = command.strip().startswith("mkdir") \
        and not re.search(r"[;&|\n]", command)
    return [] if only_mkdir else _FOLDER_TOKEN.findall(command)


def _file_targets(name, tool_input):
    path = next((str(tool_input[key]) for key in
                 ("file_path", "notebook_path", "path")
                 if tool_input.get(key)), "")
    pattern = str(tool_input.get("pattern") or "")
    if name == "glob" and "/" in pattern:
        path = os.path.join(path, pattern)
    if name == "grep":
        path = path or "."
    return [path] if path else []


def _claimable(path):
    """A new file with a real name; not a folder or a wildcard."""
    return not os.path.exists(path) and "*" not in path \
        and bool(os.path.splitext(path)[1])


def _searches_sealed(path, folders):
    return any(os.path.isdir(folder) and _inside(folder, path)
               for folder in folders)


def _path_refusal(run_dir, path, agent, creates):
    owner = _owner(run_dir, path)
    if owner == agent:
        return ""
    if owner or not creates or not _claimable(path):
        return ("rooms and judges are sealed from each other: "
                "a sub-agent reads and writes only its own file")
    _claim(run_dir, path, agent)
    return ""


def refusal(payload, marker, root):
    """Why this sub-agent may not touch the file, or ""."""
    folders = _sealed_folders(root, marker)
    if not payload.get("agent_id") or not folders:
        return ""
    agent = hashlib.sha256(
        str(payload["agent_id"]).encode()).hexdigest()
    name = str(payload.get("tool_name") or "").lower()
    tool_input = payload.get("tool_input") or {}
    targets = _shell_targets(tool_input) if name in SHELLS \
        else _file_targets(name, tool_input)
    cwd = str(payload.get("cwd") or root)
    paths = [_real(os.path.join(cwd, target)) for target in targets]
    if name == "grep" and _searches_sealed(paths[0], folders):
        return ("this search covers other rooms' files: search one "
                "file or a folder without rooms/judges")
    run_dir = os.path.join(root, ".branding-run")
    return next(filter(None, (
        _path_refusal(run_dir, path, agent, name in CREATORS)
        for path in paths
        if any(_inside(path, folder) for folder in folders))), "")
