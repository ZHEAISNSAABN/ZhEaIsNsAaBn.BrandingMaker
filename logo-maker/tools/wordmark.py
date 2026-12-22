"""Wordmark typesetting spec (stdlib only, no font file dependency).

The wordmark is typeset/drawn from a real licensed typeface - never
AI-drawn lettering. This module records the typesetting decisions
(tracking, kerning pairs, signature edits) as data so they are reviewable
and reproducible. Honest limits: without the font file it cannot measure
glyphs, shape Arabic, or render; advance widths must be supplied by the
caller from the actual font, and glyph/shaping tests run in checkers
against real text. A spec with no widths is a plan, not a proof.
"""

from dataclasses import dataclass, field

EDIT_PURPOSES = ("repair", "ownable-detail", "meaning-mechanism", "optical-fix")


@dataclass
class SignatureEdit:
    """One deliberate letter alteration, purpose-tagged (counts are not a rule)."""

    letter_index: int
    description: str
    purpose: str

    def validate(self, text):
        problems = []
        if self.purpose not in EDIT_PURPOSES:
            problems.append(f"unknown edit purpose: {self.purpose!r}")
        if not 0 <= self.letter_index < len(text):
            problems.append(f"edit index {self.letter_index} outside wordmark text")
        if not self.description.strip():
            problems.append("signature edit without description")
        return problems


@dataclass
class WordmarkSpec:
    text: str
    font_family: str  # name only; licence checked per environment by Rights guard
    script: str = "latin"  # latin | arabic | other
    tracking_em: float = 0.0  # letter-spacing rhythm, in em
    kerning_em: dict = field(default_factory=dict)  # "AV" -> pair adjustment in em
    signature_edits: list = field(default_factory=list)
    case: str = "as-is"  # as-is | upper | lower | title

    def validate(self):
        problems = []
        if not self.text.strip():
            problems.append("empty wordmark text")
        if not self.font_family.strip():
            problems.append("no font family declared")
        if self.script == "arabic" and self.tracking_em != 0:
            # Arabic is cursive; letter-spacing breaks joining. Kashida is
            # a justification device, not tracking.
            problems.append("arabic wordmark with letter-spacing: joining would break")
        for pair in self.kerning_em:
            if len(pair) != 2:
                problems.append(f"kerning key {pair!r} is not a letter pair")
            elif pair not in self.text:
                problems.append(f"kerning pair {pair!r} does not occur in wordmark")
        for edit in self.signature_edits:
            problems.extend(edit.validate(self.text))
        return problems

    def positions(self, advance_widths_em):
        """Glyph x-positions in em from caller-supplied advance widths.

        advance_widths_em: {character: width}. Missing glyphs raise -
        silently substituting a width would fake the proof."""
        missing = [ch for ch in self.text if ch not in advance_widths_em]
        if missing:
            raise ValueError(f"no advance width for: {sorted(set(missing))}")
        xs, cursor = [], 0.0
        for i, ch in enumerate(self.text):
            xs.append(round(cursor, 6))
            cursor += advance_widths_em[ch] + self.tracking_em
            if i + 1 < len(self.text):
                cursor += self.kerning_em.get(self.text[i : i + 2], 0.0)
        return xs

    def total_width_em(self, advance_widths_em):
        xs = self.positions(advance_widths_em)
        return round(xs[-1] + advance_widths_em[self.text[-1]], 6) if xs else 0.0

    def to_dict(self):
        return {
            "text": self.text,
            "font_family": self.font_family,
            "script": self.script,
            "tracking_em": self.tracking_em,
            "kerning_em": dict(self.kerning_em),
            "signature_edits": [
                {
                    "letter_index": e.letter_index,
                    "description": e.description,
                    "purpose": e.purpose,
                }
                for e in self.signature_edits
            ],
            "case": self.case,
            "limits": "spec only: no glyph measurement, shaping, or rendering without the font file",
        }
