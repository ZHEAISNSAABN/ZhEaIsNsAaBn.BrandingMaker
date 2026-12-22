# Handoff Schema (shared, v0.1)

Versioned contract between packages. Changes bump schema version; consumers state supported versions.

## brand-naming -> logo-maker (schema 0.1)
Required: approved_name (string), meaning_hierarchy {primary, secondary, supporting[], forbidden[]}, descriptor_architecture {listing_names{platform:name}, subtitle, keywords[], localized{}}, positioning (string), markets_languages [{market, languages[], scripts[]}], knockout_status {verdict: advance|flag|eliminate, surfaces_searched[], unsearched[], evidence_ledger_ref}, forbidden_meanings[] (mirror of meaning_hierarchy.forbidden, explicit for consumers).
Optional: pronunciation {ipa, respelling, per_market_notes}, architecture_position, growth_stage_variant, residual_risks[], attorney_handoff {needed: bool, reason}.

## Rules
- Every field carries status label where it asserts a fact.
- Unsearched is named unsearched; unknown never renders as clear/free.
- Private brief data stays in consumer scope; handoff carries only what the next package needs.
