# Module 09 - Consumer layer (v0.9)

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
