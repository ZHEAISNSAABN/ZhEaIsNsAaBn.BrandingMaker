# Breaking changes

## 0.1.21 / brand-naming 0.1.13 (2026-12-30, Dev only, not promoted)

- Nothing breaks. The naming path now names the exact
  SearchUnsearchable install/update path per host in its
  missing-dependency stop, matching the root rule, and says plainly
  when the host cannot install it instead of dead-ending.

## 0.1.20 / logo-studio 0.6.0 (2026-12-30, Dev only, not promoted)

- `words.md` needs `Things A: ...`, `Things B: ...` and `Things C: ...`
  with six starred things each.
- `research.md` needs a `Never draw: ...` line, and three competitor
  logos seen as pictures or a `Pictures: ...` line under `## Limits`.
- The first four versions of a logo hold only `symbol`. A full `LOGO`
  that early is refused.
- Five really different shapes are needed. Moving, scaling or colouring
  no longer counts. Blobs, near-repeats and banned ideas do not count.
- The small version may not have more pieces than the large one.
- At most one logo that starts from letters may be shown.
- New drawing words: `beside` and `above`.
- Jobs in the middle: go `back words` or `back research` to add the new
  lines.

## 0.1.19 / logo-studio 0.5.2 (2026-12-30, Dev only, not promoted)

- Nothing breaks. When SearchUnsearchable is missing or too old, the
  stop message now names the exact install/update path per host
  (Claude Code marketplace, release zip or clone into a skills folder,
  `SEARCH_UNSEARCHABLE_SKILL` for an unusual place), and says plainly
  when the host cannot install it instead of dead-ending.

## 0.1.18 / logo-studio 0.5.1 (2026-12-30, Dev only, not promoted)

- Nothing breaks. New lessons: `two-in-one.md`, `colour.md`, `arabic.md`.
- `look` notes two touching colours that are equally dark.

## 0.1.17 / logo-studio 0.5.0 (2026-12-30, Dev only, not promoted)

- New steps: words, rooms, pick. They replace directions, ideas and
  draw. `logo/directions.*`, `logo/ideas.py` and `logo/marks/` are gone.
- A job started with 0.4 or older stops with a message. Start again in
  a new folder; `logo/brief.md` and `logo/research.md` can be copied.
- The brief needs `Scene: shop` (or developer, channel, general) under
  `## Where it appears`.
- `look directions` and `look ideas` are gone; use `look A ideas`,
  `look A six` and `look A`. `ask --keep` is gone.
- A logo needs six different versions, the first four in black.
- The user is asked three times: brief, pick, final.
- `LOGO` may hold `dark`, a version drawn for dark ground.
- Refusing all logos empties the rooms; the same starts and the same
  drawings are not accepted again.

## 0.1.16 / logo-studio 0.4.0 (2026-12-29, Dev only, not promoted)

- A brief needs `## Letters` (`Latin: ...`, `Arabic: ...`) and one
  `- ` line for each thing under `## Must avoid`.
- Two scripts in the brief: every sketch and every logo script must
  also draw `second`.
- Each direction needs an `Avoid N:` line for each thing to avoid.
- Competitor links must be the brand's own site or own social page,
  and each line ends with `[text]` or `[picture: ...]`. Facts under
  other headings need a link the search opened.
- Refusing all directions now searches 4 layers deeper, once, and
  the same directions are not accepted again.
- Jobs past the brief go on; the new `## Letters` rule starts for
  them after `back brief`.

## 0.1.15 / logo-studio 0.3.1 (2026-12-29, Dev only, not promoted)

- Carries logo-studio 0.3.0 below; 0.1.14 on Prod holds 0.2.0.
- Changing `directions.md` after `look directions` asks for a new look.
- A symbol may share a line with any line of words, edge to edge or
  middle to middle. A middle on an edge still does not count.
- Pull request text with an attribution footer fails CI.

## logo-studio 0.3.0 (2026-12-29, Dev only, not promoted)

- Every logo script must set `UNIT`. Jobs in the draw stage or
  later need that one line added.
- Each direction needs a `Type:` and a `Layout:` line with a reason.
- New faults: weight, no-shared-line, lines-apart, almost-line, gap.
  Fix them, or explain them in the script with `MEANT`.
- The directions stage needs `logo/directions.py` with a rough sketch
  of each direction, seen with `look directions`.

## logo-studio 0.2.0 (2026-12-29, Dev only, not promoted)

- SearchUnsearchable 2.5.4 or newer is required. Without it
  `start`, `look`, `ask`, `next` and `deeper` refuse to run.
- `no web access` in research.md is no longer accepted.
  Research needs a finished depth 4 round in `round-log.jsonl`,
  and competitor links must be pages that round opened.
- New `deeper --why`: 4 more layers, once, to depth 8. A user
  who refuses every idea triggers it.
- Jobs started on 0.1.0 and already past research must go
  `back research`.
- fonttools 4.69.1; numpy 2.6.0 (2.4.6 on Python 3.11).

## logo-maker 0.35.0 (2026-12-29, Dev only, not promoted)

- SearchUnsearchable 2.5.4 adoption (Prod bf106085):
  Search depth is a tree: category parents set the layer, open branches stay owed, and typed duplicates never count beside signed recorder queries.
- Expected version 2.5.4: 2.4.0 round logs read stale.
  Depth is recomputed from the category tree (parents set
  the layer, own search + opened page per category,
  saturation/out_of_scope close, covered_elsewhere owed,
  target depth on the mode event, depth_override above 4);
  flat number-claimed depth blocks. Typed queries beside
  signed recorder queries are excluded and block.
