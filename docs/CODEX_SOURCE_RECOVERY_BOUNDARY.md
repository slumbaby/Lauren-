# Codex source recovery boundary

The November 21 handoff identifies the previous repository `o6slummbaby-blip/Lauren-`, branch `lauren/codex-parity-runtime`, PR #54, verified head `6a3e9a262f8c556389bd247aa4f8f50a5cb10c95`, and later documentation-only commit `c38c7cbf57e34632d7350e2b96af1444ff06f047`.

The old repository currently returns GitHub 404, and the recovered archives do not include the PR's `src/` runtime tree. The handoff therefore supports restoring the requirements, design, and next activation task—but not reconstructing the exact runtime source. The existing Codex capability list is preserved in `LAUREN_CODEX_HANDOFF_2026-11-21.md` and `LAUREN_CODEX_HANDOFF_2026-11-21-v2.md`.

Do not mark Codex parity restored until the original source is found or a newly implemented equivalent is clearly labelled as a reconstruction, tested from a clean checkout, and verified in a real Codespaces/task-runner session.
