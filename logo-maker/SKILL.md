---
name: logo-maker
description: Logo and identity maker. Use for creating, refreshing, auditing, or comparing logos and identity systems. Requires capability preflight and gate validation before packaging.
version: 0.35.0
permissions: [network, file_read, file_write]
---

## Consumer entrypoint (read first, v0.34)

1. Start the run with code, not memory: `tools/run.py start`
   (capability flags; omit --ledger and start creates
   run.jsonl, or pass --ledger <existing writable file>)
   creates .branding-run/state.json, records the ledger in
   state and marker, and picks concept/full mode; `run.py card` prints only the
   current stage card (cards/<stage>.md), `run.py submit`
   computes stage evidence and advances, `run.py report`
   writes disclosure. Quick first ideas use `start --mode
   sketch`: approved short brief, three sketches, one labelled
   sheet, never a candidate, never a kit. Read this file, the current card, and
   modules/09; SPEC.md is the reference the cards point into.
   The run is owned by code: run.py creates the state, hooks read the stage from the state file, and concept mode never packages a kit.
2. Run capability preflight (module 09) and record it in the run ledger
   before any generation. Missing capability = degraded mode, never silent
   solo-fill.
3. Logo work requires the inbound handoff (approved name, meaning
   hierarchy, knockout status, forbidden meanings). Provisional is a state, not permission: provisional/degraded work requires explicit Approver acceptance recorded in the ledger before proceeding; silence is not acceptance. Provisional handoff: concept exploration allowed, kit packaging blocked.
   No acceptance recorded = stop and ask; do not generate.
4. Stop points are mid-run, not delivery: brief sign-off by the
   Approver before G3/generation, moodboard artifact before G4,
   palette artifact before G5, construction record per candidate
   before G6. Run `tools/gate_validator.py --through Gx` after every
   gate, record the validator_run pass, and stop where it blocks.
   Gates are sequential, never batched in one invocation. Packaging
   is blocked until the full validator passes: it opens the palette
   and SVG artifacts, recomputes every contrast/CVD pair itself
   (omitted/separate pair lists block; touching, meaning, and
   undeclared pairs below 3.0 block; a decorative pair declared
   with a reason in both checker events is disclosed, not floored), and checks the
   SearchUnsearchable diagnostic artifact, equal-fidelity
   comparison, exact approval scope_tokens, rich decision picker,
   and Approver selection. Accepting the brief accepts only the
   brief. Downloaded/part-read SearchUnsearchable is not loaded;
   web search is not a substitute; no diagnostic = provisional.
5. Depth rule: generation starts at depth 4; weak ideas escalate
   to depth 8; no good ideas after depth 8 means plain disclosure
   and ask the consumer/Approver for permission before going
   beyond depth 8. Record generation_depth events (depth +
   idea_quality good/weak/none_good) in the ledger; the validator
   blocks off-ladder depths, weak-at-4 without escalation to 8,
   and any depth beyond 8 without a recorded depth_disclosure
   plus depth_permission from the named consumer/Approver.
6. Clean-room evidence: search counts are computed from the round_log artifact, judges verdict only from blind packets, and cross-type finalists are allowed at equal fidelity, each declaring a design type from the room homework.
   search_diagnostic carries a round_log artifact (SearchUnsearchable
   JSONL); the validator recomputes searches/pages_opened/
   stuffed_queries_rejected/provisional_claims from it and blocks
   hand-filled counts. Judging uses a blind judge_packet artifact
   (stripped fields absent) with judge_verdict bound to its sha256.
   design_type_room (>=3 types or Approver constraint, chosen type,
   homework artifact) precedes G4; candidates declare design_type
   from the types considered (cross-type finalists allowed at
   equal fidelity); type_fit_cold_read passes before selection.
