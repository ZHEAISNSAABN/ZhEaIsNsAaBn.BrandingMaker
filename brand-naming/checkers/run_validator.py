"""Validate naming run ledger; block delivery missing gates."""

REQUIRED = [
    "intake",
    "homework",
    "rooms",
    "provenance",
    "dirty",
    "orbit_search",
    "availability",
    "decision",
    "skipped_gates_disclosure",
]


def validate(run):
    errors = []
    stages = run.get("stages", {})
    for stage in REQUIRED:
        entry = stages.get(stage)
        if entry is None:
            errors.append(f"missing stage {stage}")
        elif not isinstance(entry, dict) or not entry.get("artifact"):
            errors.append(f"stage {stage} missing artifact")
        elif not entry.get("timestamp"):
            errors.append(f"stage {stage} missing timestamp")
        elif entry.get("status") == "degraded" and run.get("label") != "provisional":
            errors.append(f"degraded stage {stage} requires provisional")
    intake = stages.get("intake", {})
    for field in ("approver", "timing"):
        value = intake.get(field, {})
        if isinstance(value, dict) and value.get("source") != "user-stated":
            errors.append(f"intake {field} not user-stated")
    winner = run.get("winner")
    checked = stages.get("winner_checked", [])
    if winner and winner not in checked:
        errors.append("winner not checked")
    caps = run.get("capabilities", {})
    if not caps.get("rooms") and run.get("label") != "provisional":
        errors.append("no rooms must label provisional")
    if not caps.get("search") and run.get("label") != "provisional":
        errors.append("no search must label provisional")
    return {"ok": not errors, "errors": errors, "block_delivery": bool(errors)}
