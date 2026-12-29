# Module 09 - Consumer layer (v0.20)

For any host running this skill outside the foundry environment.

## Preflight (before generation, recorded in ledger)

Record true/false for each: `subagents`, `search`, `ai_hero`,
`network`, `tools`, `human_approver`, `native_picker`,
`image_options`. Unknown counts as false.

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

## v0.12 content-validating validator

The validator opens artifacts and recomputes; hand-filled listings
no longer pass. Ledger additions:

- Palette artifact is a real file the validator opens and
  hash-verifies: JSON `{"colours":[{"name":"ink","hex":"#111111"}]}`.
  Every hex in referenced SVG artifacts joins the palette set.
- One `checker` contrast event and one `checker` cvd event, each
  listing EVERY unordered palette pair
  `{"fg":"ink","bg":"ground","value":18.88}` with values the
  validator recomputes from the artifacts. Omitted pairs, split
  checker events, pair lists parked on other events
  (light_shadow_pairs and the like), hand-filled values, and any
  recomputed pair below 3.0 block packaging. A dark separating
  line does not exempt a pair.
- Gates are sequential: G0..G6 in order, strictly increasing
  timestamps, never batched in one invocation_id (v0.18). After each gate run
  `python3 tools/gate_validator.py --through Gx run-ledger.jsonl`
  and record `{"kind":"validator_run","through":"Gx","result":"pass"}`
  before the next gate.
- Provisional acceptance is exact-scope:
  `{"kind":"provisional_acceptance","accepted_by":"<Approver>",`
  `"scope_tokens":["provisional_handoff","degraded:search"]}` -
  one token per missing capability plus provisional_handoff when
  the handoff is unapproved. Free-text scope alone blocks;
  accepting the brief accepts only the brief.
- Search evidence: `{"kind":"search_diagnostic","artifact":{...}}`
  before G4, artifact JSON counts `searches`, `pages_opened`,
  `stuffed_queries_rejected`, `provisional_claims` (searches and
  pages_opened at least 1). Downloaded/part-read is not loaded;
  web search is not a substitute; no diagnostic = provisional.
- Equal-fidelity comparison before selection:
  `{"kind":"comparison","candidates":[{"candidate":"A",`
  `"treatment":{"redraw":true,"wordmark":true,"tier":"hero"},`
  `"artifact":{...}}, ...]}` with identical treatment per
  candidate, or the comparison is invalid and blocked.
- Rich decision picker, then Approver selection:
  `{"kind":"decision_picker","presentation":"host_picker",`
  `"decision":"select-finalist","provisional_visible":true,`
  `"options":[{"candidate":"A","label":"A - ribbon",`
  `"tradeoff":"distinct, harder at 16px","recommended":true}, ...]}`
  One decision per picker; label + trade-off + exactly one
  recommendation; host picker when available, else
  `"presentation":"numbered_list"` with the same fields;
  provisional state visible on the picker itself.
  `{"kind":"selection","candidate":"A","selected_by":"<Approver>",`
  `"decision":"select-finalist"}` - the orchestrator never judges
  its own shortlist.

## v0.13 depth rule

Depth rule: generation starts at depth 4; weak ideas escalate to depth 8; no good ideas after depth 8 means plain disclosure and ask the consumer/Approver for permission before going beyond depth 8.

Ledger events:
- `{"kind":"generation_depth","depth":4,"idea_quality":"good"}`
  first generation event, always depth 4. idea_quality is
  good / weak / none_good, judged by guards/critics, never the
  generator itself.
- Weak or none_good at depth 4: escalate, record
  `{"kind":"generation_depth","depth":8,"idea_quality":"..."}`
  before G4/convergence. Weak depth-4 ideas presented without
  the depth-8 escalation block.
- Weak or none_good at depth 8 (no good ideas after depth 8):
  plain disclosure first -
  `{"kind":"depth_disclosure","depth":8,"idea_quality":"none_good",`
  `"disclosed_to":"<consumer/Approver>"}` - then ask permission.
  Only with permission recorded before generating deeper:
  `{"kind":"depth_permission","granted_by":"<consumer/Approver>",`
  `"scope_tokens":["beyond_depth_8"]}`, then
  `{"kind":"generation_depth","depth":12,...}` (any depth > 8).
  Silence is not permission; self-granted permission blocks.
