# Lauren Codex — Portable Handoff

Repository: o6slummbaby-blip/Lauren-
Branch: lauren/codex-parity-runtime
Current implementation commit: c38c7cbf57e34632d7350e2b96af1444ff06f047
Draft PR: #54

## Mission

Continue Lauren as a bounded, persistent coding agent that can inspect a repository, work inside isolated task worktrees, edit files safely, run bounded verification, review diffs, checkpoint work, and prepare approval-gated GitHub proposals.

Do not replace the bounded execution model with an unrestricted shell.

## Verified prior proof

Commit 6a3e9a262f8c556389bd247aa4f8f50a5cb10c95 was verified by GitHub Actions:
- npm test: 237 passed, 0 failed, 0 skipped
- Wrangler deploy --dry-run: passed

The latest commit c38c7cbf57e34632d7350e2b96af1444ff06f047 adds only portable-handoff documentation after that verification point. Re-run CI before treating the latest head as freshly verified.

## Implemented capabilities

- Repository file listing/search/read with source SHA tracking
- Exact-anchor and full-file editing
- New-file and deletion proposals
- Safe file rename/move inside task worktrees
- Persistent isolated Git worktrees
- Task-local file discovery, including modified/untracked files
- Controlled structured program + argv execution
- Focused tests and syntax checks
- Read-only Git status/diff inspection
- Wrangler dry-run
- Multi-tool agent orchestration with bounded call budgets
- Persistent task checkpoints and resume
- Diff review
- Approval-gated proposal packaging
- Draft PR creation without automatic merge/deploy
- Authenticated outbound Codespaces bridge design and browser controls

## Deliberate boundaries

The agent intentionally does NOT expose:
- unrestricted shell commands
- interactive PTY sessions
- shell interpreters
- inline arbitrary scripts
- arbitrary npm scripts
- arbitrary network clients
- Git writes/pushes
- secrets access
- live deployment commands

Execution is allowlisted, structured, bounded, and audited through the task/bridge flow.

## Immediate task

Activate the authenticated Codespaces bridge and prove one harmless real task end-to-end:

1. Configure the required Worker/Codespaces bridge secrets and non-secret guard variables.
2. Start the bridge from the dedicated Codespace.
3. Create an isolated task worktree.
4. Read an allowlisted file.
5. Make a tiny reversible documentation change.
6. Run a focused test.
7. Review the isolated diff.
8. Save a checkpoint.
9. Package a pending proposal.
10. Verify the proposal state.
11. Leave main and production untouched.

## Transfer instructions

For another AI platform:
1. Give it this file.
2. Give it repository access to o6slummbaby-blip/Lauren-.
3. Checkout lauren/codex-parity-runtime.
4. Inspect src/agent-runtime.js, src/codespaces-bridge.js, scripts/lauren-codespaces-bridge.mjs, src/worker.js, and docs/codex-agent.md.
5. Run the tests before changing code.
6. Continue from observed repository state only.
7. Never invent test results, hashes, deployments, or runtime success.
8. Keep PR #54 draft/unmerged until Jacob explicitly approves release.

## Secret rule

Never put GitHub tokens, Cloudflare tokens, Codespaces bridge tokens, access codes, API keys, private keys, or session credentials into this handoff, commits, browser source, or chat.

## Release rule

PR #54 remains draft/unmerged. The production deployment workflow is tied to main. Merge/deploy requires explicit human approval.