7. Evidence gate (v0.15): AI-generated lettering/wordmark/Arabic is
   exploration only - a candidate carrying it enters comparison or
   selection only with a deterministic rebuild artifact (typeset
   licensed font or vector redraw, path+sha256) recorded first.
   Contrast/CVD/construction checker runs are recorded artifacts
   (tool + path+sha256 + result) before selection, or an explicit
   provisional checker_skip naming tool, reason, and Approver
   acceptance; hand-computed values alone block, and a skipped
   checker blocks kit packaging. The ledger is append-only:
   corrections supersede by seq with a reason, failed events are
   retained, delete/rewrite is forbidden, timestamps come from
   execution, and gates batched in one invocation block. Sealing level
   is recorded per room/judge (fresh_context / inherited_context /
   same_context); blind only if fresh_context plus a blind packet,
   inherited context discloses not blind. Every comparison
   candidate carries micro (16px) and one-colour proof artifacts
   before judge verdict and selection. Direction, brief, provisional,
   gate, and finalist decisions use the host native rich picker
   when supported (title, status line, exactly one recommended,
   trade-off subtitle, tap reply, one decision per card), recorded
   as a decision_picker presentation event; plain text only as a
   named fallback with the reason recorded.
8. SearchUnsearchable 2.5.4 (Prod bf106085): Search depth is a tree: category parents set the layer, open branches stay owed, and typed duplicates never count beside signed recorder queries. Declare the category tree before searching it (event category "<name>", below layer 1 event category "<sub>" --parent "<name>"); parents set the layer, never a typed depth number. Every category in a layer needs its own executed search and its own opened page; every category above the target layer is split, saturated, or out_of_scope, and covered_elsewhere stays owed in depth_open_branches. Target depth rides the mode event (event mode full --target-depth N); lowering it needs a reason, above 4 needs a recorded depth_override. A typed query beside signed recorder queries is excluded and blocks (no_typed_duplicate_queries). Prior 2.4.0 floors still apply: Search mode arms the round: mode full is declared before searching, a lowered mode needs a reason, and enforcement hook is declared only after a signed event is seen. Declare it first with round_log.py event mode full, which arms the search hooks (WebSearch denied until declared, stuffed queries denied in every mode); category/layer is declared before searching that layer so the recorder stamps it. Prior 2.3.9 floors still apply: Search evidence is signed in hook mode: unsigned hook logs are provisional, browser_load caps at supported, and a missing provisional ledger fails unless declared. This validator checks signature presence only (source hook_recorder plus a non-empty sig); cryptographic HMAC verification is SearchUnsearchable round_log.py check on the recorder machine. Hook mode requires recorder-signed query and host-page events (source hook_recorder plus sig); typed duplicates and pre-2.3.9 unsigned hook rounds are provisional, never back-signed, and a signature is tamper-evident, not proof of execution. Prior 2.3.6 floors still apply: Search invocation is generated: one invocation_id on every round-log event, host_fetch pages cap conclusions at supported, and enforcement none stays provisional.
   Prior 2.3.5 floors still apply: Search audience is declared: ai_consumer rounds return structured fields with no picker, human rounds end with a Phase 5 human conclusion, or the run is provisional.
   Logo runs inject audience ai_consumer into SearchUnsearchable: structured fields back, no picker or presentation event in the round log, no human_summary; this skill owns presentation to the Approver (rich picker, visual sheet first). Human-audience rounds end with a Phase 5 human_summary (weakest conclusions_status, provisional first line, next step and owner). Undeclared audience, a picker in an ai_consumer round, or a human round without its summary blocks as provisional. Core sections include phase_5; expected version 2.5.4.
   Prior 2.3.4 floors still apply: Search evidence is attested: loaded SearchUnsearchable version versus expected, intake gate passed per query, and core sections read, or the run is provisional.
   Attestation, intake, and sections floors are recomputed from the round_log; stale/missing attestation, a query without intake_gate passed, or unread core sections block as provisional. Prior 2.3.3 floors still apply: SearchUnsearchable 2.3.3 evidence: a logged query is intention until results and executed_at prove execution; asserted search depth must be supported by computed category/page/relation depth; batch-written round logs block; required scripts are evidenced or named missing; decisions use the native picker or a named plain fallback.
   The search_diagnostic round_log is recomputed against the 2.5.4
   floors (its round-log-schema, diagnostic, and depth
   references): seq/at/depth integrity, execution_evidence,
   computed depth, one generated invocation_id on every event
   (missing or mixed blocks; many queries sharing the round id
   is honest, not a batch), timestamp batch detection (more
   than 5 queries in one second, page events within 0.2s,
   uniform-spacing sleep-paced gaps), page method labelled
   extract_page, host_fetch, or browser_load (host pages need
   no extract_page script and cap conclusions at supported;
   verified over host-only pages blocks), attestation
   enforcement declared none or hook (undeclared blocks; none
   keeps diagnostic_status provisional and kit blocked),
   required-scripts evidence with missing_scripts named, and
   the presentation contract. Claimed summary fields
   disagreeing with recomputation block. Fetch that Prod,
   never a stale copy; downloaded/part-read is not loaded.