- Off-ladder depths (below 4, 5-7) block. The validator checks
  this mid-run (--through G4) and at packaging.

## v0.14 clean-room evidence

Clean-room evidence: search counts are computed from the round_log artifact, judges verdict only from blind packets, and cross-type finalists are allowed at equal fidelity, each declaring a design type from the room homework.

- `{"kind":"search_diagnostic","artifact":{...},`
  `"round_log":{"path":"round-log.jsonl","sha256":"..."}}` -
  validator computes counts from round_log JSONL entries
  (search/page_opened/stuffed_query_rejected/provisional_claim);
  diagnostic counts must equal computed counts.
- `{"kind":"judge_packet","judge":"<seat>","blind":true,`
  `"artifact":{...}}` packet JSON: criteria + candidates only,
  no rationale/preference/prior scores/incumbent/verdict.
  `{"kind":"judge_verdict","judge":"<seat>",`
  `"packet_sha256":"<packet artifact sha256>","ranking":[...]}`
  before selection.
- `{"kind":"design_type_room","types_considered":`
  `["letterform","abstract","emblem"],"chosen_type":"letterform",`
  `"artifact":{...}}` before G4; comparison candidates carry
  `"design_type":"letterform"` from the types considered
  (cross-type finalists allowed at equal fidelity);
  `{"kind":"type_fit_cold_read","reader":"<seat>","result":"pass"}`
  before selection.

## v0.15 evidence gate

Ledger shapes (validator-enforced; every event keeps seq/ts/hash):

- Candidate lettering: comparison candidates declare
  `"lettering_source":"none|typeset|vector_redraw|ai_generated"`.
  AI lettering (`ai_generated`, or `ai_lettering`/`ai_wordmark`/
  `ai_arabic` true) requires, before the comparison, either on the
  candidate `"deterministic_rebuild":{"path":"...","sha256":"..."}`
  with `"rebuild_method":"typeset_licensed_font|vector_redraw"`,
  or a prior event `{"kind":"deterministic_rebuild",`
  `"candidate":"A","method":"typeset_licensed_font",`
  `"artifact":{...}}`. The rebuild artifact is opened and
  hash-verified and is never the AI hero artifact itself. AI
  lettering without a rebuild is exploration only and blocks
  comparison/selection.
- Checker runs: `{"kind":"checker","name":"contrast|cvd|`
  `construction","tool":"<tool that ran>","artifact":{...},`
  `"result":"pass", ...}` recorded before selection; construction
  also carries `"candidates":["A","B"]` covering every comparison
  candidate. Or per skipped tool:
  `{"kind":"checker_skip","tool":"cvd","reason":"...",`
  `"provisional":true,"accepted_by":"<Approver>"}` - concept work
  may proceed, kit packaging blocks. A checker event with
  hand-computed values but no tool/artifact/result blocks.
- Append-only ledger: seq contiguous from 1 (a gap = a deleted
  event = blocked), ts strictly increasing from execution, gate
  passes never batched in one invocation_id (v0.18; sleeps do
  not unbatch). Correction:
  `{"kind":"correction","supersedes_seq":12,"reason":"..."}` -
  the superseded event stays in the ledger; failed events are
  retained, delete/rewrite is forbidden.
- Sealing: `design_type_room`, room events, `judge_packet`, and
  `type_fit_cold_read` carry
  `"sealing_level":"fresh_context|inherited_context|same_context"`.
  `"blind":true` only with fresh_context plus a blind packet.
  Inherited/same context carries `"not_blind_disclosed":true` and
  never claims blind - subagents inheriting parent context are
  not blind.
- Micro/one-colour before preference: each comparison candidate
  carries `"micro_artifact":{"path":"...","sha256":"...","px":16}`
  and `"one_colour_artifact":{...}` (or prior `micro_proof` /
  `one_colour_proof` events naming the candidate), before judge
  verdict and selection. Every candidate, not only the winner.
