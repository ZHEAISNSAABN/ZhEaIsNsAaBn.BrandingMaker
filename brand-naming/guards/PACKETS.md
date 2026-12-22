# Guard packets (v1)
Each guard receives blind packet: brief criteria+gates, candidate, evidence rows for its surface only. No generator reasoning, no other guard verdicts.
Verdict format: guard, candidate, verdict (pass/flag/kill or advance/flag/eliminate for Rights), drivers[], evidence_refs[], status, unsearched[].
Authority per ../../shared/GUARD-CONTRACTS.md. Guards never generate or fix.
