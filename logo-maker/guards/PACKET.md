# Guard packet — blind evidence in, verdict out

Guards are judge-only: fresh context, blind packet, never generate or fix.
Deterministic checkers measure first, semi-AI flags second, fully-AI judge
last for nuance and never clearing alone. This file is the contract every
guard run follows; `README.md` lists what each guard judges.

## Blind packet (input)

The orchestrator assembles the packet; the guard sees nothing else — no
candidate rationale, no designer intent, no other guard's verdict, no
conversation history. Intent is exactly what biases a judge, so it stays out.

```json
{
  "packet_version": 1,
  "guard": "meaning|field|visual-quality|craft|accessibility|rights|ai|evidence|cold-read|holistic-jury|measurement-validity|equity|divergence|claims|culture-consent|privacy|rollout|panel-auditor",
  "stage_exit": "G0|G1|G2|G3|G4|G5|G6|G7|G8",
  "brief": {
    "entity": "what it is/does, audience, markets/languages/scripts",
    "name": "approved name or null",
    "meaning_hierarchy": {"primary": [], "secondary": [], "supporting": [], "forbidden": []},
    "descriptor_architecture": "descriptor + per-platform listing names",
    "hard_constraints": [],
    "privacy_mode": "standard|confidential"
  },
  "candidate": {
    "id": "stable candidate id",
    "mechanism": "one dominant read, stated neutrally",
    "artifacts": ["paths/hashes of SVG, renders, colour/type specs under review"],
    "colourways": ["colour", "one-colour", "reversed"],
    "sizes_rendered_px": [16, 32, 48, 180, 512]
  },
  "evidence": [
    {
      "claim": "one claim, one line",
      "status": "verified|supported|provisional|disputed|rejected|authored|house rule|unknown",
      "source": "opened page / checker output / search record, with date",
      "scope": "what it covers and what it does not"
    }
  ],
  "checker_outputs": ["deterministic measurements, verbatim, with tool version"],
  "field_sample": "field guard only: declared competitor set, counts with denominator, capture dates",
  "visual_quality": "visual-quality guard only: hero form renders, moodboard quality bar, lineup silhouettes",
  "rights_record": "rights guard only: element origins, font/tool terms checked per plan/date, knockout scope",
  "unknowns": ["named gaps — unsearched, untested, unverifiable in this run"]
}
```

Rules:
- Every evidence item carries a status label; snippet-only is never
  `verified`. Provisional items may inform a flag, never a pass.
- Checker output is evidence, not verdict: the guard reads the number and
  the threshold's status (standard, house rule, or authored) separately.
- Confidential mode: packet records what was *not* searched; the guard must
  verdict `unknown` on anything that search would have settled.
- A packet missing its guard-specific section is malformed: verdict
  `unknown`, required action "rebuild packet", no judging around the gap.

## Verdict (output)

```json
{
  "guard": "meaning|field|visual-quality|craft|accessibility|rights|ai|evidence|cold-read|holistic-jury|measurement-validity|equity|divergence|claims|culture-consent|privacy|rollout|panel-auditor",
  "candidate_id": "echoed from packet",
  "verdict": "pass|flag|kill|unknown",
  "drivers": ["the specific findings that decided it, worst first"],
  "evidence_refs": ["packet evidence/checker items relied on"],
  "status_labels": ["status of each driver claim"],
  "required_action": "none | named fix owned by a stage module | named search/test | escalate to user",
  "residual_unknowns": ["what this verdict does not cover"]
}
```

- `pass` = no driver against the candidate within this guard's scope and
  evidence. It is never "original", "unique", or "clear" — those words are
  banned in verdicts (Evidence guard kills a report that uses them).
- `flag` = candidate may proceed only with the named action done or the
  risk explicitly accepted by the user, recorded.
- `kill` = hard-gate failure; candidate stops regardless of other guards.
- `unknown` = evidence insufficient; guessing is not a verdict. Unknown
  blocks any claim that depends on it, not necessarily the whole run.
- Guards never propose the fix design; `required_action` names the owning
  stage module. A guard that redesigns has stopped judging.

## Authority per guard

| Guard | Can kill | Can pass alone | Scope limit |
|---|---|---|---|
| Meaning | yes — forbidden meaning, dominant misread, sacred-symbol misuse | no | hierarchy/misreads only, not taste |
| Field | yes — crowded/default territory, refusal-list hit | no | declared sample only; audit ≠ recognition ≠ clearance |
| Craft | yes — small-size death, geometry/optics failure | no | construction quality, not concept merit |
| Accessibility | yes — identity contrast/CVD failure | no | logotype text exempt; surrounding identity is not |
| Rights | yes — non-exclusive element, licence/terms breach, knockout collision | never clears | knockout only; clearance opinion is attorney work |
| AI | yes — provenance incomplete, convergence/default hit | no | tells are warnings, never proof of AI origin |
| Visual Quality | yes — generic/forgettable/compliant-but-dead at concept gate | no | form merit only, not clearance |
| Evidence | yes — unlabelled/provisional-in-gate/banned claim in report | no | report integrity, not design merit |

No single guard pass ships a candidate: stage exit needs every in-scope
guard at `pass`, or `flag` with its action done/accepted, and no `kill`.
Rights and Evidence `unknown` block delivery claims even when others pass.

Cold-Read packet: work + minimal context only, no brief; verdict locked before
brief-aware delta is computed; delta reported, never averaged. Criteria packet
is locked observable criteria stripped of rationale/preference/prior scores.
Order-swap finalists; flip = tie. Dissent preserved verbatim.

## Critique/Gap packet
Phase A packet: output only, no brief. Phase B packet: brief, preferences, locked style sub-type/axes, domain surfaces, palette artifact. Verdict enum gap:none|minor|major|blocker per dimension with output evidence.

## v0.5 packet rules
Packet compiler allowlist per seat, hash manifest, unique canary marker,
exposure log entry per packet. Generators never receive incumbent logo,
prior scores/verdicts, taste signals, private meaning. Gap critic Phase A
is output-only and sealed before Phase B brief packet. Candidate section
must reference construction record id; missing record = malformed packet,
verdict unknown. Testing evidence must carry tier label T0/T1/T2/T3 or
not-run. Canary found in another seat output = leak, stage blocked.
