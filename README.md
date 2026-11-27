# Lauren — recovered project workspace

This repository reassembles the source and evidence that remained in the ChatGPT Library after the former GitHub account was deleted. It is a **recovery workspace**, not a claim that the deleted GitHub repository, Codex runtime, or deployed Worker source has been fully restored.

## What is here

- `src/formats/`: recovered B1 v1 and B2 Bit Fabric reference implementations.
- `src/storage/`: recovered B2 SQLite storage and local Studio prototypes.
- `src/ui/v78/`: preserved V78 static interface integration and its original test.
- `src/ui/miniworld/`: preserved v0.2 Mini-World prototype.
- `src/ui/lauren-work-status.js`: purple task-state panel, with queued/running/checking/interrupted/blocked/failed/succeeded states. It is a UI component until wired to the real backend task runner.
- `memory/`: source-labelled project memory, import design, and proposed durable-memory schema.
- `docs/`: B1/B2 specifications, historical handoffs, recovery status, issues, and the task evidence contract.
- `recovery/archives/`: original ZIP archives preserved unchanged.

## What is not restored

- The deleted GitHub repository `o6slummbaby-blip/Lauren-` and its branch source.
- The source tree from the former draft PR #54 (`lauren/codex-parity-runtime`).
- The complete deployed Cloudflare Worker source, Wrangler configuration, and live bindings.
- A live cross-platform memory service or real task runner/heartbeat API.
- A new live Cloudflare URL.

The exact PR #54 head and historical CI record are retained in `docs/LAUREN_CODEX_HANDOFF_2026-11-21.md`. Those are historical references, not source code in this repo.

## Run local verification

Requirements: Python 3.10+ and Node.js 18+.

```bash
python -m compileall -q src tests
python -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/status.test.cjs
node src/ui/v78/site9/tests/verify_interface.mjs
```

## Run B2 Studio locally

```bash
python src/storage/b2_studio.py
```

Open `http://127.0.0.1:8787`. Keep it on loopback. This local storage prototype is not the public Lauren interface or AI runtime.

## Engineering rule

`REAL BUILD → REAL BREAK → REAL FINDING → REAL FIX → REAL TEST → REAL PROOF → BACKUP → REPEAT`

Never claim a task is running without a runner heartbeat. Never claim code was changed without an actual Git change/commit. Never claim tests passed without current command output. Never claim deployment without a Cloudflare deployment/version ID and successful HTTP smoke test.

## Deployment policy

There is deliberately **no automatic Cloudflare production deployment workflow** in this recovery workspace. First recover the original Worker source and bindings, then establish a separate preview deployment and test it. Keep the existing `lauren-b2-preview` Worker untouched until the new preview is verified.

## GitHub upload note

The ChatGPT GitHub connector is read-only, so repository writes must be made through the repository owner's GitHub web session or another authorized coding environment. The mobile importer instructions are in `docs/BOOTSTRAP_MOBILE_STEPS.md`; the initial import workflow is supplied separately as `LAUREN_IMPORT_RECOVERY_WORKFLOW.yml`.
