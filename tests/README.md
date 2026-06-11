# Tests

This directory contains lightweight JSON fixtures for the validation scripts.

Run from the repository root:

```bash
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/valid-turn.json
```

Expected result:

```text
OK: turn validation passed
```

The invalid fixtures are intended to fail:

```bash
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/invalid-cash-turn.json
python scripts/validate_turn.py --state tests/fixtures/invalid-equity-state.json --turn tests/fixtures/valid-turn.json
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/invalid-capacity-turn.json
```

Expected failure categories:

| Fixture | Expected error |
|---|---|
| `invalid-cash-turn.json` | Cash mismatch |
| `invalid-equity-state.json` | Equity share total mismatch |
| `invalid-capacity-turn.json` | Capacity overspent |
