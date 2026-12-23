"""Validate naming run ledger; block delivery missing gates."""
REQUIRED=["intake","homework","rooms","provenance","dirty","orbit_search","availability","decision","skipped_gates_disclosure"]
def validate(run):
    errors=[]
    stages=run.get("stages",{})
    for s in REQUIRED:
        if s not in stages: errors.append(f"missing stage {s}")
    intake=stages.get("intake",{})
    for f in ("approver","timing"):
        v=intake.get(f,{})
        if isinstance(v,dict) and v.get("source")!="user-stated": errors.append(f"intake {f} not user-stated")
    winner=run.get("winner")
    checked=stages.get("winner_checked",[])
    if winner and winner not in checked: errors.append("winner not checked")
    caps=run.get("capabilities",{})
    if not caps.get("rooms") and run.get("label")!="provisional": errors.append("no rooms must label provisional")
    if not caps.get("search") and run.get("label")!="provisional": errors.append("no search must label provisional")
    return {"ok":not errors,"errors":errors,"block_delivery":bool(errors)}