- Validator version is 0.34.0: receipts written by 0.33.0
  must be re-made with present.py.

## 0.1.14 / logo-studio 0.1.0 (2026-12-29, new)

- New separate skill `logo-studio`; nothing in `brand-naming` or
  `logo-maker` changed, so there is no break.
- The plugin now registers a second hook. It exits at once unless
  the folder, or a parent, holds `.logo-studio/record.json`.
- The upload zip from `scripts/package_skill.py` leaves
  `logo-studio/` out for now.

## logo-maker 0.34.0 (2026-12-28, Dev only, not promoted)

- Sketch `submit --approved` needs a plain yes or the tapped
  "Approve brief"; with hooks on it must be witnessed after the
  last save of brief.md.
- Brief sign-off refuses while out/ holds images made since start.
- Sub-agents are denied other rooms' and judges' files.
- `start` moves the finished run's state to
  .branding-run/history/<run_id>/.
- Validator version stays 0.33.0: receipts remain valid.

## logo-maker 0.33.0 (2026-12-28, Dev only, not promoted)

- record picker needs --title, and provisional-acceptance,
  brief-signoff and beyond-depth-8 pickers need one option
  marked approve (`label|tradeoff|recommended,approve`).
- A tap counts only on the recorded question; taps witnessed by
  0.32.0 carry no question identity and must be repeated.
- A typed approval must be a plain yes in full and the first
  reply after the picker.
- Validator version is 0.33.0: receipts written by 0.32.0 must
  be re-made with present.py.

## 0.1.13 / logo-maker 0.32.0 (2026-12-28, Dev only, not promoted)

- Approval must bind an approve option (clear-yes label) or a
  clear-yes prompt; a tapped rejection or "no" no longer
  records as acceptance. Picker taps are witnessed by the
  PostToolUse hook; one witness hash+ts is consumed once.
- Validator version is 0.32.0: receipts written by 0.30.0
  must be re-made with present.py; prompt approvals without
  the code-derived clear_yes binding block.
- record selection/generation-depth/depth-disclosure/
  depth-permission added; export --judge added (read-only,
  NOT DELIVERY).

## logo-maker 0.31.0 (2026-12-28)

- run.py export added; hand-assembled delivery bundles are
  no longer the route. Validator version stays 0.30.0.

## logo-maker 0.30.0 (2026-12-28)

- Contrast/CVD floor applies to touching, meaning, and
  undeclared pairs; decorative pairs need a reason and an
  identical role map in both checker events.
- --evidence-hash validates first and refuses an invalid
  ledger; no binding is printed for blocked evidence.
- Typed approval with enforcement hooks claimed blocks:
  acceptance must match a UserPromptSubmit prompt witness
  (run.py record --approval-text). Without hooks, typed
  approval is provisional and kit packaging blocked.
- Kit files only in out/kit at full deliver; write/shell
  kit paths elsewhere are denied by the hook.
- Validator version is 0.30.0: receipts written by 0.28.0
  must be re-made with present.py.

## logo-maker 0.29.0 (2026-12-28)

- run.py start with an explicit --ledger that does not exist
  (or is not writable) now refuses at start instead of
  creating a run whose submit dead-ends with no ledger.
  Omit --ledger and start creates run.jsonl itself.
- An existing non-empty run.jsonl refuses start untouched;
  it is never truncated or silently adopted.
- Validator version stays 0.28.0: existing receipts remain
  valid.

## logo-maker 0.28.0 (2026-12-28)

- Gate and validator_run passes must bind validator_version
  plus evidence_sha256 over the exact ledger prefix;
  hand-written or stale passes no longer count.
- Sketch-tier/path/hash artefacts block as candidates,
  verdict targets, sheet entries, and receipt candidates.
- Contrast/CVD checker events must use bundled checkers.py
  and name every finalist in candidates; own-script runs
  and checker skips no longer satisfy a finalist picker.
- Validator version is 0.28.0: receipts written by 0.27.0
  must be re-made with present.py.

## logo-maker 0.27.0 (2026-12-28)

- SearchUnsearchable 2.3.9 round logs are stale; expected 2.4.0.
- A logo round log must declare mode full before the first
  query; undeclared/skip/light or lowered-without-reason blocks.
- Validator version is 0.27.0: receipts written by 0.25.0 must
  be re-made with present.py.

## 0.1.12 / logo-maker 0.26.0 (2026-12-28)

- Loading the skill arms the hook: pickers, delivery and logo drawing
  are denied until `run.py start`.
- `run.py start` refuses while a run is active; use `run.py stop`.
- Logo files cannot be drawn before the brief sign-off is recorded.
- Validator version stays 0.25.0: existing receipts remain valid.

## logo-maker 0.25.0 (2026-12-28)

- SearchUnsearchable 2.3.6 round logs are stale; expected 2.3.9.
- Unsigned hook-mode query/opened host-page events block; blocked
  pages need no signature. Signature presence only is checked here;
  HMAC verification is SearchUnsearchable round_log.py check.
- Computed depth counts distinct categories, page URLs, and
  relations; repeated evidence no longer inflates depth.
- Validator version is 0.25.0: receipts written by 0.24.0 must be
  re-made with present.py.

## 0.1.11 / logo-maker 0.24.0 (2026-12-28)

- Validator version is 0.24.0: receipts written by 0.22.0 must be re-made with present.py.
- CVD screening uses corrected matrices: some palettes that passed now fail.
- run_validator.py blocks a run without a winner, or without round-log.jsonl when search is claimed.
- kit.py colour tokens are DTCG objects, not hex strings; type roles hold separate family and weight tokens.
- dirty.py can return "unknown"; clocks.paris_priority status text changed.
