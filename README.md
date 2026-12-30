# ZhEaIsNsAaBn.BrandingMaker

Public monorepo for the Branding Maker family: brand naming, logo/identity maker, and a possible future website maker. House mark + descriptor: `ZhEaIsNsAaBn` is the distinctive master brand; `BrandingMaker` is a descriptive family name, not a standalone trademark claim.

Packages (each has its own version; no tagged releases yet):
- `shared/` — guard contracts, versioned handoff schema, glossary (entity brief schema and evidence/status discipline: planned for v1).
- `brand-naming/` — generate → eliminate → prove naming skill (spec accepted 2026-12-22).
- `logo-maker/` — logo/identity maker skill (spec accepted 2026-12-22).
- `logo-studio/` - a second, separate way to make a logo: ideas from words and four separate rooms, drawn with real curves, three finished logos shown in use. It replaces nothing yet; `logo-studio/COMPARE.md` says how to run both side by side.
- `website-maker/` — later, not started.

Data rule: hold the frame, search the world. Framework/border data lives in the skills as dated packs; per-case data is fetched live via SearchUnsearchable and never auto-promoted.

## What is enforced, and what is not

- Loading the skill arms a Claude Code hook. It denies pickers, delivery and logo drawing until `logo-maker/tools/run.py start`, denies drawing until the brief is signed, and denies pickers and delivery until the gate validator passes.
- `run.py start --mode sketch` is the short route: approved brief, three sketches, one labelled sheet, no gates and no kit.
- The hook never approves anything for you. Hosts without hooks have no enforcement.
- The naming validator is a command: `python3 brand-naming/checkers/run_validator.py <run.json>`. Pass `--naming` to `run.py start` to make it block the logo stages.
- The run ledger is written by the model. The validators check consistency and file hashes, not who wrote an entry.
- The kit tool writes the file list, tokens and guidelines. It does not draw or export artwork.
- Word lists: English and Latin-letter Arabic profanity, plus short flag-only lists for regulated, claim and sacred terms. No Arabic-script profanity list and no political terms; the checker reports both.

## Logo Studio (new path, side by side)

- Its own skill (`branding-maker:logo-studio`), run folder (`.logo-studio/`), hook, tests and version. The `branding-maker` skill, its gates and its files are unchanged.
- It needs Python 3.11+ and the libraries in `logo-studio/requirements.txt` (the old path needs none).
- **It does not run without SearchUnsearchable 2.5.4 or newer.** Research goes to depth 4. If the data is thin or the user refuses every logo, it goes 4 layers deeper, once, to depth 8. SearchUnsearchable checks its own log; no rule of it is copied here. The check proves the search ran, not that the log is about this brand.
- It holds the job to the brief: every script the brief names is drawn, and each logo answers each thing to avoid. Code checks that the answer is written; the user's eye checks that it is true. The same goes for notes: the link must be opened, but code does not read whether the page says it.
- Ideas start from words, not letters: 40 words, then four rooms with different starts that do not see each other. Each makes about 40 rough black drawings, a best six, and one logo in at least five really different shapes. The user sees two or three finished logos in a real place (shop, developer, channel or general), with one recommended.
- Code counts the words, drawings and versions and checks that the notes are filled in. It cannot tell whether an idea is good, whether a helper looked into another room, or whether the versions got better. `Lookalike` lines are written by the model and are not a trademark search.
- Rough ideas that are plain blobs, near-repeats or on the never-draw list are not counted. The list and the names are written by the model, so this stops carelessness, not cheating.
- It teaches and checks structure: type, layout and one base unit. A structure rule can be broken on purpose with a written reason. Its limits are starting values chosen here, not a standard.
- Code writes the record and measures the real SVG, PNG and PDF files. The model draws, looks at a rendered sheet, and fixes.
- Its hook witnesses the user's taps and protects the record. It reads the tool call, so a script that hides the folder name can get past it. Without a hook, answers are marked "reported by the assistant".
- It does not check trademarks, print colours or whether Arabic reads well to a native reader, and it says so.
- Use a separate chat for each path: loading `branding-maker` arms a hook that would block Logo Studio's questions and drawings.

## Mandatory PR gates

Every pull request to `Dev`, `UAT` or `Prod` must pass both gates; no path filter may skip them:

- **SlopThreshold** (`zh check`, pinned `slopthreshold==2.9.0`) — workflow `.github/workflows/slopthreshold.yml`.
- **SkillSpector** (pinned `skillspector==2.14.0`, `--fail-on-findings --fail-on-incomplete`; scans all three skills; the root skill and hook config are scanned with `--fail-on-findings` only) — workflow `.github/workflows/skillspector.yml`.

A red or skipped gate blocks merge. Repo owner: also mark both checks as required in branch protection for `Dev` (Settings → Branches) so GitHub enforces it server-side.
