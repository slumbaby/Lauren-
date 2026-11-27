# Cross-platform handoff — Lauren / B1 / B2

You are receiving a recovered artifact bundle, not a live connection to the deleted GitHub repository.

## Start by preserving and inventorying

1. Keep this bundle unchanged and calculate/verify its root `SHA256SUMS.txt`.
2. Read `00_START_HERE/RECOVERY_STATUS.md` and `00_START_HERE/RECOVERY_VERIFICATION.md`.
3. Read `01_B1_B2/README_FIRST.md` and `01_B1_B2/B2_LAUREN_TRANSFER_BRIEF.md`.
4. Read both November 21 files in `02_CODEX_HANDOFF/`.
5. Inspect original ZIPs before editing. Do not merge their versions or silently replace archived evidence.

## Historical Codex checkpoint

- Repository: `o6slummbaby-blip/Lauren-`
- Branch: `lauren/codex-parity-runtime`
- Draft PR: `#54`
- Verified PR head recorded in handoff: `6a3e9a262f8c556389bd247aa4f8f50a5cb10c95`
- Later documentation-only handoff commit recorded: `c38c7cbf57e34632d7350e2b96af1444ff06f047`
- Historical CI record: 237 passed, 0 failed, 0 skipped; Wrangler dry-run passed.
- Historical state: PR #54 was draft, unmerged, and not deployed.

These identifiers and results are copied from the user's saved handoff documents. The actual `src/` tree for this PR is not in the bundle. Do not claim that the Codex runtime has been restored until the exact source is located and tests are rerun.

## Intended architecture

Lauren is a bounded coding agent, not an unrestricted shell agent. The saved implementation description includes repository browsing, chunked source reads, SHA-checked edits, isolated task worktrees in an owner-controlled Codespace, structured bounded command execution, test runs, diffs, checkpoints, and approval-gated draft PR packaging. The saved design deliberately excludes unrestricted shell/PTY execution, arbitrary network clients, secrets access, Git push/write commands, automatic merges, and automatic production deployment.

## Required engineering discipline

`REAL BUILD → REAL BREAK → REAL FINDING → REAL FIX → REAL TEST → REAL PROOF → BACKUP → REPEAT.`

Do not invent tests, hashes, deployments, branches, commits, or source files. Distinguish archived evidence from freshly reproduced results; distinguish the V80–V84 experiments marked `NOT_CERTIFIED` from verified targeted tests. V84's saved transfer brief says adaptive feedback underperformed its baseline and must remain disabled by default.

## Do not make side effects

Do not merge PRs, change a draft PR to ready, push to `main`, change secrets, or deploy production without Jacob's explicit approval. Never ask the user to paste API tokens or access codes into this chat or into this handoff file.
