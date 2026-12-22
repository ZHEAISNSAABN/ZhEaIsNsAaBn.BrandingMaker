"""Golden harness scoring: false-pass primary, confusion, smoke label."""
import math


def score(cases):
    """cases: dicts expected/actual in kill/flag/pass."""
    n = len(cases)
    false_pass = sum(1 for c in cases if c["expected"] == "kill" and c["actual"] == "pass")
    false_kill = sum(1 for c in cases if c["expected"] == "pass" and c["actual"] == "kill")
    correct = sum(1 for c in cases if c["expected"] == c["actual"])
    p = correct / n if n else 0
    half = 1.96 * math.sqrt(p * (1 - p) / n) if n else 0
    return {"n": n, "false_pass": false_pass, "false_kill": false_kill,
            "accuracy": round(p, 3), "ci95_half_width": round(half, 3),
            "label": "calibration" if n >= 100 else "smoke/regression-not-calibration"}
