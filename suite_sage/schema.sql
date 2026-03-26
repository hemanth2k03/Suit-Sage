PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS test_cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_key TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    component TEXT NOT NULL,
    area TEXT NOT NULL,
    test_type TEXT NOT NULL,
    automation_level TEXT NOT NULL,
    owner TEXT NOT NULL,
    criticality INTEGER NOT NULL CHECK (criticality BETWEEN 1 AND 5),
    estimated_minutes INTEGER NOT NULL CHECK (estimated_minutes > 0),
    tags_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS executions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    test_case_id INTEGER NOT NULL,
    environment TEXT NOT NULL,
    release_tag TEXT NOT NULL,
    result TEXT NOT NULL CHECK (result IN ('passed', 'failed', 'blocked')),
    duration_seconds INTEGER NOT NULL CHECK (duration_seconds > 0),
    notes TEXT NOT NULL DEFAULT '',
    defect_ticket TEXT NOT NULL DEFAULT '',
    executed_at TEXT NOT NULL,
    FOREIGN KEY (test_case_id) REFERENCES test_cases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS plan_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    release_name TEXT NOT NULL,
    focus_mode TEXT NOT NULL,
    changed_components_json TEXT NOT NULL,
    available_minutes INTEGER NOT NULL CHECK (available_minutes > 0),
    generated_at TEXT NOT NULL,
    selected_tests_json TEXT NOT NULL,
    summary_json TEXT NOT NULL
);
