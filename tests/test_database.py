import sqlite3
from contextlib import closing
from pathlib import Path

from playwright.sync_api import Page, expect


def run_sql(database: Path, sql: str) -> list[tuple]:
    """Run a SELECT on the test database and return all the rows."""
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(sql).fetchall()


def save_85_for_student_a(marker_page: Page) -> None:
    marker_page.get_by_label("Mark for Student A", exact=True).fill("85")
    marker_page.get_by_role("button", name="Save mark for Student A").click()
    # Wait for the app to finish saving before the test reads the database.
    expect(marker_page.get_by_role("status")).to_have_text("Saved 85 for Student A.")


def test_saved_mark_is_in_marks_table(marker_page: Page, database: Path) -> None:
    save_85_for_student_a(marker_page)

    rows = run_sql(
        database,
        """
        SELECT marks.mark, marks.grade, marks.status
        FROM marks
        JOIN students ON students.id = marks.student_id
        WHERE students.name = 'Student A'
        """,
    )

    assert rows == [(85, "A", "Saved")]


def test_saving_a_mark_adds_one_history_row(marker_page: Page, database: Path) -> None:
    save_85_for_student_a(marker_page)

    rows = run_sql(
        database,
        """
        SELECT mark_history.action, mark_history.mark, mark_history.username
        FROM mark_history
        JOIN students ON students.id = mark_history.student_id
        WHERE students.name = 'Student A'
        """,
    )

    assert rows == [("Saved", 85, "marker")]
