# Lauren memory import and cross-platform sharing plan

## Why this is needed

The currently live Lauren preview states that conversation history stays on the device and that shared memory is opt-in. Device-local history is not a shared, durable memory service. A project summary alone also cannot reproduce every original conversation.

## Import sources

1. **Old Lauren interface history:** first try to export the original browser/app conversation store while still available. If the old client used browser-local storage, export only the Lauren-origin data and preserve original timestamps/turn order. Do not click “Clear conversation” before export.
2. **ChatGPT history:** use a user-requested ChatGPT data export and import the relevant Lauren/B1/B2 conversations from its conversation JSON. The importer must preserve the original conversation IDs, message timestamps, roles, and ordering.
3. **Other agent platforms:** accept a documented JSONL/JSON import format with `platform`, `conversation_id`, `turn_id`, `speaker`, `content`, `timestamp`, and optional `content_sha256`.
4. **Project files:** import the recovered Library handoffs, B1/B2 specifications, ZIP manifests, Codex handoffs, and checkpoint archives as source documents, not as verbatim chat turns.

## Memory layers

- **Raw history:** immutable imported turns, with hashes and provenance.
- **Project memory:** a versioned index of durable facts, decisions, constraints, features, and unresolved issues.
- **Session recap:** a compact handoff generated at the end of a session, linked to tasks/files/commits.
- **Task evidence:** append-only status and tool/test/deployment events, keyed by stable task ID.
- **User preferences:** only explicit, consented preferences; keep private/sensitive information out of shared agent memory unless specifically necessary and approved.

## Query/retrieval behavior

At the start of a new conversation/task, Lauren should load:

1. Project identity and current checkpoint.
2. Relevant decisions and constraints.
3. The latest session recap.
4. Source-backed snippets from raw conversation history matching the user's question.
5. Open tasks and any unresolved blockers.

Every result should state its provenance internally and distinguish exact imported conversation text from a summary or user recollection. If the Austin first-conversation transcript cannot be recovered, Lauren should say that only the topic is remembered, not invent the answer.

## Suggested API contract (not live endpoints)

- `POST /api/memory/import` — authenticated import of transcripts/documents.
- `GET /api/memory/search?q=...&project_id=...` — retrieve relevant memory with provenance.
- `GET /api/memory/project?project_id=...` — fetch current approved project summary.
- `POST /api/memory/entries` — propose a memory version; require owner approval before cross-agent sharing.
- `GET /api/tasks/:task_id` — authoritative task state and current heartbeat.
- `GET /api/tasks/:task_id/events` — append-only work evidence.
- `POST /api/tasks/:task_id/cancel` — request cancellation; task runner must confirm separately.

These are proposed contracts only. Do not imply the endpoints exist until implemented and tested in the recovered Worker source.

## Security and owner controls

- Authenticate each agent separately; use scoped service identities/tokens in provider secret storage, never chat messages or repository files.
- Enforce per-project read/write scopes and owner-approved integrations.
- Keep conversation data private by default; cross-agent sharing is opt-in.
- Provide inspect, export, correct, revoke, and delete controls.
- Redact secrets, access codes, tokens, cookies, and environment values from raw tool logs.