- Rich picker presentation events: direction (before G4), brief
  sign-off, provisional acceptance, beyond-depth-8 permission,
  and finalist selection each need a preceding
  `{"kind":"decision_picker","presentation":"host_picker",`
  `"decision":"direction|brief-signoff|provisional-acceptance|`
  `beyond-depth-8|select-finalist","title":"...",`
  `"status_line":"...","provisional_visible":true,`
  `"tap_reply":true,"options":[{"label":"...",`
  `"tradeoff":"...","recommended":true}, ...]}` with exactly one
  recommended option and one decision per card. When preflight
  `native_picker` is true, `numbered_list`/`plain_text` blocks;
  otherwise a fallback presentation requires `fallback_reason`
  recorded in the ledger.

## v0.16 SearchUnsearchable 2.3.3 adoption

SearchUnsearchable 2.3.3 evidence: a logged query is intention until results and executed_at prove execution; asserted search depth must be supported by computed category/page/relation depth; batch-written round logs block; required scripts are evidenced or named missing; decisions use the native picker or a named plain fallback.

Round-log shapes the validator recomputes (SearchUnsearchable
2.3.3 Prod 69aa4008, its round-log-schema reference):

- Every event: `{"seq":1,"type":"query|page|event","at":"<ISO8601>",`
  `"depth":1,...}` - seq strictly increasing, at non-decreasing.
- Query: `{"type":"query","query":"logo types chart","kind":"chart",`
  `"words":3,"category":"letterform","results":9,`
  `"executed_at":"<ISO8601>"}` - results + executed_at are the
  execution evidence; missing either blocks (logged versus
  executed).
- Page: `{"type":"page","url":"...","status":"opened|blocked|snippet"}`.
  Invocation batching blocks (v0.18): more than 5 queries
  sharing one invocation_id, or a query without invocation_id,
  whatever the timestamp spacing.
- Computed depth from category/page/relation evidence (depth 2:
  2 categories + 2 opened pages; depth 3: 3 + 3 + 1 relation;
  depth 4: 4 + 4 + 2 relations). Asserted depth above computed
  blocks as provisional. Search depth is not generation depth
  (v0.13 ladder still governs generation).
- Script evidence: `{"type":"event","kind":"script",`
  `"script":"query_intake","message":"query_intake ran"}` per
  required script (query_intake, round_log, extract_page,
  phonetic_orbit, axis_pack_check, provisional_ledger as the round
  triggers them); missing scripts are named and block.
- Presentation: `{"type":"event","kind":"decision","message":"..."}`
  needs `{"type":"event","kind":"presentation",`
  `"presentation_mode":"native_picker"}` or plain_fallback with
  `"fallback_reason":"host lacks native picker"`.
- Diagnostic artifact may claim logged_queries, executed_queries,
  asserted_depth, computed_depth, batch_written, missing_scripts,
  diagnostic_status; the validator recomputes each claimed field.

## v0.17 visual picks, attestation, computed counts

Visual picks show the marks first: sheet/images before the picker, options reference the seen A/B/C marks, and a text wizard alone never decides a visual choice.

Ledger shapes (validator-enforced; every event keeps seq/ts/hash):

- Visual pick sheet, before any direction/finalist/selection
  picker, same decision value:
  `{"kind":"visual_pick_sheet","decision":"direction|select-finalist",`
  `"artifact":{"path":"sheet.png","sha256":"..."},`
  `"candidates":[{"label":"A","sizes_px":[64,32,16],`
  `"one_colour":true}, {"label":"B","sizes_px":[64,32,16],`
  `"one_colour":true}]}` - artifact opened and hash-verified,
  candidate labels exactly matching the picker option references,
  each mark declared at sizes including 16px and 32px plus
  one-colour (or a one_colour_artifact path+sha256 per
  candidate), seq and timestamp strictly before the picker.
- Visual picker options reference the seen marks:
  `{"kind":"decision_picker","decision":"select-finalist",`
  `"image_options":true,"options":[{"candidate":"A",`
  `"label":"A - ribbon","tradeoff":"...","recommended":true},`
  `...]}`. image_options=true when preflight image_options is
  true; when the host has no image options, record
  `"image_options":false` plus a named
  `"image_fallback_reason":"..."` and deliver the sheet first.
  A text-only picker for a visual choice blocks.
