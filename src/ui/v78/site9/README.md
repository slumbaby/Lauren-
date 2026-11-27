# LAUREN / B2 public engineering record — interface integration checkpoint

This is a static public artifact for the B2 Bit Fabric / LAUREN project.

## Included
- `index.html` — public B2 engineering record, updated to link to the Lauren interface.
- `Lauren.html` — supplied Lauren front-end prototype, adapted to run without external font/network dependencies.
- `Lauren.md` — supplied companion note, preserved as provided.
- `evidence/LAUREN_B2_V49_hardened_release.zip` — V49 evidence package.
- `evidence/LAUREN_B2_V50_branching_DAG_release.zip` — V50 evidence package.
- `evidence/LAUREN_B2_V51_general_DAG_release.zip` — V51 evidence package.
- `SHA256SUMS.txt` — integrity manifest for the core site files and evidence packages.
- `tests/verify_interface.py` — optional browser interaction test.
- `TEST_REPORT.md` — checks performed for this integration checkpoint.

## Run locally
From this directory, run `python3 -m http.server 8000` and open `http://127.0.0.1:8000/site9/` (or serve the `site9` directory directly and open `/`).

## Prototype boundary
The Lauren interface is currently front-end-only. Its input gate checks text locally and then toggles the displayed view. It is **not authentication or authorization**; nothing is sent to a server or persisted, and app slots are inactive placeholders. Do not enter secrets or sensitive information.

The V49/V50/V51 benchmark claims remain bounded engineering results, not proof of consciousness, AGI, or unrestricted general intelligence. V51 declares an expression-equivalent synthesis boundary of at most seven internal nodes and fails closed outside that boundary.
