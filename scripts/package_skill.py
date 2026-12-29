"""Build the single-skill package described in PACKAGING.md.

Usage: python3 scripts/package_skill.py <output.zip>

Runs the unit tests, then writes a zip with one root SKILL.md. Nested
SKILL.md files become PIPELINE.md, version/permissions move under
metadata, and dev/CI files are left out and listed. The same commit
always gives the same bytes. Files come from `git ls-files`, so
untracked files never ship.
"""

import pathlib
import re
import subprocess
import sys
import zipfile
from collections.abc import Callable

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEST_DIRS = ("brand-naming/checkers", "logo-maker/checkers", "logo-maker/tools", "scripts")
# hooks/ and .claude-plugin/ only work in a plugin install, not a skill upload.
# logo-studio/ is the separate new path; it is not part of this package yet.
SKIP_DIRS = (".claude-plugin", ".github", ".skillspector", ".slopthreshold", "docs",
             "hooks", "logo-studio", "scripts", "skills")
SKIP_FILES = {".editorconfig", ".gitignore", "CODEOWNERS", "PACKAGING.md", "README.md", "zh.json"}
NESTED = ("brand-naming/SKILL.md", "logo-maker/SKILL.md")
FIXED_TIME = (2020, 1, 1, 0, 0, 0)
NO_HOOKS = ("\nThis packaged copy has no host hook: declare enforcement none, "
            "label the run provisional, and never package a kit.\n")


def is_skipped(path: str) -> bool:
    parts = pathlib.PurePosixPath(path).parts
    return parts[0] in SKIP_DIRS or path in SKIP_FILES or parts[-1].startswith("test_")


def packaged_name(path: str) -> str:
    return path.replace("SKILL.md", "PIPELINE.md") if path in NESTED else path


def move_metadata(text: str) -> str:
    """Put version and permissions under metadata in the frontmatter."""
    _, front, body = text.split("---\n", 2)
    lines = front.splitlines()
    moved = [line for line in lines if re.match(r"(version|permissions):", line)]
    kept = [line for line in lines if line not in moved]
    block = ["metadata:", *("  " + line for line in moved)] if moved else []
    return "---\n" + "\n".join(kept + block) + "\n---\n" + body


def packaged_text(path: str, text: str) -> str:
    if path == "SKILL.md":
        text = move_metadata(text) + NO_HOOKS
    elif path in NESTED:
        text = text.split("---\n", 2)[2]
    for nested in NESTED:
        text = text.replace(nested, packaged_name(nested))
    return text


def build(files: list[str], read: Callable[[str], bytes], output: str) -> list[str]:
    """Write the zip; return the paths that were left out."""
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            if is_skipped(path):
                continue
            data = read(path)
            if path.endswith(".md"):
                data = packaged_text(path, data.decode("utf-8")).encode("utf-8")
            info = zipfile.ZipInfo("branding-maker/" + packaged_name(path), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return sorted(path for path in files if is_skipped(path))


def tests_pass() -> bool:
    return all(subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", folder],
        cwd=ROOT, check=False).returncode == 0 for folder in TEST_DIRS)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: package_skill.py <output.zip>")
        return 2
    if not tests_pass():
        print("BLOCKED: tests failed, nothing packaged")
        return 1
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True,
                            capture_output=True, text=True).stdout
    files = [path for path in listed.split("\0") if path]
    skipped = build(files, lambda path: (ROOT / path).read_bytes(), argv[1])
    print("Skipped files:\n" + "\n".join("- " + path for path in skipped))
    print(f"OK: {argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
