# Dirty list artifact v0.1 (2026-12-22)
Versioned, dated, per-language cells. Source + licence + severity +
expiry/re-verify date per cell. Hit logged with list version. Severity
decides kill vs flag; bad-meaning homophone any language = kill.
Native-speaker finalist check decides; this list never clears.
Stale cell (past re-verify date) downgrades to unknown.

## Cells (seed pending audit)
- en profanity/slang: source pending audit (MIT datasets candidates:
  ProfanityBench, cuss), severity 1-5, re-verify 2027-06-22.
- ar-latn profanity/slang: source pending audit (cuss ar-latn),
  re-verify 2027-06-22. Egyptian dialect: no maintained lexicon
  verified 2026-12-22, status unknown, native check required.
- regulated, claim, sacred: authored seed v0.2 (2026-12-28) in
  knowledge/flag-terms.json, en + ar. Flag only, never a kill. Provisional authored seed, native-speaker review required before clearance claim. Not a legal
  list; provisional until a native speaker and local counsel review it.
- political per jurisdiction: empty. The checker reports it in empty_cells.
- Arabic script profanity: no list vendored. The checker returns "unknown"
  for Arabic-script names, never "no-hit".
- competitor roots: per-case cell, built in field audit.

## Seed audit 2026-12-22
- words/cuss MIT: en ~1,795 + ar-latn ~245 seeded to knowledge/dirty/
  (sureness 0-2 = certainty profane vs clean, NOT severity). Primary seed.
- LDNOOBW CC-BY-4.0 (Shutterstock): en+ar lists, attribution required;
  reference cell, not vendored v0.2.
- ProfanityBench MIT ~82k, severity 1-5 community/rule-assisted, HF
  gated agree-to-conditions; reference only, not vendored.
- Egyptian dialect: still no maintained lexicon verified; native check
  required. Checker: checkers/dirty.py boundary-aware, sureness-0 ignored.
