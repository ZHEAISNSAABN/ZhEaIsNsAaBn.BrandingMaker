# Branding Maker — Brand Naming Skill Spec

Status: accepted restructure, spec v0.2 (2026-12-22, accepted by Hassan; alignment fixes applied). Research basis: 6-track taxonomy-first remake, 150 searches, 55 pages opened, professional guidance separated from empirical evidence. Provisional values in gates/defaults/tests: 0.

## 1. What it is

One consumer skill package inside the Branding Maker family (brand naming, logo/identity maker, future website maker). Not movie-production scale: naming is one decision chain in one engagement. This chat is the foundry; consumers install released versions and report defects back; released versions are immutable.

Shared family core: entity brief/intake, evidence/status discipline, guard contracts, handoff formats.
- Inbound: entity brief (what it is/does, audience, markets/languages, where shown, ambition horizon, constraints, user's own candidate names).
- Outbound handoff (to logo/identity maker): approved name, meaning hierarchy, descriptor architecture (incl. per-platform listing names), positioning, markets/languages, knockout status, forbidden meanings.
- Outbound to consumer: name decision record, evidence ledger, claim/reserve checklist, watch plan.

Modes: Generate names / Evaluate my name / Knockout clearance / Compare finalists / Rename audit / Watch a chosen name.

## 2. Data rule — hold the frame, search the world

1. Framework data (baked in, stable): pipeline, gates, guard criteria, taxonomies, scoring drivers, evidence format, status enum.
2. Border/common data (versioned packs, dated, re-verify triggers): platform field rules (Apple/Google/GitHub/YouTube), trademark register map per jurisdiction, domain-extension guidance, Arabic transliteration rules, baggage taxonomy, similarity-signal methods.
3. Per-case data (live via SearchUnsearchable in production): this field's competitors and crowded roots, this candidate's collisions and baggage, this market's slang, this keyword's demand/winnability, any unverified jurisdiction/platform rule.
   - Production budget caps per stage/candidate + counted diagnostic in every report.
   - Privacy: searching an unreleased candidate leaks it to search engines. Warn before searching; confidential mode searches less and reports weaker verdicts honestly.
   - Searched data never auto-promotes into packs. Promotion happens in the foundry, after verification, in a new version.
   - User briefs and candidate lists are private scope; nothing a user names becomes shared knowledge.

## 3. Architecture

- Orchestrator: modes, state/artifacts, stage order, budget, privacy mode, handoffs. Never approves its own output.
- 5 stage modules, loaded per stage:
  1. Brief + criteria
  2. Territories + generation
  3. Elimination (guards + checkers)
  4. Testing + comparison
  5. Decision + secure + watch
- 7 judge-only guards (fresh context, blind evidence packet, never generate or fix):
  Brief, Availability, Rights/Legal, Language & Backlash, Discoverability, Evidence, Decision.
- Deterministic checkers (code, not opinion): RDAP domains, GitHub user/org/repo, package registries (npm/PyPI/NuGet/crates), handle probes, similarity signals (edit distance, n-gram, phonetic codes, embedding recall).
- Knowledge packs (tier 2) + golden eval set in foundry.
- Split triggers only: standalone availability checker (MCP/tool), standalone trademark knockout, linguistic-screening growth.
- Repository shape (Hassan, 2026-12-22): one Branding Maker monorepo, independently versioned packages — `shared/` (family core: entity brief, evidence/status discipline, guard contracts, glossary, versioned handoff schema), `brand-naming/`, `logo-maker/`, later `website-maker/`. Foundry chats stay separate per skill. No repo creation authorized yet.

## 4. Pipeline

### 4.1 Brief + criteria
What is being named (company/product/feature/line), what it does/about, user's candidate names, audience, where shown (GitHub/domain/YouTube/app store/viral app), markets/languages/scripts, ambition horizon (local forever / local now, expand later / global day one), brand architecture position (parent-visibility spectrum), competitors, hard constraints vs soft preferences, decision owner, risk tolerance, budget/privacy mode.
Criteria and hard gates agreed in writing before candidates exist.
Meaning hierarchy deliverable (built here, consumed by logo maker): primary meaning the name must carry, secondary meaning, supporting associations, forbidden meanings — derived from entity brief + positioning + territory choice, recorded before generation and re-checked against the winning candidate at decision. Format defined in shared handoff schema. Code name for the project so attachment does not form to an unclearable favorite.
Name can carry ~2–3 ideas; descriptor/tagline/copy carry the rest.

### 4.2 Territories + generation
Field audit first (SearchUnsearchable): competitor naming taxonomy, crowded roots/patterns, white space, refusal list.
Territories: semantic directions × meaning spectrum target × construction families × tonality/phonetic recipe. Candidate tagged on independent axes, never one "type" field:
- Meaning/distinctiveness: generic → descriptive → experiential → suggestive/evocative → arbitrary → fanciful.
- Construction: real word, foreign root, compound, blend, affix, truncation, respelling, acronym/initialism, alphanumeric, phrase, sound devices.
- Borrowed family: founder/person, place, mythology/history/culture, ingredient/technology.
Generation: project vocabulary/morphemes first, obvious due-diligence pass before blue-sky, territory-separated independent passes, banned-pattern list (category-average compounds, trendy suffixes), reasons per candidate, suspend judgment. Volume planned by category crowdedness and screening capacity; agency volumes (100–2,000) are marketing claims, never spec constants.
Anti-homogenization: disguised-brief passes, cross-pass divergence, list-similarity measured in eval. Sound symbolism = generation heuristic/tie-breaker only, never scored fact.

### 4.3 Elimination
Cheapest kill first; knockout interleaved early, never present unscreened favorites. Hard gates pass/fail before any scoring; gate failure kills regardless of score. Gates are brief-specific (exact .com is not a universal hard gate).
Order: brief fit/distinctiveness → say/spell/remember → language & backlash → deterministic availability → collision search → preliminary trademark knockout → discoverability/entity audit.
Collision search variants: exact, respellings, homophones, translations/transliterations (Arabic both directions), substrings/shared roots, initials, plurals, prefix/suffix variants. Unregistered/common-law use counts, not only registrations.
Geography rings, reported separately: home market deep; plausible expansion medium; rest of world knockout (identical/near-identical same-field, famous marks). Local launch never justifies local-only checking: domains/GitHub/stores/handles are global namespaces, most jurisdictions first-to-file.

### 4.4 Testing + comparison
Behavioral tests before opinion tests: hear-once→spell/type (radio), cold-read pronunciation, delayed unaided recall, first association (first three words), comprehension, competitor lineup, in-context prototype (listing name, URL spoken, sentence/verb test). Monadic for fit/appeal; side-by-side cheaper but biased. Liking/preference votes are weak evidence, never override gates. No validated pass thresholds exist; any threshold is authored and labelled.
Native-speaker linguistic check for finalists in priority markets; synthetic panels for longlist triage only, finalists confirmed with real in-market respondents where stakes justify.
Scores kept separate, never one blended number: fit, say/spell/remember, ownability, availability, Confusion Danger, Category Clarity/Discoverability, backlash risk, future-proofing. Optional weighted total only among gate survivors, subscores visible, competitor control included, near-ties declared equals, weight-sensitivity checked.

### 4.5 Decision + secure + watch
One accountable decider; 3–5 finalists with rationale and evidence, not raw longlists; champion challenge against the favorite.
Output is name architecture, not one name: brand core; listing/display name per platform (brand + category phrase within field limits); subtitle/short description; keyword set per channel; web title; localized variants; growth-stage variant (descriptor-heavy while unknown, shrink only on measured branded demand).
Domain portfolio, ranked by audience fit — never one universal order: primary, defensive holds (.com redirect, country domain, misspellings if cheap), each with price, renewal, 5-year cost, premium type (registry vs aftermarket), owner-if-taken, leakage risk. Active same-field .com owner = name problem, not domain problem.
Claim/reserve checklist: domains, handles, store records, package names, trademark filing handoff to attorney. Re-run knockout immediately before serious spend.
Watch mode: new filings/publications, handle/domain changes, association drift (news, memes, anniversaries), generification. Registry watch ≠ marketplace brand-protection watch; name which one.

## 5. Guards

All judge-only, fresh context, blind packet, verdict + evidence + status labels. Deterministic first; fully-AI judge last for nuance, never clearing alone.

1. Brief Guard: can block start. Missing audience/horizon/criteria/decision owner = no generation.
2. Availability Guard: deterministic, can kill. Twelve statuses only: invalid-format, available-verified, not-found-probably-available, taken-active, taken-inactive, reserved/blocked, similar-refused, premium, held-cooldown, unknown, manual-only, not-applicable. Existence ≠ claimability ≠ protectability. Profile absence is evidence, not proof. A checker that never says unknown is guessing. These twelve statuses are availability-surface verdicts only; logo collision verdicts (found / none in searched sources / unknown) are a different surface, not interchangeable.
3. Rights/Legal Guard (naming scope: trademark/name conflicts; logo scope is element/font/tool rights — family Rights contract in shared/, per-skill scope): can kill, cannot clear. Distinctiveness spectrum judged against specific goods/services; absolute-grounds refusals (descriptive, geographic, surname, deceptive, morality where applicable — jurisdiction-split, never global); likelihood of confusion = mark similarity (sound/appearance/meaning/impression) + related goods/services + channels; class number ≠ relatedness; dead registration ≠ abandoned mark; pending/intent-to-use are live blockers; famous-mark resemblance in any field is its own hard gate; EU/UK relative grounds opposition-only vs US ex officio. Output advance/flag/eliminate; clearance opinion is attorney work.
4. Language & Backlash Guard: can kill. Pronunciation/spelling/transliteration per market (Arabic: p/b and v/f collapse, Egyptian ج/ق/ث specifics, multiple romanizations, back-transliteration + cold-read tests); slang/profanity/sexual meanings; religion/sacred terms; historical baggage (Heaven's Gate pattern); notorious people/orgs; disease/death; numbers; memes/pop culture; political loading; appropriation; mockability/initials/hashtag re-segmentation; overclaim; timing/anniversary collisions. Severity drivers shown: dominance, charge, audience awareness, proximity, globalizability, reclaimability, trajectory. Red on charge+dominance in any priority market kills; profanity/sacred violation anywhere reachable kills. Famous blunder stories verified before citation (Nova "no va" rejected as myth).
5. Discoverability Guard: flag only, never kills alone. Identity similarity (bad) vs category similarity (good) scored separately, never merged. Keyword relevance/demand/winnability separate; category word buys eligibility, never ranking; competitor-brand keywords forbidden by default; keyword domain ≠ SEO boost; entity-consistency pack promised as entity-ready, never a Knowledge Panel.
6. Evidence Guard: can block the report. Every claim status-labelled (verified/supported/provisional/disputed/rejected/authored/house rule/unknown); snippet-only never verified; unsearched jurisdictions named unsearched; evidence ledger per check (surface, string, normalized form, method, raw signal, status, confidence, URL, timestamp, checker version, next action); Confusion Danger Index 0–100 is an authored heuristic with drivers shown, explicitly not a legal probability; no fake-precision thresholds.
7. Decision Guard: flag only. Criteria not bent after seeing candidates; favorite challenged; near-ties declared equals; decider named; residual risk and attorney handoff stated.

## 6. Legal / knockout rules

- Availability and protectability are separate gates; a name can pass one and fail the other.
- Search tiers: knockout (eliminate, never confirm) → comprehensive-style search (registers + pending + common-law/internet + domains/handles) → attorney clearance opinion. Skill does tiers 1–2, never tier 3.
- Databases: USPTO Trademark Search (federal only), EUIPO eSearch, TMview (verify at office of origin; fuzzy = spelling distance, not legal similarity), WIPO Global Brand Database (not real-time, not all-global, no bulk API; absence proves nothing), UKIPO. Automation terms verified from primary ToS before any checker build.
- Company/business-name registration ≠ trademark; check as conflict signal only.
- Consent/coexistence flagged as possible path for amber conflicts, never promised.
- Documentation is a legal asset: dated scope, queries, hits assessed, reasoning — honest about unknowns.
- Egypt: disputed/unknown. WIPO links an Egyptian national collection in GBD while secondary sources claim no fully public database; coverage/freshness untested. .eg/.com.eg rules secondary-only. Report sources, dates, Arabic/Latin/transliteration variants, official/agent search done or `unknown`. Never promise Egyptian clearance. Manual-only until official access proven.

## 7. Golden eval

Versioned, expert-labelled; every release passes before shipping. False-safe rate is the primary metric (dangerous name passed), then false-kill rate, conflict recall, evidence completeness, status-label accuracy, inter-run verdict variance, generated-list similarity (homogenization).
Cases: identical same-field (must kill); identical distant-field (must not auto-kill); phonetic respelling; translation equivalent; descriptive/generic; famous mark other class; baggage name (Heaven's Gate type); Arabic transliteration variants; crowded-root name; clean coined control; checker timeout → unknown not free; unsearched jurisdiction → "unsearched"; generated list presented as screened → fail.

## 8. Open / unknown (honest)

Egypt official trademark/domain access; Egyptian Arabic slang screening resources (needs Arabic-language round); Arabic-first generation pass; licences for wanxcode/ellisjr/LegalMarc repos (learn structure, copy nothing; Nameable MIT verified, audit + pin before depending); calibration data for any score (none exists; authored heuristic until attorney/survey labels); test pass thresholds (authored); implementation language/packaging — pending.

## 9. Next steps

1. Spec accepted 2026-12-22. Shared glossary + versioned handoff schema to be written in shared/ (family task).
2. Egypt/Arabic verification passes.
3. v1 scope: orchestrator + brief + territories/generation + elimination guards/checkers minimal set; golden eval core cases.
No repo/build/card until explicitly approved.
