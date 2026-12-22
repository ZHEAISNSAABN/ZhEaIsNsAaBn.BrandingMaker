# ZhEaIsNsAaBn.BrandingMaker

Private monorepo for the Branding Maker family: brand naming, logo/identity maker, and a possible future website maker. House mark + descriptor: `ZhEaIsNsAaBn` is the distinctive master brand; `BrandingMaker` is a descriptive family name, not a standalone trademark claim.

Packages (independently versioned, separate foundry chats):
- `shared/` — entity brief schema, evidence/status discipline, guard contracts, versioned handoff schema, glossary.
- `brand-naming/` — generate → eliminate → prove naming skill (spec accepted 2026-12-22).
- `logo-maker/` — logo/identity maker skill (spec accepted 2026-12-22).
- `website-maker/` — later, not started.

Data rule: hold the frame, search the world. Framework/border data lives in the skills as dated packs; per-case data is fetched live via SearchUnsearchable and never auto-promoted.

## Mandatory PR gates

Every pull request to `Dev` must pass both gates; no path filter may skip them:

- **SlopThreshold** (`zh check`, pinned `slopthreshold==2.6.0`, newest on PyPI at adoption 2026-12-22) — workflow `.github/workflows/slopthreshold.yml`.
- **SkillSpector** (pinned `skillspector==2.14.0`, `--fail-on-findings --fail-on-incomplete`) — workflow `.github/workflows/skillspector.yml`.

A red or skipped gate blocks merge. Repo owner: also mark both checks as required in branch protection for `Dev` (Settings → Branches) so GitHub enforces it server-side.
