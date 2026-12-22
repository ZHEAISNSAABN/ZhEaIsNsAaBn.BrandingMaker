# Branding Maker — Logo / Identity Maker Skill Spec

Status: spec accepted by Hassan 2026-12-22, v0.2 hero-first amendment same day (lesson from ZhEaIsNsAaBn runs v1-v3: compliant-but-forgettable output vs richer AI-generated ribbon). Research basis: 6-track taxonomy-first remake, ~131 searches, 32 pages opened. Professional guidance separated from empirical evidence throughout. Provisional values in gates/defaults/tests: 0.

## 1. What it is

One consumer skill package inside the Branding Maker family (naming maker, logo/identity maker, future website maker). Not movie-production scale: identity is one decision chain in one engagement. This chat is the foundry; consumers install released versions and report defects back; released versions are immutable.

Shared family core: entity brief/intake, evidence/status discipline, guard contracts, handoff formats.
- Inbound handoff (from naming): approved name, meaning hierarchy, descriptor architecture (incl. per-platform listing names), positioning, markets/languages, knockout status, forbidden meanings.
- Outbound handoff (to website maker / consumer): identity kit, design tokens, guidelines, asset inventory, provenance ledger.

Modes: Create identity / Logo only / Refresh existing / Audit existing / Compare finalists / Palette-or-type only.

## 2. Data rule — hold the frame, search the world

1. Framework data (baked in, stable): pipeline, gates, guard criteria, taxonomies, construction/testing rules, evidence format.
2. Border/common data (versioned packs, dated, re-verify triggers): platform icon rules, WCAG thresholds, trademark spectrum + register map, font-licence environments, production minimum ranges, Egypt/Arabic limits, tool-terms snapshots.
3. Per-case data (live via SearchUnsearchable in production): this field's competitor logos, this symbol's canon, this market's cultural checks, this font's EULA, this tool's current terms, current trend territory.
   - Budget caps + counted diagnostic per run.
   - Privacy: searching an unreleased name/mark leaks it. Confidential mode searches less and reports `unknown` honestly.

## 3. Architecture

- Orchestrator: modes, state, stage order, budget, privacy mode, handoffs. Never approves its own output.
- 6 stage modules, loaded per stage:
  1. Intake + meaning hierarchy
  2. Field audit
  3. Territories
  4. Form exploration + construction (AI/sketch divergence for form discovery; deterministic Bézier rebuild of selected hero; typeset wordmark)
  5. Proof + testing
  6. Kit + governance
- 8 judge-only guards (fresh context, blind evidence packet, never generate):
  Meaning, Field, Visual Quality, Craft, Accessibility, Rights, AI, Evidence.
- Deterministic checkers (code, not opinion): contrast/CVD, glyph + Arabic shaping, SVG geometry/node audit, 16/32px renders, one-colour/reversed proof, variant/file completeness, perceptual-hash screening.
- Knowledge packs (tier 2) + golden eval set in foundry.
- Split triggers only: standalone checker, standalone trademark knockout, Arabic typography growth.
- Repository (Hassan, 2026-12-22): one Branding Maker monorepo, independently versioned packages — `shared/` (brief schema, evidence/status, guard contracts, handoff schema, glossary), `brand-naming/`, `logo-maker/`, later `website-maker/`. Foundry chats stay separate per maker; consumers pin package versions. Extract a package only if licensing/ownership diverges.

## 4. Pipeline

### 4.1 Intake + meaning
Entity data, audience/market, countries/languages/scripts, tier/personality, competitors, brand architecture (visibility spectrum), touchpoints ranked, mandatory/forbidden elements, legal/commercial ambition, production constraints. Hard constraints separated from taste and assumptions.
Name-meaning decomposition: denotation, connotation, etymology, story/myth, descriptor token, sound, letter affordances, unwanted meanings. Hierarchy: primary / secondary / supporting / forbidden. Authored choice (Hassan): name meaning leads, domain second — supported, not empirical law. One dominant read; secondary reward allowed.
Sacred/cultural symbol status classified; consultation where appropriate; documented approval.

### 4.2 Field audit
Sets: direct / adjacent / local / aspirational, separately. Like-with-like specimens, official/current sources, capture dates, same size/background. Record geometry, typography, spacing, colour, motif, lockup. Viewing conditions: large, small, one-colour, reversed, busy, distance/blur, silhouette.
Statement types: observation / competitor-documented claim / interpretation / unknown.
Output: conventions, crowded territory, owned-by-rival, open territory; retain / explore / avoid + refusal list. Counts with denominator; sample declared.
Limits: audit ≠ recognition ≠ legal clearance. Open territory ≠ opportunity without demand validation. Anti-default exclusion list is per-job, date-stamped (blanding predates AI).