- Extended attestation before G0 (spec_version/spec_sha256 shape
  unchanged, categories additive):
  `{"kind":"spec_attestation","spec_version":"0.17",`
  `"spec_sha256":"...","modules":[{"name":"09-consumer-layer.md",`
  `"sha256":"..."}],"knowledge_packs":[{"name":"...","sha256":"..."}],`
  `"checkers_tools":[{"name":"gate_validator.py","sha256":"..."}]}`.
  Each category is a list of name+sha256 entries, or an explicit
  none-with-reason: `"knowledge_packs":{"none":true,"reason":"..."}`
  (or {"none_reason":"..."}). A missing category, an empty
  category without a reason, or an entry without name+sha256
  blocks.
- Computed-only counts: `{"kind":"disclosure",... ,`
  `"reported_counts":{"searches":12,"pages_opened":9,`
  `"candidates":2,"gates_passed":7}}` - every reported_counts
  value, and any count claim field on a ledger event, must equal
  the validator-computed value from the artifacts (round_log
  searches/pages_opened/stuffed_queries_rejected/
  provisional_claims/logged_queries/executed_queries, comparison
  candidates/candidate_count, gates_passed/gate_count). Unknown
  count names and hand-typed mismatches block. Reports cite
  computed counts only.

## v0.18 file-bound verdicts, byte attestation, invocation, flags

Ledger shapes (validator-enforced; every event keeps seq/ts/hash):

- Verdict file (judge): `{"kind":"judge_verdict","judge":"...",
  "packet_sha256":"...","verdict_artifact":{"path":"verdict.json",
  "sha256":"..."},"ranking":["A","B"]}` - the verdict file
  itself carries the outcome, for example
  `{"judge":"...","verdict":"A","ranking":["A","B"]}` (JSON, or
  text lines `verdict: A` / `ranking: A, B`). Inline-only
  verdicts, hash mismatches, outcomes absent from the file, and
  inline claims disagreeing with the file block.
- Cold-read file: `{"kind":"type_fit_cold_read","reader":"...",
  "sealing_level":"fresh_context","result":"pass",
  "verdict_artifact":{"path":"cold-read.json","sha256":"..."}}`
  with the file carrying `{"reader":"...","context":
  "fresh_context","unprimed":true,"result":"pass"}`. Reader
  identity, reader context, and the unprimed declaration live
  in the file; a primed reader or a pass the reader never gave
  blocks.
- Byte-bound attestation before G0:
  `{"kind":"spec_attestation","spec_version":"0.18",
  "spec_sha256":"...","spec_bytes_read":57800,
  "spec_total_bytes":57800,"spec_sections":["..."],
  "modules":[{"name":"09-consumer-layer.md","sha256":"...",
  "bytes_read":12000,"total_bytes":12000,"sections":["..."]}],
  "knowledge_packs":[...],"checkers_tools":[...]}`. Add
  `spec_path` / entry `path` where the file is on disk: the
  validator opens it and verifies sha256 and total_bytes
  against the real size. Part-read is honest or blocked:
  `"spec_bytes_read":9000,"spec_total_bytes":57800,
  "spec_partial_read_provisional":true,
  "spec_unread_sections":["v0.15","v0.16"]` (entry form:
  `partial_read_provisional` + `unread_sections`). Partial
  attestation makes the run provisional and blocks kit
  packaging. Sections missing/empty block.
- Invocation batching: every gate/query ledger event and every
  round-log query carries `"invocation_id":"<script-run step
  id>"` - one id per execution step that produced the event.
  More than one gate pass, or more than five queries, sharing
  one invocation_id blocks as batched however long the command
  slept between writes; missing invocation_id blocks. Fast
  work with distinct invocations is fine; timestamps only
  prove order.
- Computed flags: never hand-type `blind`,
  `provisional_visible`, `picker_used`, `native_picker`,
  `diagnostic_status`, `batch_written`, or `provisional` - the
  validator recomputes each from the packet/verdict files,
  picker events, provisional state, and round_log, and a
  claimed flag disagreeing with the computed value blocks.
  Record the evidence; let the validator compute the flag.

## v0.19 SearchUnsearchable 2.3.4 adoption

Search evidence is attested: loaded SearchUnsearchable version versus expected, intake gate passed per query, and core sections read, or the run is provisional.

round_log shapes: {"type":"event","kind":"attestation",
"skill_version":"2.3.4","expected_version":"2.3.4"},
queries carry "intake_gate":"passed", and
{"type":"event","kind":"sections_read","sections":[...core...]}.
Validator recomputes all three floors and claimed summary fields;
stale/missing attestation, missing intake, or unread core
sections block as provisional. Fetch Prod 23b3c5fe.

