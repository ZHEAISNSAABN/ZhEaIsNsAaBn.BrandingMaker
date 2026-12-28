import contextlib
import hashlib
import io
import json
import pathlib
import tempfile
import unittest

from run_validator import REQUIRED, main, validate


def passing_run(folder):
    """An honest record: every artifact is a real file in the folder."""
    stages = {}
    for name in REQUIRED:
        data = name.encode()
        (folder / name).write_bytes(data)
        stages[name] = {"artifact": name, "timestamp": "2026-12-23",
                        "sha256": hashlib.sha256(data).hexdigest()}
    stages["intake"].update(approver={"source": "user-stated"},
                            timing={"source": "user-stated"})
    stages["orbit_search"]["variants_count"] = 10
    stages["provenance"]["records"] = [{"root": "r", "construction": "blend"}]
    stages["winner_checked"] = ["X"]
    searched = [f"variant {i}" for i in range(10)]
    (folder / "round-log.jsonl").write_text(
        "\n".join(json.dumps({"type": "query", "query": q}) for q in searched),
        encoding="utf-8")
    return {"winner": "X", "stages": stages, "searched_variants": searched,
            "capabilities": {"rooms": True, "search": True},
            "judge_packets": [{"packet_sha": "a" * 64}], "picker_used": True,
            "skipped_checkers_declared": True}


def run_main(folder, run):
    path = folder / "run.json"
    path.write_text(json.dumps(run), encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(["run_validator.py", str(path)])
    return code, out.getvalue()


class TestCommandLine(unittest.TestCase):
    def test_honest_run_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            self.assertEqual(run_main(folder, passing_run(folder)),
                             (0, "OK: naming delivery allowed\n"))

    def test_missing_winner_and_round_log_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            run = passing_run(folder)
            del run["winner"]
            (folder / "round-log.jsonl").unlink()
            code, out = run_main(folder, run)
        self.assertEqual(code, 1)
        self.assertIn("BLOCKED: winner missing", out)
        self.assertIn("BLOCKED: round log missing", out)

    def test_unreadable_record_blocks(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["run_validator.py", "/nope.json"]), 1)


class TestRunValidator(unittest.TestCase):
    def test_blocks(self):
        self.assertTrue(validate({"winner": "X", "stages": {}})["block_delivery"])

    def test_assumed(self):
        stages = {
            name: {"artifact": "x", "timestamp": "2026-12-23"}
            for name in [
                "homework",
                "rooms",
                "provenance",
                "dirty",
                "orbit_search",
                "availability",
                "decision",
                "skipped_gates_disclosure",
            ]
        }
        stages["intake"] = {"artifact": "x", "timestamp": "2026-12-23",
            "approver": {"source": "assumed"},
            "timing": {"source": "user-stated"},
        }
        stages["winner_checked"] = ["X"]
        run = {"winner": "X", "label": "provisional", "capabilities": {}, "stages": stages}
        self.assertFalse(validate(run)["ok"])


if __name__ == "__main__":
    unittest.main()
