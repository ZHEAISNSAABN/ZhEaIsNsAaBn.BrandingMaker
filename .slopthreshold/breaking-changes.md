# Breaking changes

## 0.1.11 / logo-maker 0.24.0 (2026-12-28)

- Validator version is 0.24.0: receipts written by 0.22.0 must be re-made with present.py.
- CVD screening uses corrected matrices: some palettes that passed now fail.
- run_validator.py blocks a run without a winner, or without round-log.jsonl when search is claimed.
- kit.py colour tokens are DTCG objects, not hex strings; type roles hold separate family and weight tokens.
- dirty.py can return "unknown"; clocks.paris_priority status text changed.