## v0.20 SearchUnsearchable 2.3.5 adoption

Search audience is declared: ai_consumer rounds return structured fields with no picker, human rounds end with a Phase 5 human conclusion, or the run is provisional.

round_log shapes: attestation carries
"audience":"ai_consumer" for logo runs (structured fields, no
picker/presentation event, no human_summary), or "human" plus
{"type":"event","kind":"human_summary",
"conclusions_status":"verified|supported|provisional",
"next_step":"<step and owner>"}. sections_read includes
phase_5. Validator recomputes the human_conclusion and
presentation_contract floors and claimed summary fields
audience, human_summary_present, conclusions_status,
audience_problems; undeclared audience, an ai_consumer picker,
or a human round without its summary blocks as provisional.
Fetch Prod d1231012.

## v0.21 enforcement shapes

Enforcement is code, not prose: picker and delivery are blocked until the validator passes, presentation carries a receipt, and a host without hooks is enforcement none and provisional.

- Active-run marker `.logo-run/active.json`:
  `{"ledger": "run.jsonl"}` in the working directory . Hook test mode:
  `{"ledger": "run.jsonl", "test_mode": "always_deny"}`.
- Picker/delivery stage tag: tool_input stage
  `logo-direction` (validator through G4) or `logo-finalist`
  (through G6 + valid receipt). Untagged during a run denies.
- Present: `python3 logo-maker/tools/present.py --ledger
  run.jsonl --sheet-out sheet.md --receipt-out receipt.json`,
  then record `{"kind":"visual_pick_sheet",...}` with the
  sheet artifact and `{"kind":"present_receipt",
  "decision":"select-finalist","artifact":{"path":
  "receipt.json","sha256":"..."}}` before the finalist picker.
- Verdict binding: verdict file carries
  `"candidate_sha256": {"A": "...", "B": "..."}` matching the
  comparison candidate files; redraw means re-judge.
- Open flags: `open_flags`/`defect_flags` on events, candidate
  `origin: "traced-suspect"`, and checker skips are disclosed
  via `disclosed_flags` on disclosure/printed accepted ideas
  and printed on sheet/receipt; undisclosed blocks.
- Concept-only: preflight `"mode": "concept_only"` (or a
  concept_only event), treatment tier `concept`, picker
  status_line names concept-only, no kit.
- Enforcement none: preflight capabilities
  `enforcement_hooks: false` when the host has no hooks; the
  run is provisional and kit packaging blocks.
- Invocation aliases: `invocation_id`, `tool_call_id`,
  `toolCallId`, `call_id`, `invocationId` are one evidence.

## v0.22 SearchUnsearchable 2.3.6 shapes

Search invocation is generated: one invocation_id on every round-log event, host_fetch pages cap conclusions at supported, and enforcement none stays provisional.

- Every round-log event carries the same generated
  `"invocation_id"` (one per log file, never typed); missing
  or mixed ids block. Sharing it across queries is honest.
- Batch-written: >5 queries in 1s, page events within 0.2s,
  or uniform-spacing sleep-paced query gaps block.
- Page: `"method": "extract_page"|"host_fetch"`. host_fetch
  needs no extract_page script; all-host_fetch opened pages
  cap conclusions at supported, never verified.
- Attestation: `"enforcement": "none"|"hook"` beside
  skill_version/expected_version/audience. Undeclared
  blocks; none = diagnostic provisional, kit blocked.
- Human opt-out: `{"type":"event","kind":
  "human_summary_opt_out"}` passes without human_summary.
Fetch Prod 2.4.0 (0445519a) or newer (2.3.9 was the v0.25 pin).

## v0.23 run.py state machine

The run is owned by code: run.py creates the state, hooks read the stage from the state file, and concept mode never packages a kit. Start every run with
`tools/run.py start`; follow `run.py card`; advance only via
`run.py submit`; disclose via `run.py report`. Hook-fire test
(--test-hook) before claiming enforcement on a new host.

## v0.24 hook and run limits

- The hook prints a decision only when it denies. Silence means the
  host's own permission prompts apply.
- Shell commands naming `.branding-run`/`.logo-run` are denied. The
  check reads the command text, so it is a guard rail, not a sandbox.
