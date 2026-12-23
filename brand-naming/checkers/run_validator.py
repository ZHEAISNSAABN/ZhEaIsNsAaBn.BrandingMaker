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
    if run.get("label") == "provisional" and not run.get("provisional_acceptance"):
        errors.append("provisional requires Approver explicit acceptance")
    intake_ts = stages.get("intake", {}).get("timestamp", "")
    rooms_ts = stages.get("rooms", {}).get("timestamp", "")
    if intake_ts and rooms_ts and intake_ts > rooms_ts:
        errors.append("intake after generation")
    if stages.get("orbit_search", {}).get("variants_count", 0) < 10:
        errors.append("orbit variants below 10")
    if run.get("availability_unknown") and not run.get("availability_unknown_disclosed"):
        errors.append("availability unknown not disclosed")
    prov = stages.get("provenance", {}).get("records", [])
    if not prov or any(not r.get("root") or not r.get("construction") for r in prov):
        errors.append("provenance records missing root/construction")
    if run.get("search_claimed") and not run.get("search_diagnostic"):
        errors.append("search claimed without counted diagnostic")
    if run.get("orchestrator_cut"):
        errors.append("orchestrator judging cut forbidden")
    for acc in run.get("acceptances", []):
        if not acc.get("scope"):
            errors.append("acceptance missing exact scope")
    searched = run.get("searched_variants", [])
    if len(set(searched)) < 10:
        errors.append("searched variants not distinct")
    if len(searched) < 10:
        errors.append("searched variants below 10 computed")
    if run.get("variants_searched") is not None and run.get("variants_searched") != len(searched):
        errors.append("hand-typed variants_searched mismatch")
    if run.get("log_backfilled"):
        errors.append("log backfilled not live")
    packets = run.get("judge_packets", [])
    if not packets or any(len(x.get("packet_sha", "")) != 64 for x in packets):
        errors.append("judge packets missing sha")
    langs = " ".join(run.get("languages", [])).lower()
    if any(x in langs for x in ("arab", "egypt")):
        if not run.get("dialect_homophone_checked"):
            errors.append("dialect homophone gate missing")
        if not run.get("arabic_franco_orbit"):
            errors.append("arabic franco orbit missing")
    if run.get("checkers_skipped") and not run.get("checker_skip_records"):
        errors.append("checker skips unrecorded")
    if run.get("sealing_level") != "fresh_context" and run.get("blind_claimed"):
        errors.append("blind claimed without fresh context")
    if not run.get("picker_used") and not run.get("picker_fallback_reason"):
        errors.append("rich picker missing")
    if run.get("gate_results") and not run.get("gate_disclosure"):
        errors.append("gate disclosure missing")
    if run.get("checkers_read_not_run") and not run.get("checker_run_artifacts"):
        errors.append("checker run artifacts missing")
    if run.get("finalists") != run.get("judge_advanced") and not run.get("finalist_diff_logged"):
        errors.append("finalist diff unlogged")
    if run.get("evidence_pointers") and any(len(x.get("sha256", "")) != 64 for x in run["evidence_pointers"]):
        errors.append("evidence pointer hash missing")
    if run.get("intake_provenance") == "suggested_accepted" and run.get("intake_claimed_user_stated"):
        errors.append("intake provenance misclaimed")
    if not run.get("skipped_checkers_declared"):
        errors.append("skipped checkers undeclared")
    return {"ok": not errors, "errors": errors, "block_delivery": bool(errors)}