### 4.3 Territories
Few genuinely different directions, each one mechanism linking concept, symbol/wordmark, typography, colour roles, shape language, imagery, descriptor. Semiotics: icon/index/symbol (modes co-occur). Descriptive dial set by familiarity, category valence, diversification; trademark spectrum checked (fanciful > arbitrary > suggestive > descriptive > generic). Suggestive sweet spot = supported inference, labelled as such.
Complexity budget (not always simplest): warmth/competence, exposure/familiarity, production surfaces. Archetypes = consistency heuristic only, never science.
Specimen moodboarding is mandatory before territories close: collect real visual references (marks, form, material, light, type) with source/date, each labelled take / avoid and why; references inform form language, never copied shapes. Snippet-only research does not close this stage.

### 4.4 Form exploration + construction — hero-first, staged gates
Form exploration first: AI image generation and sketching diverge on FORM (silhouette, gesture, volume, light) across territories; many directions, saturation stop by mechanism/type/silhouette diversity, count mechanisms not sketches (thumbnail counts rejected as rule). Exploration output is never a candidate: no AI lettering/Arabic, no raster final, provenance logged, similarity screening before selection.
Concept gates (selection only): mechanism, distinctiveness, visual quality/beauty, meaning hierarchy. Production gates run AFTER selection (section 4.5); 16px, one-colour, contrast, file quality must not filter concepts — they shape derived variants.
Hero master may be rich: gradient, volume, dimensional ribbon/form, light. Micro/favicon/one-colour/reversed are DERIVED simplifications of the hero (progressive removal), never the design target. A candidate that only works flat and tiny but has no hero form fails Visual Quality.
Selected form is rebuilt deterministically: Bézier path construction (tools/bezier.py), grid refinement, typeset/drawn wordmark, never AI-drawn lettering or pseudo-Arabic. Black-and-white proof is a derived-variant check, not a concept filter (supersedes black-and-white-first at concept stage). Construction grid = refinement/documentation tool, not quality proof; post-hoc sheets labelled documentation. Golden ratio allowed as authored proportion only, never quality evidence.
Optical corrections applied and documented (overshoot, thinner horizontals, optical centre, reversed thinning, counters/joins). Signature letter edits budgeted by legibility/ownability/small-size survival/licence, each purpose-tagged (fixed counts rejected).
Colour: roles + proportions per surface (60-30-10 = heuristic only); folklore rejected (no hue→buy/trust/hunger); colour weakest distinctive asset alone — pair with shape. Cultural colour charts never encoded; native-reviewer check per market.
Typography: roles, pairing, glyph coverage per exact file/weight, shaping test with real text. Arabic/Latin one system: joining, lam-alif, dots = letter identity, no letter-spacing, kashida rules, bidi isolation, digit families, native-reader test. Arabic optical size tested per pair (fixed % rejected).

### 4.5 Proof + testing
Production gates (after hero selection; failures route to derived-variant fixes first, concept kill only if no derivation survives): lineup distinctiveness, 16/32px legibility, one-colour/reversed, silhouette, accidental meanings, generic clichés, AI defaults, CVD/contrast, glyph/language, licensing, trademark/visual knockout, production constraints, cultural sensitivity, file quality.
Audience testing when in scope: recall (delayed unaided) before recognition; category identification; confusion attribution; fit; liking last, labelled, never deciding. Sample rationale tied to decision risk; no universal pass threshold (all authored).
Whole lockup tested (element interactions unstudied). Name+mark+descriptor together.

### 4.6 Kit + governance
Responsive family: master, horizontal, stacked, symbol/monogram, compact, micro/favicon, one-colour, reversed, dark-mode, app icon (Apple layered + appearances; Android layered + monochrome, auto-theme aware), social avatar, co-brand where relevant.
System: colour, typography, grid, iconography/graphic devices, imagery, motion (reduced-motion, pause control, flash limits), sonic (optional), voice basics, templates, tokens (DTCG format — community report, not W3C standard), guidelines with clear space/min size/misuse, asset inventory, owner/version/review trigger.
Files: editable vector masters (SVG/PDF verified as real paths), lockups × colourways, transparent PNG, favicon set, HEX/RGB/CMYK/Pantone with proofing warnings, licence records, provenance ledger, IP transfer separate from file delivery.
Production minimums stored as process/material/final-size ranges with test-piece trigger, never universal constants.
Refresh mode: equity audit keep/evolve/replace; scope risk messaging < visual < name.

## 5. Guards

All judge-only, fresh context, blind packet, verdict + evidence + status labels. Deterministic first, semi-AI second, fully-AI judge last for nuance, never clearing alone.

