# Stage card: deliver

Goal: final disclosure from logs. Full mode: kit only after full validator passes. Concept mode: report only, no kit.
Kit files live only in out/kit at full deliver with validator + receipt passing; concept/sketch kit writes are denied by the hook.
Export with `run.py export` (code copies from disk, hash manifest, never overwrites); do not assemble a delivery bundle by hand.
Judge evidence at any stage: `run.py export --judge` (read-only, NOT DELIVERY, problems listed). Send the judge-export.md it prints, unchanged.
