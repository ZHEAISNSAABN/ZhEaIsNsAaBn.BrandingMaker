# WCAG / accessibility

Pack date: 2026-12-22. Tier: border/common data. Status labels per claim; re-verify triggers listed. Per-case specifics are searched live (SearchUnsearchable), never assumed from this pack.

## Verified (W3C opened 2026-12-21)
- Logotype text has no contrast requirement (1.4.3/1.4.6 family) — narrow exemption. Beyond the logo, insufficient contrast due to corporate identity/brand guidelines is NOT exempt: body text, buttons, links, icons, states, meaningful graphics still need contrast.
- Normal text AA 4.5:1; large text and meaningful non-text generally 3:1. Ratios are thresholds, no rounding: 4.499:1 fails 4.5:1.
- Logo as UI link/control: provide sufficient-contrast variant or equivalent name. Author-choice low-contrast presentation of a normally-passing logo may not be exempt.
## Supported
- 1.4.1: colour must not be the only visual means of conveying information; lightness difference >=3:1 can count as additional distinction unless the specific colour must be perceived.
- Test greyscale + colour-vision simulations; compute contrast deterministically (checkers/), never by eye.
## Disputed — do not encode settled
- Whether 1.4.11 (non-text contrast) exempts logos. House rule: identity graphics/UI uses meet 3:1; pure logotype documented exempt under 1.4.3 only.
## Re-verify triggers
WCAG version change, APCA adoption status change, new surface type (signage, packaging, motion).