1. Meaning Guard: hierarchy honoured, misreads, unwanted associations, sacred-symbol status, descriptor architecture.
2. Field Guard: crowded/default territory, convention break justified, refusal list honoured, exclusion list current.
3. Craft Guard: geometry, optics, kerning, small-size survival, variant integrity.
4. Accessibility Guard: WCAG — logotype text exempt, surrounding identity not; colour not sole means; identity graphics meet 3:1 house rule (1.4.11 logo status disputed, not encoded settled); CVD/greyscale proof.
5. Rights Guard (logo scope: element/font/tool/visual knockout; naming scope is trademark/name — shared label, distinct scopes and verdict vocabularies): element exclusivity (constructed / exclusively licensed / CC0-with-provenance only), font EULA per environment (desktop≠logo; outlines do not cleanse licence), tool terms per tool/plan/date (ownership≠copyright≠uniqueness≠trademark safety; public-by-default and revenue rules), trademark knockout status.
6. AI Guard: tells as warnings only (tells ≠ proof of AI origin), convergence check, name-swap test, provenance ledger complete, detector scores banned as gate and as report evidence.
7. Visual Quality Guard: distinctiveness, memorability, form tension/gesture, silhouette character, premium feel, name-swap interchangeability. Authority: can kill generic/forgettable/compliant-but-dead concepts at concept gate; flags weak-but-fixable form. Judges form merit only — never rights/accessibility clearance, never passes alone.
8. Evidence Guard: every claim status-labelled (verified/supported/provisional/disputed/rejected/authored/house rule/unknown); provisional never enters gates; report only collision found / none in searched sources / unknown; never original/unique/clear.

## 6. Legal / knockout rules

- Classify name, symbol, descriptor, lockup separately on distinctiveness spectrum.
- Confusion = mark similarity (sound/appearance/meaning/impression) + related goods/services + channels. Visual score alone meaningless.
- Search levels: knockout → register variants/sound/meaning/translation → design-code/image → related classes → target country + regional + Madrid → pending → unregistered/domains/marketplaces → legal opinion.
- WIPO: not a bulk API; absence proves nothing. USPTO: no reverse-image search, design codes instead. EUIPO image search ≠ national search.
- Egypt: disputed/unknown. Report sources, dates, Arabic/Latin/transliteration variants, Madrid limits, third-party freshness, official/agent search done or `unknown`. Never promise free complete Egypt clearance.
- Copyright vs trademark separate; maximise documented human authorship; never claim copyright from tool ownership clause.
- Template/stock elements non-exclusive, unregistrable; heavy editing does not fix — rebuild from scratch.
- C2PA optional; ledger required regardless. Provenance ≠ originality.

## 7. Golden eval

Fixed cases with expected gate outcomes; every version passes before release.
Case 1: Horus Constructors — Horus primary, construction in descriptor/secondary mechanism; sacred-symbol handling; suggestive positioning.
Further cases: Arabic/Latin bilingual, refresh with equity, AI-default trap brief, template-element trap, Egypt-only launch, confidential mode.

## 8. Open / unknown (honest)

Egypt official search route; Arabic/Egyptian personality dimensions; audience-test thresholds (authored); motion/sonic outcome evidence (guidance only); D&AD normative guidance (none found); fork/adapt fatihaydost (MIT verified) vs build own — decision pending; implementation language/packaging — pending.

## 9. Tools — AI thinks, tools build, guards judge

The AI does not fully generate the final logo. Priority per Hassan's rule: deterministic tool/program first, semi-AI second, fully AI last with explicit justification, defect gates, and fallback. Rules and guards alone are insufficient; AI generation alone is disqualified (melted lettering, pseudo-Arabic, raster-only, convergence, no provenance).

- AI judgment: meaning decomposition, field-audit interpretation, territories, mechanism choice, critique.
- Deterministic construction tools: SVG/vector generation code writing clean paths on a grid; font rendering/typesetting for wordmarks; colour computation. Mark is constructed — every element exclusive and editable.
- Deterministic checkers (code, not opinion): contrast/CVD, glyph + Arabic shaping, SVG node/geometry audit, 16/32px renders, one-colour/reversed proof, variant/file completeness, perceptual-hash screening.
- Search: SearchUnsearchable for per-case data (section 2).
- AI image generation / sketching: form-exploration engine (section 4.4), expected in Create/Refresh modes unless brief forbids; divergence across territories, provenance + similarity screening, deterministic Bézier rebuild before candidate. Never final lettering, never final Arabic, never raster final.
- Construction tools must support rich form: Bézier ribbon/path builder with width profile + gradient stops (tools/bezier.py); primitive-only construction is a known failure mode.
- Tool selection: each stage states a tool demand with constraints (licence/commercial use, automation/headless shape, privacy, cost, exit path); hard gates before scoring, per Tool Guard pattern. No fitting tool → build our own checker/constructor. External tool terms checked per tool/plan/date by Rights Guard.

## 10. Next steps

1. Fork/adapt vs build-own decision.
2. v1 scope: orchestrator + intake/meaning + field audit + construction + guards/checkers minimal set; golden eval case 1.
No repo/build/card until explicitly approved.
