"""Validate naming run ledger; block delivery missing gates.

Usage: python3 run_validator.py <run.json>
Exit 0 = passed. Exit 1 = blocked, one "BLOCKED: reason" line each.
Exit 2 = wrong usage. Artifact paths resolve from the record's folder.
"""

import hashlib
import json
import os
import pathlib
import sys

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


def missing_evidence(run):
    """validate() reads some files only if they exist; a gate that is
    skipped when its file is absent is not a gate."""
    errors = []
    base_path = pathlib.Path(run.get("artifact_base", "."))
    acceptance = run.get("provisional_acceptance")
    accepted = acceptance.get("gaps", []) if isinstance(acceptance, dict) else []
    if run.get("mode") != "pre_pick" and not run.get("winner"):
        errors.append("winner missing")
    searched = run.get("capabilities", {}).get("search")
    if searched and "round_log" not in accepted \
            and not (base_path / "round-log.jsonl").is_file():
        errors.append("round log missing: searches cannot be proven")
    return errors


def validate(run):
    errors = []
    stages = run.get("stages", {})
    required = [s for s in REQUIRED if not (run.get("mode") == "pre_pick" and s == "decision")]
    for stage in required:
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
        if isinstance(value, dict) and value.get("source") not in ("user-stated", "suggested-accepted-captured"):
            errors.append(f"intake {field} not user-stated")
        if isinstance(value, dict) and value.get("source") == "suggested-accepted-captured" and not value.get("acceptance_capture"):
            errors.append(f"intake {field} accepted suggestion not captured")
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
    base = run.get("artifact_base", ".")
    for stage, entry in stages.items():
        if isinstance(entry, dict) and entry.get("artifact"):
            path = os.path.join(base, entry["artifact"])
            if not os.path.isfile(path):
                errors.append(f"stage {stage} artifact does not exist")
            elif entry.get("sha256"):
                digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
                if digest != entry["sha256"]:
                    errors.append(f"stage {stage} artifact hash mismatch")
            else:
                errors.append(f"stage {stage} artifact sha256 missing")
    for ptr in run.get("evidence_pointers", []):
        path = os.path.join(base, ptr.get("path", ""))
        if not os.path.isfile(path):
            errors.append("evidence pointer file does not exist")
        elif hashlib.sha256(open(path, "rb").read()).hexdigest() != ptr.get("sha256"):
            errors.append("evidence pointer hash mismatch")
    for pkt in packets:
        if pkt.get("packet_sha") == "0" * 64:
            errors.append("judge packet sha is placeholder")
    if len(set(searched)) >= 10 and all(len(str(s)) <= 1 for s in searched):
        errors.append("searched variants are placeholder tokens")
    # Evidence files, not typed claims
    base_path = pathlib.Path(base)
    accepted = set((run.get("provisional_acceptance") or {}).get("gaps", [])) if isinstance(run.get("provisional_acceptance"), dict) else set()
    summary_path = base_path / "su-summary.json"
    if run.get("search_claimed") or summary_path.exists():
        try:
            summary = json.loads(summary_path.read_text("utf-8"))
            if not summary.get("all_floors_pass") and "search_floors" not in accepted:
                errors.append("search floors failed and were not accepted by name")
        except (OSError, ValueError):
            errors.append("search summary missing or unreadable")
    log_path = base_path / "round-log.jsonl"
    if log_path.exists():
        try:
            events = [json.loads(x) for x in log_path.read_text("utf-8").splitlines() if x.strip()]
            logged = {str(e.get("query", "")).lower() for e in events if e.get("type") == "query"}
            missing = [q for q in searched if str(q).lower() not in logged]
            if missing:
                errors.append(f"variants never searched: {missing}")
        except ValueError:
            errors.append("round log unreadable")
    rooms_dir = base_path / "out" / "rooms"
    if rooms_dir.exists() and len(list(rooms_dir.glob("*.md"))) < 3:
        errors.append("fewer than 3 room outputs on disk")
    # Availability before pick, named gaps
    if run.get("mode") == "pre_pick" and not run.get("availability_checked_before_pick"):
        errors.append("availability not checked before pick")
    if run.get("label") == "provisional" and isinstance(run.get("provisional_acceptance"), dict) and not accepted:
        errors.append("provisional gaps not named")
    return {"ok": not errors, "errors": errors, "block_delivery": bool(errors)}


def main(argv):
    if len(argv) != 2:
        print("usage: run_validator.py <run.json>")
        return 2
    record = pathlib.Path(argv[1])
    try:
        run = json.loads(record.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"BLOCKED: run record unreadable: {error}")
        return 1
    if not isinstance(run, dict):
        print("BLOCKED: run record is not a JSON object")
        return 1
    run["artifact_base"] = str(record.parent / run.get("artifact_base", "."))
    errors = validate(run)["errors"] + missing_evidence(run)
    for error in errors:
        print(f"BLOCKED: {error}")
    if not errors:
        print("OK: naming delivery allowed")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
