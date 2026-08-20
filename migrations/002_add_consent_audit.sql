CREATE TABLE IF NOT EXISTS consent_records (
    id TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL,
    purpose TEXT NOT NULL,
    granted_at TEXT,
    revoked_at TEXT
);

CREATE TABLE IF NOT EXISTS audit_events (
    id TEXT PRIMARY KEY,
    actor_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    resource_id TEXT,
    correlation_id TEXT NOT NULL,
    created_at TEXT NOT NULL
);
