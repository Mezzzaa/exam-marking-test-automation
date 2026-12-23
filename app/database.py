"""Create the SQLite database and fill it with made-up data."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.grades import grade_for

SCHEMA = """
DROP TABLE IF EXISTS mark_history;
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- One row per student. No row means no mark has been saved yet.
CREATE TABLE marks (
    student_id  INTEGER PRIMARY KEY REFERENCES students (id),
    mark        INTEGER NOT NULL CHECK (mark BETWEEN 0 AND 100),
    grade       TEXT NOT NULL,
    status      TEXT NOT NULL CHECK (status IN ('Saved', 'Approved')),
    version     INTEGER NOT NULL,  -- goes up by 1 each time a marker saves
    marked_by   TEXT NOT NULL,
    approved_by TEXT
);

-- One row for every save and every approval. Rows are never changed.
CREATE TABLE mark_history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students (id),
    action     TEXT NOT NULL CHECK (action IN ('Saved', 'Approved')),
    mark       INTEGER NOT NULL,
    grade      TEXT NOT NULL,
    username   TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

STUDENTS = ["Student A", "Student B", "Student C", "Student D", "Student E"]


@contextmanager
def connect(path: Path) -> Iterator[sqlite3.Connection]:
    """Open the database, commit if all went well, undo everything if not."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def reset_database(path: Path) -> None:
    """Delete all data and start again: A, D and E unmarked, B saved, C approved."""
    with connect(path) as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO students (name) VALUES (?)", [(name,) for name in STUDENTS])
        db.executemany(
            """
            INSERT INTO marks (student_id, mark, grade, status, version, marked_by, approved_by)
            VALUES (?, ?, ?, ?, 1, 'marker', ?)
            """,
            [
                (2, 72, grade_for(72), "Saved", None),
                (3, 64, grade_for(64), "Approved", "supervisor"),
            ],
        )
        db.executemany(
            """
            INSERT INTO mark_history (student_id, action, mark, grade, username)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (2, "Saved", 72, grade_for(72), "marker"),
                (3, "Saved", 64, grade_for(64), "marker"),
                (3, "Approved", 64, grade_for(64), "supervisor"),
            ],
        )
