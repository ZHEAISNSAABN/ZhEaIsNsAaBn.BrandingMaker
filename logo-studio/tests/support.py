"""Shared by the Logo Studio tests."""
from __future__ import annotations

import contextlib
import io
import os
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

# sibling imports after sys.path setup
import studio  # noqa: E402

FONT = str(HERE / "fonts" / "cairo-test.ttf")
OLD_TOOLS = HERE.parents[1] / "logo-maker" / "tools"


class InFolder(unittest.TestCase):
    """Each test works in its own empty folder."""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = pathlib.Path(holder.name).resolve()
        self.addCleanup(os.chdir, pathlib.Path.cwd())
        os.chdir(self.root)

    def run_studio(self, *arguments: str) -> tuple[int, str]:
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = studio.main(list(arguments))
        return code, said.getvalue()