9. Visual picks, attestation, computed counts (v0.17): Visual picks show the marks first: sheet/images before the picker, options reference the seen A/B/C marks, and a text wizard alone never decides a visual choice.
   Before any direction/finalist/selection decision_picker, record
   a visual_pick_sheet for the same decision (artifact path+sha256,
   candidate labels exactly matching the picker option references,
   each mark declared at sizes including 16px and 32px plus
   one-colour) presented strictly before the picker; option labels
   reference the seen marks (for example "A - ribbon").
   image_options=true when the host supports image options, else a
   named image_fallback_reason with the sheet delivered first; a
   text-only picker for a visual choice blocks. spec_attestation
   before G0 lists modules, knowledge_packs, and checkers_tools
   read (each name+sha256, or explicit none-with-reason per
   category); a missing category blocks. Reported counts are
   computed only: reported_counts and count claims must equal the
   validator-computed values from the artifacts (round_log
   searches/pages, candidate counts, gate counts); reports cite
   computed counts only, hand-typed counts block.
10. File-bound verdicts, byte-bound attestation, invocation
    batching, computed flags (v0.18): judge_verdict and
    type_fit_cold_read reference a verdict artifact file
    (path+sha256) the validator opens and hash-verifies; the
    verdict/ranking/reader outcome must exist inside that file,
    never only inline in the ledger, and the cold-read file
    shows reader identity, reader context, and an unprimed
    declaration - a pass the reader never gave blocks.
    spec_attestation records bytes_read, total_bytes, and
    sections covered for the SPEC and every module/pack/checker
    entry; referenced paths are opened and hash/size-verified,
    missing/empty sections block, and bytes_read below
    total_bytes blocks unless an explicit partial-read
    provisional names the unread sections (part-read never
    attests as full read and blocks kit packaging). Batching is
    judged by invocation, not time, in the logo ledger:
    gate/query ledger events carry invocation_id (the single
    script-run step that produced the event); more than one
    gate transition or more than five ledger queries sharing
    one invocation_id blocks however long the command slept
    between writes, and a missing invocation_id blocks.
    (Round-log invocation_id is different: one generated id
    for the whole search round, see item 8.) Flags are computed,
    never hand-typed: blind, provisional_visible,
    picker_used/native_picker, diagnostic_status, and
    batch_written are recomputed from artifacts/events, and a
    claimed flag disagreeing with the computed value blocks.
11. Enforcement is code (v0.21): Enforcement is code, not prose: picker and delivery are blocked until the validator passes, presentation carries a receipt, and a host without hooks is enforcement none and provisional.
   During an active run (.logo-run/active.json marker with the
   ledger path) the PreToolUse hook (hooks/hooks.json ->
   logo-maker/hooks/enforcement_hook.py) denies untagged
   picker/delivery calls, runs the validator itself through G4
   for stage logo-direction and through G6 plus a valid
   present.py receipt for stage logo-finalist, and denies on
   failure. Present finalists only via tools/present.py: it
   validates through G6, refuses on failure, renders the sheet
   from candidate files with open defect flags printed, and
   writes a receipt hashing sheet, candidates, evidence log,
   open flags, and validator version; record present_receipt
   before the finalist picker. Judge verdicts bind candidate
   file sha256 (candidate_sha256 in the verdict file): a redraw
   cancels the verdict until re-judged. Every open flag,
   including traced-suspect, is disclosed on sheet/receipt and
   in disclosure/printed accepted ideas. No image tool means
   named concept-only mode: concept tier, status line names it,
   never hero, kit blocked. Invocation evidence accepts
   invocation_id plus recorded tool-call id aliases. Outlined
   lettering segments classify apart from traced paths.
   Host without hooks: preflight enforcement_hooks=false,
   enforcement none, provisional, kit blocked - never claim
   enforcement that did not run.
