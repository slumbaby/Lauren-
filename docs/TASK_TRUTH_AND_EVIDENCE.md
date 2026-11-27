# Lauren task truth and evidence contract

The status bar must not be used as proof by itself. It is a display of events emitted by the actual task runner. The chat response, Engineering Dock, and task record must agree.

## Required task states

- `queued`: a task record exists, but execution has not started. The UI must not label this as working.
- `running`: a worker/agent has acquired the task and emitted a fresh heartbeat.
- `checking`: the browser or worker is checking whether a previously active task still exists.
- `interrupted`: an actual request/heartbeat failed or the connection was lost; the task outcome is not known yet.
- `blocked`: a required permission, repository, secret binding, or external dependency is unavailable. Show the blocker; do not hide it behind a spinner.
- `failed`: the task runner has returned a terminal failure with an error record.
- `succeeded`: all required operations completed and the task runner persisted a success record. The UI may render this as COMPLETE, but the canonical backend state remains `succeeded`.

Do not say "I am working" unless the task is `running` and a recent heartbeat confirms that a runner is active. A queued task should be described as queued. If the system cannot start work, say it is blocked and state the concrete blocker.

## Append-only evidence events

Every real operation should produce a timestamped event tied to one stable `task_id`:

| Event | Evidence required |
|---|---|
| `task.created` | task ID, user request, creation time |
| `task.started` | runner ID, start time, execution environment |
| `task.heartbeat` | runner ID, current stage, heartbeat time |
| `tool.started` | tool/action name, normalized arguments with secrets redacted |
| `tool.succeeded` | result reference, duration, returned status |
| `tool.failed` | error class/message, retry count, correlation ID |
| `file.changed` | repository, branch, path, before/after blob SHA or commit SHA |
| `test.started` | exact command, working directory, commit under test |
| `test.finished` | exit code, passed/failed/skipped counts, log reference |
| `task.completed` | terminal state, commit/deployment references, verification summary |

Events are append-only. Retrying an operation creates a new event and references the prior attempt; it must not erase a failure. Redact tokens, cookies, environment variables, and private user data from logs.

## Completion gate

The chat must not say that a code change was completed merely because a patch was drafted or a GitHub call was attempted. The `succeeded` state requires:

1. The write operation returned success.
2. The resulting commit SHA and repository URL were recorded, or the actual changed local files were recorded for a non-Git workspace.
3. The declared tests were run against that exact revision.
4. Test exit status and output summary were captured.
5. If deployment was requested, Cloudflare returned a deployment/version identifier and the actual test URL responded successfully.

If any requirement is missing, the UI/chat must say `pending verification`, `blocked`, or `failed`—not `complete`.

## Repository and hosting connection must be separate probes

Expose these as separate statuses; never collapse them into one green "connected" badge:

1. **GitHub account auth** — authenticated login and timestamp of last successful API probe.
2. **Repository access** — exact `owner/repo`, permission check, and read/write probe result.
3. **Cloudflare GitHub App authorization** — installation ID and repository selection (from the Cloudflare setup flow).
4. **Worker Builds association** — exact Cloudflare Worker ↔ GitHub repository ↔ branch mapping from Settings > Builds.
5. **Latest build** — build ID, commit SHA, build result and error log reference.
6. **Live deployment** — Worker name, version ID, deployed traffic percentage, deployment time, and a successful HTTP smoke check.

For this project, authorizing the Cloudflare GitHub App is not sufficient to prove that Workers Builds is connected to `slumbaby/Lauren-`. The Worker Settings > Builds page must show that repository association.

## Connection and heartbeat behavior

- Browser `offline`/`online` events are useful signals but do not detect every server-side outage.
- Every running task needs a server heartbeat. If the runner heartbeat is stale for the configured threshold (for example, 30–60 seconds), show `No recent update` / `Checking connection`; do not keep displaying an indefinite `Working` state.
- A failed API request, WebSocket close, timeout, or failed status poll should emit `connectionLost`/`interrupted` with a correlation ID.
- When connectivity returns, query the authoritative task record by task ID. Only return to `running` if the server confirms the same task and a fresh heartbeat.
- If no authoritative task record is found, report `status unknown` or clear to idle according to the backend response. Never assume it completed.

## Chat wording rules

- Before starting: "I can start this, but it has not run yet."
- Queued: "Task queued; waiting for a runner."
- Running with heartbeat: "Working — last update 8 seconds ago; stage BUILD."
- Blocked: "Blocked — this GitHub integration can read the repository but its write call was rejected with 403. No files were changed."
- Failed: "Failed — tool X returned error Y. No successful change was recorded."
- Completed: include repository, branch, commit SHA, changed paths, test command/result, and deployment/version URL if applicable.

The assistant must report tool outputs accurately. A tool invocation attempt is not a successful action. A 403, 404, timeout, failed test, or missing deployment URL must remain visible in the task record.
