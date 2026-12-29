"""Enforcement tests: present.py receipt + PreToolUse hook (M1/M4)."""
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
# sibling tool import after sys.path setup
import present as present_tool  # noqa: E402
# sibling fixture import after sys.path setup
import test_gate_validator as fixture  # noqa: E402

sys.path.insert(
    0, str(pathlib.Path(__file__).resolve().parent.parent
           / "hooks"))
# sibling hook import after sys.path setup
import enforcement_hook as hook  # noqa: E402


def write_ledger(events, directory):
    path = pathlib.Path(directory) / "run.jsonl"
    path.write_text("\n".join(json.dumps(e) for e in events),
                    encoding="utf-8")
    witness_dir = pathlib.Path(directory) / ".branding-run"
    witness_dir.mkdir(parents=True, exist_ok=True)
    (witness_dir / "user-prompts.jsonl").write_text(
        "\n".join(json.dumps(entry) for entry in (
            {"prompt_sha256": "b" * 64,
             "ts": "2026-12-23T08:10:30+02:00"},
            {"prompt_sha256": "c" * 64,
             "ts": "2026-12-23T08:37:30+02:00"})) + "\n",
        encoding="utf-8")
    return str(path)


class PresentTest(unittest.TestCase):
    def test_honest_run_present_writes_sheet_and_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = write_ledger(fixture.full_events(), tmp)
            sheet = str(pathlib.Path(tmp) / "sheet.md")
            receipt = str(pathlib.Path(tmp) / "receipt.json")
            problems, body = present_tool.present(
                ledger, sheet, receipt)
            self.assertEqual(problems, [])
            self.assertEqual(body["validator_version"], "0.34.0")
            self.assertEqual(body["open_flags"], [])
            self.assertEqual(
                body["candidates"]["A"],
                fixture.SVG_A["sha256"])
            sheet_text = pathlib.Path(sheet).read_text(
                encoding="utf-8")
            self.assertIn("Open defect flags: none", sheet_text)
            for size in (64, 32, 16):
                self.assertIn(f'width="{size}"', sheet_text)
            self.assertIn("A one-colour at 16px", sheet_text)

    def test_one_colour_flattens_paint_and_keeps_knockout(self):
        flat = present_tool.one_colour_svg(
            '<g fill="#c62828" stroke="rgb(1,2,3)">'
            '<path style="fill:teal" stroke="none"/>'
            '<path fill="#ffffff"/><path fill="url(#g)"/></g>')
        self.assertEqual(
            flat, '<g fill="#000000" stroke="#000000">'
            '<path style="fill:#000000" stroke="none"/>'
            '<path fill="#ffffff"/><path fill="url(#g)"/></g>')

    def test_present_refuses_failing_ledger(self):
        events = [e for e in fixture.full_events()
                  if not (e["kind"] == "gate"
                          and e.get("gate") == "G6")]
        with tempfile.TemporaryDirectory() as tmp:
            ledger = write_ledger(fixture.restamp(events), tmp)
            sheet = pathlib.Path(tmp) / "sheet.md"
            receipt = pathlib.Path(tmp) / "receipt.json"
            problems, body = present_tool.present(
                ledger, str(sheet), str(receipt))
            self.assertTrue(problems)
            self.assertIsNone(body)
            self.assertFalse(sheet.exists())
            self.assertFalse(receipt.exists())

    def test_present_prints_open_flags_on_sheet(self):
        events = fixture.full_events()
        fixture.find(events, "comparison")["candidates"][0][
            "origin"] = "traced-suspect"
        fixture.find(events, "disclosure")["disclosed_flags"] = [
            "traced-suspect"]
        with tempfile.TemporaryDirectory() as tmp:
            ledger = write_ledger(fixture.rechain(events), tmp)
            sheet = str(pathlib.Path(tmp) / "sheet.md")
            receipt = str(pathlib.Path(tmp) / "receipt.json")
            problems, body = present_tool.present(
                ledger, sheet, receipt)
            # Receipt in the ledger predates the flag, so the
            # stale receipt is filtered at presentation; the new
            # receipt must carry the flag.
            self.assertEqual(problems, [])
            self.assertEqual(body["open_flags"], ["traced-suspect"])
            self.assertIn(
                "traced-suspect",
                pathlib.Path(sheet).read_text(encoding="utf-8"))


class HookTest(unittest.TestCase):
    def _marker(self, tmp, events=None, **extra):
        ledger = write_ledger(
            events if events is not None
            else fixture.full_events(), tmp)
        marker = {"ledger": ledger}
        marker.update(extra)
        return marker

    def test_outside_active_run_allows(self):
        result = hook.decide(
            {"tool_name": "AskUserQuestion", "tool_input": {}},
            None)
        self.assertEqual(result["decision"], "allow")

    def test_always_deny_test_mode_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._marker(tmp, test_mode="always_deny")
            result = hook.decide(
                {"tool_name": "AskUserQuestion",
                 "tool_input": {"stage": "logo-finalist"}}, marker)
            self.assertEqual(result["decision"], "deny")

    def test_untagged_picker_during_run_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion", "tool_input": {}},
                self._marker(tmp))
            self.assertEqual(result["decision"], "deny")
            self.assertIn("untagged", result["reason"])

    def test_direction_stage_honest_ledger_allows(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion",
                 "tool_input": {"stage": "logo-direction"}},
                self._marker(tmp))
            self.assertEqual(result["decision"], "allow",
                             result["reason"])

    def test_finalist_without_receipt_denied(self):
        events = [e for e in fixture.full_events()
                  if e["kind"] != "present_receipt"]
        with tempfile.TemporaryDirectory() as tmp:
            marker = self._marker(tmp, fixture.restamp(events))
            result = hook.decide(
                {"tool_name": "AskUserQuestion",
                 "tool_input": {"stage": "logo-finalist"}}, marker)
            self.assertEqual(result["decision"], "deny")
            self.assertIn("present_receipt", result["reason"])

    def test_finalist_with_receipt_allows(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "AskUserQuestion",
                 "tool_input": {"stage": "logo-finalist"}},
                self._marker(tmp))
            self.assertEqual(result["decision"], "allow",
                             result["reason"])

    def test_non_picker_tool_allows_during_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = hook.decide(
                {"tool_name": "Read", "tool_input": {}},
                self._marker(tmp))
            self.assertEqual(result["decision"], "allow")


if __name__ == "__main__":
    unittest.main()