12. Validator boundaries (v0.28): Validator boundaries hold: only a validator-bound pass counts, sketches never become candidates, and every finalist is contrast- and CVD-checked.
    Before recording a gate pass, run `tools/gate_validator.py
    --evidence-hash ledger.jsonl` and record its
    validator_version + evidence_sha256 on the gate event;
    after `--through Gx` passes, record validator_run with
    `--evidence-hash --through Gx`. Hand-written/stale passes
    do not count. Sketch tier/path/sha artefacts block as
    comparison candidates, verdict targets, sheet entries,
    and receipt candidates. Contrast/CVD events use bundled
    checkers.py, name every finalist in candidates, and are
    recomputed over palette plus candidate SVG colours; an
    own-script run or checker_skip never satisfies a finalist
    picker. Part-read SPEC attestation stays provisional.
13. Start ledger (v0.29): Start creates the ledger: run.py start records a ledger it created or verified, and a run without a ledger never reaches submit.
    An explicit --ledger that is missing or unwritable
    refuses at start with the instruction; an existing
    non-empty run.jsonl is an earlier run's evidence and is
    never truncated or silently adopted. A pre-v0.29 state
    with no ledger recorded recovers at submit: run.py
    creates and records run.jsonl, then the validator blocks
    on the missing evidence itself, not on a dead end.
14. Witnessed approval (v0.33): Approvals are witnessed, not typed: a tap counts only on the recorded question's approve option, a typed reply only when all of it is a plain yes, and export --judge writes one read-only file that can be sent at any stage, never a delivery.
    Record with `tools/run.py record picker|brief-signoff|
    provisional-acceptance|selection|generation-depth|
    depth-disclosure|depth-permission` (code derives
    seq/ts/hash/scope/artifact hash). For a yes/no decision mark
    one option approve: --option "Approve brief|draw next|
    recommended,approve". Then ask exactly the --title question
    with exactly the recorded labels; a tap on any other question
    does not count. --approval-text is the tapped label, or the
    user's whole reply when it is a plain yes. "ok but ..." is
    not a yes: settle it, record the picker again, ask again.
    With hooks claimed, an answer the hook did not see is not
    recorded; a host without hooks stays provisional, kit
    blocked.
    --evidence-hash validates before printing a binding.
15. Export (v0.31): Export is code-owned: run.py export copies artefacts from disk with a hash manifest, never overwrites an earlier export, and refuses blocked, sketch, changed, or missing evidence.
    `tools/run.py export [--out DIR]` writes
    export/<run>-<timestamp>/ with neutral names, ledger,
    receipt, redacted state, and export-manifest.json hashes.
    Concept exports the labelled report bundle, never a kit;
    sketch never exports for delivery. `export --judge` is the
    read-only evidence bundle at any stage/mode: copies what
    exists, lists missing/changed artefacts in the manifest,
    NOT DELIVERY. It prints the judge-export.md
    path: send that file unchanged when the user asks for an
    export, at any stage, also when a run is stuck.
16. Run record (v0.34): Every run keeps its own record: a sketch brief needs the user's own yes, a restart names the run it follows, rooms and judges run by sub-agents are sealed from each other, nothing is drawn before the brief, and a stopped run's files are sent only when the user agrees.
    Run each room and judge as its own sub-agent; each writes and
    reads only its own file under out/rooms or out/judges, and the
    main conversation collects them. Never ask a sub-agent to read
    another room's or judge's file.
17. Final report must include the skipped-gates disclosure (module 09).
   No disclosure = run not done.

# Logo / Identity Maker - train stops

One consumer package in the Branding Maker family. Spec: `SPEC.md` (accepted 2026-12-22).
Hero-first (v0.5 AI-hero): AI generates hero form from full signed brief,
deterministic tools derive micro/one-colour and check, wordmark/Arabic
typeset with licensed font never AI-drawn, judge-only guards judge. Concept gates = mechanism/distinctiveness/
beauty only; production gates after selection; micro/one-colour are derived variants,
never concept filters. Never final AI lettering/Arabic/raster.

