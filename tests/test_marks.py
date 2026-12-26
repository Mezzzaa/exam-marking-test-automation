from pathlib import Path

from playwright.sync_api import Page, expect

from tests.helpers import run_sql


def test_marker_can_save_a_mark(marker_page: Page) -> None:
    marker_page.get_by_label("Mark for Student A", exact=True).fill("85")
    marker_page.get_by_role("button", name="Save mark for Student A").click()

    expect(marker_page.get_by_role("status")).to_have_text("Saved 85 for Student A.")

    row = marker_page.get_by_role("row", name="Student A")
    expect(row.get_by_role("cell", name="85", exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name="A", exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name="Saved", exact=True)).to_be_visible()


def test_saving_one_mark_keeps_other_typed_marks(marker_page: Page, database: Path) -> None:
    """Bug: saving Student A used to empty the mark typed for Student D."""
    student_d = marker_page.get_by_label("Mark for Student D", exact=True)
    student_d.fill("70")
    marker_page.get_by_label("Mark for Student A", exact=True).fill("85")
    marker_page.get_by_role("button", name="Save mark for Student A").click()
    expect(marker_page.get_by_role("status")).to_have_text("Saved 85 for Student A.")

    expect(student_d).to_have_value("70")
    row = marker_page.get_by_role("row", name="Student D")
    expect(row.get_by_text("Not saved yet")).to_be_visible()
    assert run_sql(database, "SELECT mark FROM marks WHERE student_id = 4") == []
