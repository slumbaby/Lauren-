# Current recovery checkpoint

## Confirmed

- The new public GitHub repository `slumbaby/Lauren-` exists; default branch is `main`.
- The old repository path `o6slummbaby-blip/Lauren-` currently returns 404.
- The current Cloudflare Worker is `lauren-b2-preview`; do not modify or roll it back while restoring source.
- Preserved source exists for B1/B2 formats, local B2 Studio/storage, V78 static interface, Mini-World v0.2, solver checkpoints and handoffs.
- The complete Codex runtime source and deployed Cloudflare Worker source/configuration are not in the recovery bundle.
- Cloudflare GitHub App authorization was completed, but Worker Settings → Builds still showed `Connect`; specific repository association is not confirmed.

## Fixes made in this working copy

- Fixed B2 storage header initialization (`new_b2`) to pass an integer root ID.
- Fixed B2 storage block ID/parent ID conversions so block creation and SQLite import use consistent uint64/BLOB representations.
- Added tests for both fixes and for format/storage round trips.
- Added the purple task-status UI with queued, running, checking, interrupted, blocked, failed, succeeded and cancelled states.

Original recovery archives are kept byte-for-byte in `recovery/archives/`.

## Not done

- No files have been committed to GitHub by the ChatGPT GitHub connector; its write request returned 403.
- No Cloudflare Workers Builds association has been verified.
- No new Worker has been deployed; no new live URL exists.
- Shared memory schema is a proposal, not a deployed service. The old Austin exchange is recorded as a recollection only, not a recovered transcript.