## Modes
Create identity / Logo only / Refresh existing / Audit existing / Compare finalists /
Palette-or-type only.

## Stage order — train stops G0-G8 (orchestrator owns state/budget/privacy; never approves own output)
G0 Router -> evidence block -> G1 -> Strategy -> G2 -> signed brief/criteria -> G3
-> sealed divergence -> field release -> rooms+whole-logo generators -> G4
-> convergence -> portfolio 2-3 -> G5 -> construction/mini-system -> G6 proof
-> human selection -> G7 freeze/clearance -> kit -> G8 rollout -> 30/90 review.
Modules: `00-router-brief.md` (G0-G3), `01-intake-meaning.md`, `02-field-audit.md`,
`07-rooms-convergence.md` (divergence/rooms/G4/G5),
`08-design-type-room.md` (design-type rooms G3-G4, hybrid equal-fidelity sheets), `03-territories.md`,
`04-construction.md`, `05-proof-testing.md`, `06-kit-governance.md` (G7/G8).
Three lines: rooms generate never verdict; guards/critics sealed flag/kill;
panel auditor never overturns. Single human Approver selects. Solo default,
escalate by risk; simple briefs skip rooms.

## Handoffs
Inbound (naming): approved name, meaning hierarchy, descriptor architecture (incl.
per-platform listing names), positioning, markets/languages, knockout status,
forbidden meanings.
Outbound: identity kit, design tokens, guidelines, asset inventory, provenance ledger.

## Data rule — hold the frame, search the world
Framework data baked in; border/common data in dated packs with re-verify triggers;
per-case data live via SearchUnsearchable in production, budget caps + counted
diagnostic. Privacy: searching an unreleased name/mark leaks it — confidential mode
searches less and reports `unknown` honestly. Searched data never auto-promotes.

## Evidence discipline
Every claim status-labelled: verified/supported/provisional/disputed/rejected/
authored/house rule/unknown. Provisional never enters gates. Report only collision
found / none in searched sources / unknown — never original/unique/clear.
Detector scores banned as gate and as report evidence.

v0.4: Critique/Gap critic seat 19, style lock, domain proximity tests, palette artifact gate, specimen moodboard gate.

v0.5: typed intake validator + sterilized per-seat packets (canary, exposure
log, backbone artifacts only); diversity experiment (obvious-family ban,
descriptor-grid finalists, attractor ledger); homework split directions
before boards; construction record per candidate, method quotas per run;
orbit search + dirty-forms tiers; testing tiers T0-T3 labelled, golden
calibration incl. VistaPrint defects. See SPEC.md v0.5 amendment.

v0.7: Design-Type Room - classify letterform/wordmark-led/abstract/
pictorial/emblem/negative-space/combination before generating; >=3 types
or recorded constraint; AI hero + deterministic derivation per type;
equal-fidelity hybrid sheets only; type-fit cold-read gate. See SPEC v0.7.

v0.8: Async backbone - immediate gate/family/verdict/gap/blocked events,
append-only JSONL run log, counts from log, honest push limit, no silent
mode unless consumer chooses; printed accepted ideas in chat text every
run (name/type/mechanism/colours/refusals/defects/verdict) plus rejected
families one line each with kill reason. See SPEC v0.8.

v0.9: Consumer layer - frontmatter entrypoint, capability preflight,
degraded modes, run-ledger gate validator blocking packaging, skipped-gates
disclosure. See SPEC v0.9 and modules/09-consumer-layer.md.

v0.10: Validator semantics - artifact+timestamp gate checks, SPEC
attestation before G0, hash-chained ledger, named font licence,
16px+32px size proofs. See SPEC v0.10.

v0.12: Content-validating validator - recomputed all-pairs
contrast/CVD from opened palette/SVG artifacts, sequential gates
with recorded per-gate validator runs, equal-fidelity comparison
gate, exact approval scope_tokens, SearchUnsearchable diagnostic
artifact or provisional, rich-picker presentation contract. See
SPEC v0.12 and modules/09-consumer-layer.md.

