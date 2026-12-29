# ZhEaIsNsAaBn.BrandingMaker — Style Guide

This project adopts the Generalized Style Guide v2.3.3. Project rules below
add to it. Overrides and bypasses of generalized rules are listed under
"Generalized guide overrides" and nowhere else.

## Project facts

- **Packages:** none on a registry - a Claude plugin with the skills `brand-naming`, `logo-maker` and `logo-studio`
- **Python:** 3.10+ (checked by `logo-maker/hooks/run_hook.sh`); CI runs 3.13
- **Layout:** flat scripts; entry points `logo-studio/studio.py`, `logo-maker/tools/run.py`, `logo-maker/tools/gate_validator.py`, `brand-naming/checkers/run_validator.py`
- **Feed:** none; `Dev` -> `UAT` -> `Prod` branches, zip built by `scripts/package_skill.py`

## Project rules

Python rules are ST-PY-01..12 in guide section 34; cite the ID in
findings and name it in any OVERRIDE/BYPASS tag below.

- **Public API:** SemVer per skill; the command-line entry points and the
  ledger/run-record fields are the public surface, removals are breaking.
- **Dependencies:** none at runtime; standard library only. Exception: `logo-studio` uses the pinned libraries in its `requirements.txt` for curves, Arabic letters and pictures; its hook stays standard library only.
- **Typing:** annotations on public functions; external dicts/JSON are
  parsed into typed objects at the boundary, never passed raw.
- **Errors:** validators return a list of problems; the command line prints
  one `BLOCKED: ` line each and exits 1. Exceptions are for programmer errors.
- **Tests:** unittest style, `assertEqual(actual, expected)`; a bug fix
  ships with a regression test that fails before the fix.
- **Docs:** README and the logo-maker SPEC amendment ship with every release.

## Generalized guide overrides

<!-- OVERRIDE ST-GIT-10 reason="owner decision 2026-12-29: no AI attribution in commits, pull requests or files" -->
