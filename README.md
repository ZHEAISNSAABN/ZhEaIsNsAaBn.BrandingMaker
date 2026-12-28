# ZhEaIsNsAaBn.BrandingMaker

Public monorepo for the Branding Maker family: brand naming, logo/identity maker, and a possible future website maker. House mark + descriptor: `ZhEaIsNsAaBn` is the distinctive master brand; `BrandingMaker` is a descriptive family name, not a standalone trademark claim.

Packages (each has its own version; no tagged releases yet):
- `shared/` — guard contracts, versioned handoff schema, glossary (entity brief schema and evidence/status discipline: planned for v1).
- `brand-naming/` — generate → eliminate → prove naming skill (spec accepted 2026-12-22).
- `logo-maker/` — logo/identity maker skill (spec accepted 2026-12-22).
- `website-maker/` — later, not started.

Data rule: hold the frame, search the world. Framework/border data lives in the skills as dated packs; per-case data is fetched live via SearchUnsearchable and never auto-promoted.

## What is enforced, and what is not

- A Claude Code hook denies pickers and delivery during a logo run started with `logo-maker/tools/run.py` until the gate validator passes. It never approves anything for you. Hosts without hooks have no enforcement.
- The naming validator is a command: `python3 brand-naming/checkers/run_validator.py <run.json>`. Pass `--naming` to `run.py start` to make it block the logo stages.
- The run ledger is written by the model. The validators check consistency and file hashes, not who wrote an entry.
- The kit tool writes the file list, tokens and guidelines. It does not draw or export artwork.
- Word lists: English and Latin-letter Arabic profanity, plus short flag-only lists for regulated, claim and sacred terms. No Arabic-script profanity list and no political terms; the checker reports both.

## Mandatory PR gates

Every pull request to `Dev`, `UAT` or `Prod` must pass both gates; no path filter may skip them:

- **SlopThreshold** (`zh check`, pinned `slopthreshold==2.9.0`) — workflow `.github/workflows/slopthreshold.yml`.
- **SkillSpector** (pinned `skillspector==2.14.0`, `--fail-on-findings --fail-on-incomplete`; scans both skills; the root skill and hook config are scanned with `--fail-on-findings` only) — workflow `.github/workflows/skillspector.yml`.

A red or skipped gate blocks merge. Repo owner: also mark both checks as required in branch protection for `Dev` (Settings → Branches) so GitHub enforces it server-side.