v0.13: Depth rule (Hassan adopted) - logo generation starts at
depth 4, weak ideas escalate to depth 8, no good ideas after
depth 8 means plain disclosure and ask the consumer/Approver for
permission before going beyond depth 8. Validator-enforced via
generation_depth / depth_disclosure / depth_permission ledger
events. See SPEC v0.13.

v0.14: Clean-room evidence - search counts computed by the validator
from the opened round_log artifact (hand-filled diagnostic counts
block), blind judge packet enforcement (packet opened, stripped
fields block, verdict bound to packet sha256), design-type fidelity
gate (room before G4, cross-type finalists at equal fidelity,
type-fit cold-read pass). See SPEC v0.14.

v0.15: Evidence gate - AI lettering deterministic rebuild before
comparison, checker-run artifacts or named provisional skips,
append-only ledger corrections with batched-gate detection,
sealing level per room/judge (inherited context is not blind),
micro/one-colour proofs per candidate before preference, native
rich picker mandatory when supported. See SPEC v0.15.

v0.16: SearchUnsearchable 2.3.3 adoption - execution evidence floor
(results + executed_at per query, logged versus executed), computed
search depth from category/page/relation evidence (asserted above
computed blocks), batch timestamp detection, required-scripts
evidence, round_log presentation contract, claimed-summary
recomputation. References updated to 2.3.3 Prod 69aa4008. See
SPEC v0.16.

v0.17: Visual-pick contract (visual_pick_sheet before any
direction/finalist/selection picker, labels matching the seen
A/B/C marks at 16px/32px plus one-colour, image_options or named
image fallback, text-only visual picker blocks), extended
spec_attestation (modules, knowledge_packs, checkers_tools read
as name+sha256 or none-with-reason, before G0), and computed-only
reported counts (hand-typed count claims block). See SPEC v0.17.

v0.18: 0.1.5 fault fixes - file-bound judge/cold-read verdicts
(outcome inside a hash-verified verdict file, cold-read reader
identity/context/unprimed declaration), byte/section-bound
spec_attestation (bytes_read/total_bytes/sections per file,
part-read provisional naming unread sections, kit blocked),
invocation-bound batching (invocation_id per gate/query step,
sleeps do not unbatch, pure time-gap detection removed), and
computed-only flags (blind, provisional_visible,
picker_used/native_picker, diagnostic_status, batch_written).
See SPEC v0.18.
v0.19: SearchUnsearchable 2.3.4 adoption - attestation, intake gate per query, core sections read floors recomputed from round_log. See SPEC v0.19.
v0.20: SearchUnsearchable 2.3.5 adoption - audience ai_consumer structured no picker, human Phase 5 conclusion, phase_5 core section. See SPEC v0.20.
v0.21: Enforcement slice - PreToolUse hook stages
logo-direction/logo-finalist denying untagged or failing
picker/delivery during an active run, present.py gated sheet +
receipt, stale-verdict candidate binding, open-flag disclosure,
concept-only path, invocation tool-call aliases, SVG
outlined-lettering classification. Host without hooks is
enforcement none and provisional. See SPEC v0.21.
v0.22: SearchUnsearchable 2.3.6 adoption - one generated
round invocation_id on every event (missing/mixed blocks,
sharing is honest), timestamp/uniform-spacing batch detection,
host_fetch page method at supported ceiling, enforcement
declared none/hook with none provisional and kit blocked.
See SPEC v0.22.
v0.23: diagnosis fix - run.py state machine (start/card/
submit/report, concept/full modes), hook stage from state
file (brief picker through G2, no tool tag needed), parent-
folder marker search, SendUserFile side door closed, direct
state writes denied, stage cards replace whole-SPEC reading,
hook-fire test (run.py start --test-hook). See SPEC v0.23.
v0.24: truth fix - the hook only denies, so the host's permission
prompts stay; it covers shell and MCP tools, direction and acceptance pickers no
longer deadlock, pick sheet renders real sizes and one-colour,
correct Machado CVD matrices, naming validator wired through
run.py --naming. See SPEC v0.24.
v0.25: SearchUnsearchable 2.3.9 adoption - signed hook
evidence (unsigned/typed hook events block, never back-sign),
browser_load supported ceiling, scaled computed depth with
depth_override above 4, vocabulary_orbit without phonetic
script, parent_log branch inheritance, robots fail-closed
named gaps, missing provisional ledger fails unless
--allow-missing declares none. Expected version 2.3.9.
See SPEC v0.25.
v0.26: no silent skip - loading the skill arms the hook, drawing
waits for the signed brief, a new start cannot replace an active
run, `run.py stop` asks the user, and sketch mode is the short
labelled route. See SPEC v0.26.

