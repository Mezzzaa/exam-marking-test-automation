"""The marking rules. The web pages and the API both use these functions."""

import sqlite3
from pathlib import Path

from app.database import connect
from app.grades import grade_for

MARK_RANGE_MESSAGE = "Enter a whole number from 0 to 100."


class MarkingError(Exception):
    """A rule was broken. status_code is the HTTP status the API and pages return."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


SELECT_MARKS = """
    SELECT s.id AS student_id, s.name AS student, m.mark, m.grade,
           COALESCE(m.status, 'Not marked') AS status,
           COALESCE(m.version, 0) AS version,
           m.marked_by, m.approved_by
    FROM students AS s
    LEFT JOIN marks AS m ON m.student_id = s.id
"""


def list_marks(path: Path) -> list[dict]:
    with connect(path) as db:
        return [dict(row) for row in db.execute(SELECT_MARKS + " ORDER BY s.id")]


def get_mark(path: Path, student_id: int) -> dict:
    with connect(path) as db:
        return _find(db, student_id)


def save_mark(path: Path, student_id: int, mark: int, username: str) -> dict:
    """Save a mark, unless it is out of range or already approved."""
    if not 0 <= mark <= 100:
        raise MarkingError(422, MARK_RANGE_MESSAGE)

    grade = grade_for(mark)
    with connect(path) as db:
        # Lock the database so nobody can approve between our check and our save.
        db.execute("BEGIN IMMEDIATE")
        current = _find(db, student_id)
        if current["status"] == "Approved":
            raise MarkingError(409, "This mark is approved and can't be changed.")
        db.execute(
            """
            INSERT INTO marks (student_id, mark, grade, status, version, marked_by)
            VALUES (?, ?, ?, 'Saved', 1, ?)
            ON CONFLICT (student_id) DO UPDATE SET
                mark = excluded.mark,
                grade = excluded.grade,
                version = marks.version + 1,
                marked_by = excluded.marked_by
            """,
            (student_id, mark, grade, username),
        )
        _add_history(db, student_id, "Saved", mark, grade, username)
        return _find(db, student_id)


def approve_mark(path: Path, student_id: int, version: int, username: str) -> dict:
    """Approve the mark the supervisor saw. version says which save that was."""
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        current = _find(db, student_id)
        if current["status"] == "Not marked":
            raise MarkingError(409, "There is no saved mark to approve.")
        if current["status"] == "Approved":
            raise MarkingError(409, "This mark is already approved.")
        if current["version"] != version:
            raise MarkingError(
                409,
                f"Not approved. The mark for {current['student']} was changed to "
                f"{current['mark']} while you were looking. Please check the new mark.",
            )
        db.execute(
            "UPDATE marks SET status = 'Approved', approved_by = ? WHERE student_id = ?",
            (username, student_id),
        )
        _add_history(db, student_id, "Approved", current["mark"], current["grade"], username)
        return _find(db, student_id)


def _find(db: sqlite3.Connection, student_id: int) -> dict:
    row = db.execute(SELECT_MARKS + " WHERE s.id = ?", (student_id,)).fetchone()
    if row is None:
        raise MarkingError(404, "Student not found.")
    return dict(row)


def _add_history(
    db: sqlite3.Connection, student_id: int, action: str, mark: int, grade: str, username: str
) -> None:
    db.execute(
        """
        INSERT INTO mark_history (student_id, action, mark, grade, username)
        VALUES (?, ?, ?, ?, ?)
        """,
        (student_id, action, mark, grade, username),
    )
