"""Packaging tests. Run: python3 -m unittest discover -s scripts"""

import pathlib
import tempfile
import unittest
import zipfile

import package_skill

SOURCE = {
    "SKILL.md": "---\nname: x\nversion: 1.0\npermissions: [network]\n---\nRead logo-maker/SKILL.md\n",
    "logo-maker/SKILL.md": "---\nname: logo\n---\n# Logo\n",
    "logo-maker/tools/run.py": "print(1)\n",
    "logo-maker/tools/test_run.py": "",
    ".github/workflows/a.yml": "",
    "hooks/hooks.json": "{}",
}


def build(target):
    return package_skill.build(list(SOURCE), lambda p: SOURCE[p].encode(), target)


class PackageTest(unittest.TestCase):
    def test_one_skill_md_and_skips_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / "a.zip"
            skipped = build(target)
            with zipfile.ZipFile(target) as archive:
                names = archive.namelist()
                root = archive.read("branding-maker/SKILL.md").decode()
        self.assertEqual([n for n in names if n.endswith("SKILL.md")],
                         ["branding-maker/SKILL.md"])
        self.assertIn("branding-maker/logo-maker/PIPELINE.md", names)
        self.assertIn("metadata:\n  version: 1.0\n  permissions: [network]", root)
        self.assertIn("logo-maker/PIPELINE.md", root)
        self.assertEqual(skipped, [".github/workflows/a.yml", "hooks/hooks.json",
                                   "logo-maker/tools/test_run.py"])

    def test_same_input_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = pathlib.Path(tmp) / "a.zip", pathlib.Path(tmp) / "b.zip"
            build(first)
            build(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())


if __name__ == "__main__":
    unittest.main()
