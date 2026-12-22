"""Intake completeness validator. Missing required = rooms do not start."""
REQUIRED = ("what_naming", "offer", "languages", "audience", "geography",
            "scripts", "pronunciation_target", "approver", "timing")
EXPLICIT_UNKNOWN_OK = ("veto_holders", "budget", "incumbent", "forbidden")
NO_INFERENCE = ("languages", "audience", "geography", "approver")


def validate(intake):
    intake = intake or {}
    missing = [f for f in REQUIRED if not intake.get(f)]
    unknown = [f for f in EXPLICIT_UNKNOWN_OK if f not in intake]
    return {"complete": not missing, "missing_required": missing,
            "missing_explicit_unknown_fields": unknown,
            "rooms_may_start": not missing}
