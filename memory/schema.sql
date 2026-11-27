-- Proposed durable shared-memory/task-evidence schema for Cloudflare D1 or
-- SQLite-backed Durable Objects. This is a schema proposal, not a deployed DB.

CREATE TABLE IF NOT EXISTS conversations (
  conversation_id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  platform TEXT NOT NULL,
  external_conversation_id TEXT,
  title TEXT,
  started_at TEXT,
  last_message_at TEXT,
  import_status TEXT NOT NULL DEFAULT 'indexed',
  source_sha256 TEXT,
  provenance_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversation_turns (
  turn_id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversations(conversation_id),
  turn_index INTEGER NOT NULL,
  speaker TEXT NOT NULL CHECK (speaker IN ('user','assistant','system','tool','other')),
  content TEXT NOT NULL,
  original_timestamp TEXT,
  imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  content_sha256 TEXT NOT NULL,
  provenance_json TEXT NOT NULL DEFAULT '{}',
  UNIQUE(conversation_id, turn_index)
);

CREATE TABLE IF NOT EXISTS memory_versions (
  memory_id TEXT NOT NULL,
  version INTEGER NOT NULL,
  project_id TEXT NOT NULL,
  category TEXT NOT NULL,
  memory_key TEXT NOT NULL,
  content_json TEXT NOT NULL,
  source_type TEXT NOT NULL,
  source_ref TEXT,
  confidence TEXT NOT NULL CHECK (confidence IN ('direct','imported','user_recollection','inference')),
  approval_status TEXT NOT NULL DEFAULT 'pending' CHECK (approval_status IN ('pending','approved','rejected','superseded')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_by TEXT NOT NULL,
  PRIMARY KEY(memory_id, version)
);

CREATE TABLE IF NOT EXISTS agent_access (
  agent_id TEXT PRIMARY KEY,
  platform TEXT NOT NULL,
  project_id TEXT NOT NULL,
  scope_json TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0,1)),
  approved_at TEXT,
  last_seen_at TEXT
);

CREATE TABLE IF NOT EXISTS tasks (
  task_id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  requested_by TEXT NOT NULL,
  title TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('queued','running','checking','interrupted','blocked','cancel-requested','failed','succeeded','cancelled')),
  stage TEXT,
  runner_id TEXT,
  heartbeat_at TEXT,
  started_at TEXT,
  finished_at TEXT,
  repository TEXT,
  branch TEXT,
  commit_sha TEXT,
  deployment_id TEXT,
  result_summary TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS task_events (
  event_id TEXT PRIMARY KEY,
  task_id TEXT NOT NULL REFERENCES tasks(task_id),
  event_type TEXT NOT NULL,
  event_timestamp TEXT NOT NULL,
  actor TEXT NOT NULL,
  payload_json TEXT NOT NULL DEFAULT '{}',
  correlation_id TEXT,
  prior_event_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_turns_conversation ON conversation_turns(conversation_id, turn_index);
CREATE INDEX IF NOT EXISTS idx_memories_project ON memory_versions(project_id, approval_status, category);
CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_task_events_task ON task_events(task_id, event_timestamp);

-- Evidence events are append-only. Corrections are new events, not rewrites.
CREATE TRIGGER IF NOT EXISTS task_events_no_update
BEFORE UPDATE ON task_events BEGIN
  SELECT RAISE(ABORT, 'task_events are append-only');
END;
CREATE TRIGGER IF NOT EXISTS task_events_no_delete
BEFORE DELETE ON task_events BEGIN
  SELECT RAISE(ABORT, 'task_events are append-only');
END;
