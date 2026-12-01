
CREATE TABLE IF NOT EXISTS workflow_runs (
    workflow_id TEXT PRIMARY KEY,
    task_description TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT,
    completed_at TEXT,
    duration_ms REAL
);

CREATE TABLE IF NOT EXISTS workflow_steps (
    step_id TEXT NOT NULL,
    workflow_id TEXT NOT NULL,
    name TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL,
    inputs TEXT,
    outputs TEXT,
    error_message TEXT,
    started_at TEXT,
    completed_at TEXT,
    duration_ms REAL,
    attempt INTEGER DEFAULT 0,
    depends_on TEXT,
    PRIMARY KEY (workflow_id, step_id),
    FOREIGN KEY (workflow_id)
        REFERENCES workflow_runs(workflow_id)
);

CREATE TABLE IF NOT EXISTS trace_events (
    event_id TEXT PRIMARY KEY,
    workflow_id TEXT NOT NULL,
    step_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    timestamp TEXT,
    message TEXT,
    attempt INTEGER,
    inputs TEXT,
    outputs TEXT,
    error TEXT,
    duration_ms REAL,
    log_level TEXT,
    FOREIGN KEY (workflow_id)
        REFERENCES workflow_runs(workflow_id)
);

CREATE TABLE IF NOT EXISTS diagnoses (
    diagnosis_id INTEGER PRIMARY KEY AUTOINCREMENT,
    workflow_id TEXT NOT NULL,
    root_cause TEXT,
    failure_evidence TEXT,
    impact TEXT,
    steps_to_revisit TEXT,
    corrective_action TEXT,
    confidence TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (workflow_id)
        REFERENCES workflow_runs(workflow_id)
);
