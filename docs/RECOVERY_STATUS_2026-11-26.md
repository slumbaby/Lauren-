# Lauren recovery bundle — 26 November 2026

## What this is

This is a preservation package assembled from files that were still present in the user's ChatGPT Library after the GitHub account deletion. It contains original ZIP archives, source files, specifications, UI prototypes, engineering notes, and the two November 21 Codex handoff documents. The original files listed in this package were copied byte-for-byte; no source archive was silently rewritten.

## What has been recovered

- B1 and B2 format specifications plus the saved Python reference files.
- The October 30 B12 handoff archive, which itself contains the transfer brief, B2 working ZIP, V65–V77 solver bundle, V77 handoff, V79 checkpoint, V80–V84 experiment/checkpoint archives, and B12 execution/evidence documents.
- A separate October 18 B2 working archive, V65–V77 solver bundle, V77 handoff ZIP, V78 interface integration ZIP, selected V79 proofs, and separate V80–V82 and V84 checkpoints.
- The November 21 Lauren Codex handoff and portable handoff documents. They preserve the exact old repository name, branch, PR number, commit identifiers, capability description, test record, safety boundaries, and next activation task.
- Earlier browser-only Lauren / Mini-World prototypes and their v0.2 handoff.

## Important: what is not recovered

The original GitHub repository `o6slummbaby-blip/Lauren-` and the actual source tree for branch `lauren/codex-parity-runtime` are **not** present in this package. The Codex handoff records PR #54 and its commits, but it is a handoff description, not the full repository source.

The November 21 handoff says PR #54 was **open, draft, unmerged, and not deployed**. It records the verified PR head `6a3e9a262f8c556389bd247aa4f8f50a5cb10c95`, then a later documentation-only handoff commit `c38c7cbf57e34632d7350e2b96af1444ff06f047`. Its prior GitHub Actions record reports 237 tests passing and a Wrangler deploy dry-run passing. Those are historical records in the handoff; this package does not reproduce that GitHub run.

The Worker URL recorded by the handoff is `https://lauren.o6slummbaby.workers.dev`. That URL is retained as a reference only. It was not live-verified during this recovery, and PR #54 was explicitly not deployed to it.

The other two repositories previously mentioned by the user are not identified by name in the recovered records. This bundle therefore preserves the Lauren / B1 / B2 material found, not a claim that all three GitHub repositories have been recovered.

## GitHub account-deletion clarification

GitHub's current documentation says that when a personal account is deleted, the account's repositories and other owned content are deleted and GitHub cannot restore that content. The separate 90-day deleted-repository restore feature applies to eligible repositories deleted while their personal account remains active; it is not a general 90-day undo window for deleting the entire account.

References:
- https://docs.github.com/en/account-and-profile/how-tos/account-management/deleting-your-personal-account
- https://docs.github.com/en/account-and-profile/reference/personal-account-reference
- https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository

## Evidence and preservation rules

- `SHA256SUMS.txt` at the package root hashes every file in this recovery bundle except the manifest itself.
- ZIP CRC checks were run on the original archived ZIP files and passed.
- The V80 working-folder verifier and targeted 58027 checks were rerun in this environment on November 26, 2026; detailed commands and results are in `RECOVERY_VERIFICATION.md`.
- The V78 static UI archive's included interface test was rerun and passed.
- B1/B2 Python reference files passed Python bytecode compilation.
- These checks do not prove that the old Cloudflare Worker is running, that the deleted GitHub source has been restored, or that the November 21 Codex code is present.

## Suggested reading order

1. `01_B1_B2/README_FIRST.md`
2. `01_B1_B2/B2_LAUREN_TRANSFER_BRIEF.md`
3. `02_CODEX_HANDOFF/LAUREN_CODEX_HANDOFF_2026-11-21-v2.md`
4. `02_CODEX_HANDOFF/LAUREN_CODEX_HANDOFF_2026-11-21.md`
5. `04_B2_CHECKPOINTS/B2_LAUREN_working.zip` and `04_B2_CHECKPOINTS/LAUREN_B2_SOLVER_BUNDLE_V65-V77.zip`
6. `03_UI_PROTOTYPES/LAUREN_B2_V78_interface_integration.zip`

## Security

No GitHub token, Cloudflare API token, Codespaces bridge token, access code, password, or other secret is included. Do not add secrets to this archive or paste them into another AI platform. Configure them only through the relevant provider's secret manager.