v0.27: SearchUnsearchable 2.4.0 adoption - Search mode arms the round: mode full is declared before searching, a lowered mode needs a reason, and enforcement hook is declared only after a signed event is seen.
Mode full before the first query or provisional; claimed
mode/mode_history/mode_problems recomputed. Expected version
2.4.0. See SPEC v0.27.

v0.28: validator boundaries - Validator boundaries hold: only a validator-bound pass counts, sketches never become candidates, and every finalist is contrast- and CVD-checked.
Gate/validator_run evidence binding, sketch candidate creep
closed, per-finalist bundled contrast/CVD coverage. See
SPEC v0.28.

v0.29: concept-start ledger - Start creates the ledger: run.py start records a ledger it created or verified, and a run without a ledger never reaches submit.
Omit --ledger and start creates run.jsonl; explicit missing
ledger refuses at start; legacy no-ledger state recovers at
submit. Validator version stays 0.28.0, receipts remain
valid. See SPEC v0.29.

v0.30: Dev review bugs 1-6 - Approvals are witnessed, not typed: record writes picker and acceptance events, a typed approval matches a hook-witnessed user prompt or the run stays provisional, and kit files live only in out/kit at full deliver.
Pair roles (touching/meaning/decorative+reason, identical in
contrast+CVD, every colour floored somewhere), evidence-hash
validates first, run.py record, prompt witness, kit folder
reserved to out/kit at full deliver, stop variable forms ask.
Validator version is 0.30.0: receipts written by 0.28.0 must be
re-made with present.py. See SPEC v0.30.

v0.31: export - Export is code-owned: run.py export copies artefacts from disk with a hash manifest, never overwrites an earlier export, and refuses blocked, sketch, changed, or missing evidence.
Validator version stays 0.30.0, receipts remain valid.
See SPEC v0.31.

v0.32: Dev blockers - Approvals are witnessed, not typed: a picker tap or a clear-yes prompt witnesses approval once, a rejection never counts, and export --judge is read-only evidence, never delivery.
PostToolUse AskUserQuestion tap witness (hash only), record
selection/generation-depth/depth-disclosure/depth-permission,
approve-option/clear-yes binding, one witness hash+ts consumed
once, export --judge any stage/mode read-only NOT DELIVERY.
Validator version is 0.32.0: receipts written by 0.30.0 must
be re-made with present.py. Package version 0.1.13 on Dev;
not promoted. See SPEC v0.32.

v0.33: judge file and exact approval - Approvals are witnessed, not typed: a tap counts only on the recorded question's approve option, a typed reply only when all of it is a plain yes, and export --judge writes one read-only file that can be sent at any stage, never a delivery.
Shared rules live in tools/approval.py. Validator version is
0.33.0: receipts written by 0.32.0 must be re-made with
present.py. See SPEC v0.33.

v0.34: remaining gaps - Every run keeps its own record: a sketch brief needs the user's own yes, a restart names the run it follows, rooms and judges run by sub-agents are sealed from each other, nothing is drawn before the brief, and a stopped run's files are sent only when the user agrees.
Validator rules are unchanged: 0.33.0 receipts stay valid.
See SPEC v0.34.

v0.35: SearchUnsearchable 2.5.4 adoption - Search depth is a tree: category parents set the layer, open branches stay owed, and typed duplicates never count beside signed recorder queries.
Category-tree depth recomputed (parents set layer, own search
+ opened page per category, saturation/out_of_scope close,
covered_elsewhere owed, depth_open_branches named, target
depth on the mode event, depth_override above 4); typed
duplicates beside signed queries excluded and block.
Expected version 2.5.4 (Prod bf106085); 2.4.0 logs stale.
Validator version is 0.34.0: receipts written by 0.33.0 must
be re-made with present.py. See SPEC v0.35.
