# Local recovery workspace test report

## Latest clean run

- `python -m compileall -q src tests` — PASS.
- `python -m unittest discover -s tests -p 'test_*.py' -v` — 6 tests passed.
- `node --test tests/status.test.cjs` — 8 tests passed.
- `node src/ui/v78/site9/tests/verify_interface.mjs` — PASS.

## Coverage

- B1 24-bit sample round trip and well-formed final CRC block.
- B2 non-empty round trip, content IDs, Studio parser, and SQLite storage import/list.
- The known B2 empty-container decoder bug is deliberately recorded by a test that confirms current behavior; it is not marked as fixed.
- Status panel distinguishes queued/blocked/running/checking/interrupted/failure/success and verifies backend reconciliation on reconnect.
- V78 interface test executes the archived inline script in a minimal DOM harness.

## Limitations

- No real browser automation pass was run for the V78 UI.
- The status panel is not wired to the live Lauren task runner yet.
- These tests do not test the original Cloudflare Worker or Codex runtime, which have not been recovered.
- No Cloudflare deploy was attempted.