- `run.py start --naming run.json` makes the naming validator pass a
  condition for leaving `judges`; without it the report says so.
- The ledger is written by the model. Hashes show that a bound file
  changed; they do not prove who wrote an entry.

## v0.25 SearchUnsearchable 2.3.9 shapes

Search evidence is signed in hook mode: unsigned hook logs are provisional, browser_load caps at supported, and a missing provisional ledger fails unless declared. This validator checks signature presence only (source hook_recorder plus a non-empty sig); cryptographic HMAC verification is SearchUnsearchable round_log.py check on the recorder machine. Fetch Prod 2.3.9 (b31b0bf6). In hook mode do
not type query/page evidence: the recorder signs it
(source hook_recorder, sig); declare enforcement hook only
after seeing a signed event. Page method extract_page,
host_fetch, or browser_load; host pages cap at supported.
Depth N needs N distinct categories (executed queries), N
distinct opened page URLs, N-2 distinct relations, an
executed query per layer, depth_override above 4. Repeated
URLs, relations, or categories never inflate depth. Branch
logs inherit parent executed layers when parent_log
inheritance is present, or stay provisional. Robots failures are blocked
gaps. Ledger check without a ledger needs --allow-missing.

## v0.26 start, sketch, stop

Run `run.py start` first; the hook is armed as soon as the skill is
loaded. `--mode sketch` for quick first ideas. In sketch mode submit the
brief with `--approved "<the user's own words>"`. One run at a time:
`run.py stop` ends it and asks the user. No logo drawing before the
brief is signed.

## v0.27 SearchUnsearchable 2.4.0 shapes

Search mode arms the round: mode full is declared before searching, a lowered mode needs a reason, and enforcement hook is declared only after a signed event is seen. Fetch Prod 2.4.0 (0445519a). Declare mode full first
(`round_log.py event mode full`); it arms the hooks. Declare
category/layer before searching it. Undeclared/skip/light,
lowered without reason, or query-before-mode blocks.
Claimed mode/mode_history/mode_problems recomputed.

## v0.28 validator boundary shapes

Validator boundaries hold: only a validator-bound pass counts, sketches never become candidates, and every finalist is contrast- and CVD-checked.

- Gate: `{"kind":"gate","gate":"G0","status":"pass",
  "artifact":{"path":"...","sha256":"..."},
  "validator_version":"0.30.0","evidence_sha256":"..."}`
  where evidence_sha256 is printed by
  `gate_validator.py --evidence-hash ledger.jsonl` before
  appending the gate (exact prefix before the gate).
- Validator run: same binding fields, printed by
  `--evidence-hash --through G0` after the gate event
  (exact prefix through the gate), recorded only after
  `--through G0` actually passes.
- Sketch: label sketch artefacts `source_tier:"sketch"`
  (or keep them under out/sketches/); that tier/path/hash
  must never appear as a comparison candidate, verdict
  binding, sheet entry, or receipt candidate.
- Checker: `{"kind":"checker","name":"contrast"|"cvd",
  "tool":"checkers.py","artifact":{...},"result":"pass",
  "candidates":["A","B"],"pairs":[...]}` covering every
  finalist; artifact JSON records `"tool":"checkers.py"`.
  Own-script tools and checker_skip do not satisfy finalists.

## v0.29 start-ledger shapes

Start creates the ledger: run.py start records a ledger it created or verified, and a run without a ledger never reaches submit.

- Start: `run.py start` (omit --ledger) creates `run.jsonl`
  in the run folder and records `"ledger":"run.jsonl"` in
  `.branding-run/state.json` and `.logo-run/active.json`;
  the stage card prints `Ledger: run.jsonl`.
