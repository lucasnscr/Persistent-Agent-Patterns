from contextlib import contextmanager
import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS goals (
    id TEXT PRIMARY KEY,
    scope TEXT NOT NULL,
    outcome TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'paused', 'completed', 'abandoned')),
    next_check INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS criteria (
    goal_id TEXT REFERENCES goals(id),
    repository TEXT NOT NULL,
    name TEXT NOT NULL,
    evidence TEXT,
    PRIMARY KEY (goal_id, repository, name)
);
CREATE TABLE IF NOT EXISTS watch_events (
    scope TEXT NOT NULL,
    id TEXT NOT NULL,
    action TEXT NOT NULL,
    repository TEXT NOT NULL,
    due INTEGER,
    PRIMARY KEY (scope, id)
);
CREATE TABLE IF NOT EXISTS playbook_runs (
    scope TEXT NOT NULL,
    skill TEXT NOT NULL,
    version TEXT NOT NULL,
    slot INTEGER NOT NULL,
    summary TEXT NOT NULL,
    PRIMARY KEY (scope, skill, slot)
);
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY,
    scope TEXT NOT NULL,
    topic TEXT NOT NULL,
    value TEXT NOT NULL,
    source TEXT NOT NULL,
    confirmed INTEGER NOT NULL CHECK (confirmed IN (0, 1)),
    UNIQUE (scope, topic, value, source)
);
CREATE TABLE IF NOT EXISTS memories (
    scope TEXT NOT NULL,
    topic TEXT NOT NULL,
    value TEXT NOT NULL,
    sources TEXT NOT NULL,
    PRIMARY KEY (scope, topic)
);
CREATE TABLE IF NOT EXISTS snapshots (
    scope TEXT NOT NULL,
    repository TEXT NOT NULL,
    criterion TEXT NOT NULL,
    evidence TEXT NOT NULL,
    PRIMARY KEY (scope, repository, criterion)
);
"""


@contextmanager
def database(path):
    conn = sqlite3.connect(path)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(conn):
    """Serializa os ciclos locais que leem e atualizam o mesmo estado."""
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        yield
