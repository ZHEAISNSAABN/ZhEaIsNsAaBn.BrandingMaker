# Module 09 - Consumer layer (v0.11)

For any host running this skill outside the foundry environment.

## Preflight (before generation, recorded in ledger)

Record true/false for each: `subagents`, `search`, `ai_hero`,
`network`, `tools`, `human_approver`. Unknown counts as false.

## Degraded modes

| Missing | Mode | Output label | Kit allowed |
|---|---|---|---|
| subagents | separate labelled passes, human selects | provisional | no |
| ai_hero | deterministic construction only | concept sketch | no |
| search/network | audit/knockout/availability = unknown | provisional | no |
| human_approver | generate only, no selection | unselected | no |
| approved handoff | run on provisional name | provisional | no |
| none | full process | identity candidate | yes, after validator |

## Ledger events (JSONL, append-only)

`{"kind":"preflight","capabilities":{...}}`
`{"kind":"handoff","approved":true}` or `{"kind":"handoff","approved":false,"provisional":true}`
`{"kind":"gate","gate":"G0"}` ... G0-G6 required before packaging
`{"kind":"checker","name":"contrast","value":3.4}` threshold 3.0
`{"kind":"checker","name":"cvd","value":3.1}` threshold 3.0
`{"kind":"disclosure","skipped":[],"degraded":[]}`
`{"kind":"package","kit":true}` only after validator passes

## Gate validator

`python3 tools/gate_validator.py run-ledger.jsonl`
Exit 0 = packaging allowed. Exit 1 = blocked, reasons printed.
Run it before zipping/shipping any kit. A kit shipped without a
passing validator run recorded in the ledger is a process breach.

## Skipped-gates disclosure (mandatory final section)

List every gate/seat: done / degraded (how) / skipped (why) / unknown.
Name missing capabilities plainly. Never bury degradation in prose.

## v0.10 ledger requirements

Every event: `seq` strictly increasing, `ts` ISO-8601 non-decreasing,
`hash` chain (see tools/gate_validator.py event_hash). Before G0:
`{"kind":"spec_attestation","spec_version":"0.10","spec_sha256":"<sha256 of SPEC.md read>"}`.
Gate pass: `{"kind":"gate","gate":"G0","status":"pass","artifact":{"path":"...","sha256":"..."}}`
(degraded/skipped status never satisfies a gate).
Font: `{"kind":"font","family":"...","licence":"OFL-1.1","source":"..."}`.
Size proofs: `{"kind":"size_proof","px":16,"artifact":{...}}` and px 32.
Provisional handoff: concept exploration allowed, kit packaging blocked.

## v0.11 provisional acceptance and mid-run gates

Provisional is a state, not permission: provisional/degraded work
requires explicit Approver acceptance recorded in the ledger before
proceeding; silence is not acceptance. Provisional handoff: concept
exploration allowed, kit packaging blocked.

Stop-and-ask triggers: unapproved handoff, any missing capability,
any degraded mode. Before any gate/generation event, record:
`{"kind":"provisional_acceptance","accepted_by":"<Approver name>","scope":"<what was accepted>"}`
Self-granted acceptance (consumer/model/agent) blocks. No acceptance
= stop after preflight and ask; generation is not allowed.

Mid-run stops, validator-enforced at the stage:
- `{"kind":"brief_signoff","signed_by":"<Approver>","artifact":{...}}`
  before G3 and before any generation/candidate event.
- `{"kind":"moodboard","artifact":{...}}` before G4.
- `{"kind":"palette","artifact":{...}}` before G5.
- `{"kind":"construction_record","candidate":"A","artifact":{...}}`
  before G6, one per candidate.
Run `python3 tools/gate_validator.py --through Gx run-ledger.jsonl`
after every gate; exit 1 there means stop there, not continue and
disclose at delivery.

All-pairs contrast: checker event carries every pair tested:
`{"kind":"checker","name":"contrast","value":3.4,"pairs":[`
`{"fg":"ink","bg":"ground","value":4.5},`
`{"fg":"accent","bg":"ground","value":3.4}]}`
Declared value = worst pair. Untested pairs = no pass claim.