- Explicit: `--ledger <file>` only when the file already
  exists and is writable; missing/unwritable refuses at
  start, no state created. Existing non-empty `run.jsonl`
  refuses untouched (earlier run's evidence).
- Legacy: state with `"ledger":""` recovers at submit by
  creating/recording `run.jsonl`; a non-empty unrecorded
  `run.jsonl` blocks with the stop/restart recovery instead
  of silent adoption. Sketch mode creates no ledger.

## v0.30 witnessed-approval shapes

Approvals are witnessed, not typed: record writes picker and acceptance events, a typed approval matches a hook-witnessed user prompt or the run stays provisional, and kit files live only in out/kit at full deliver.

- Picker: `run.py record picker --decision
  provisional-acceptance|brief-signoff|direction|
  select-finalist --title ... --status-line ...
  --option 'label|tradeoff|recommended' --option ...`
  before presenting it; visual decisions need the sheet first.
- Acceptance: `run.py record brief-signoff|provisional-
  acceptance --by <Approver> --approval-text "<user's exact
  words>"` after the user answers in a real prompt. Code
  derives scope_tokens and the brief sha256; approval binds
  the witness prompt_sha256 + prompt_ts.
- Checker pair: `{"fg":"yellow","bg":"bone","value":1.47,
  "role":"decorative","reason":"never adjacent in A or B"}`
  identical in contrast and cvd; undeclared pairs are floored.
- Kit: write kit files only under out/kit, full deliver only.

## v0.31 export shapes

Export is code-owned: run.py export copies artefacts from disk with a hash manifest, never overwrites an earlier export, and refuses blocked, sketch, changed, or missing evidence.

- Command: `run.py export [--dir .] [--out DIR]`; success
  prints the manifest path and its sha256.
- Bundle: neutral artefact names plus ledger.jsonl,
  receipt.json, redacted state.json, export-manifest.json.

## v0.32 tap-witness / record / judge shapes

Approvals are witnessed, not typed: a picker tap or a clear-yes prompt witnesses approval once, a rejection never counts, and export --judge is read-only evidence, never delivery.

- Tap: presenting the host picker is witnessed by the
  PostToolUse hook; record acceptance/selection with
  --approval-text "<exact tapped option label>".
- Selection: `run.py record selection --by <Approver>
  --candidate A --approval-text "A - ribbon"`.
- Depth: `run.py record generation-depth --depth 4
  --idea-quality weak`, then depth 8, `depth-disclosure
  --by <Approver>`, picker beyond-depth-8,
  `depth-permission --by <Approver> --approval-text
  "<clear yes or tapped approve label>"`.
- Judge: `run.py export --judge` any stage/mode, read-only,
  NOT DELIVERY, problems listed in the manifest.

## v0.33 approval and judge file shapes

Approvals are witnessed, not typed: a tap counts only on the recorded question's approve option, a typed reply only when all of it is a plain yes, and export --judge writes one read-only file that can be sent at any stage, never a delivery.

- Picker: `run.py record picker --decision brief-signoff
  --title "Is this brief right?" --status-line "..."
  --option "Approve brief|draw next|recommended,approve"
  --option "Change it|revise|"`, then ask exactly that title
  with exactly those labels.
- Selection pickers have no approve option: the tapped
  candidate is the answer.
- Judge file: `run.py export --judge` prints
  `Send this file to the user: .../judge-export.md`.

## v0.34 run record

Every run keeps its own record: a sketch brief needs the user's own yes, a restart names the run it follows, rooms and judges run by sub-agents are sealed from each other, nothing is drawn before the brief, and a stopped run's files are sent only when the user agrees.

- Sketch: ask exactly "Approve this brief?" with "Approve brief"
  and "Change it", then `run.py submit --approved "Approve brief"`.
- Rooms/judges: one sub-agent per file; the file name is claimed by
  whoever writes it first.

## v0.35 SearchUnsearchable 2.5.4 shapes

Search depth is a tree: category parents set the layer, open branches stay owed, and typed duplicates never count beside signed recorder queries.

- Fetch Prod 2.5.4 (bf106085). Declare mode full with target
  depth first: `round_log.py event mode full --target-depth N`
  (above 4: warning, explicit go-ahead, `--override`, and a
  recorded depth_override event; lowering target depth needs
  `--reason`).
- Declare the tree before searching: `event category "<name>"`
  at layer 1, `event category "<sub>" --parent "<name>"` below
  it, then declare the category again before its search so the
  recorder stamps it. Each category needs its own search and
  its own opened page.
- Close a branch only by splitting it, `event saturation
  "..." --category X`, or `event out_of_scope "<reason>"
  --category X`. `event covered_elsewhere "<where>" --category
  X` stays owed in depth_open_branches.
- In hook mode never type a query the recorder already wrote:
  typed duplicates are excluded from counts and block as
  no_typed_duplicate_queries.
