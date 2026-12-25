from pathlib import Path

from playwright.sync_api import APIRequestContext, Page, expect

from tests.helpers import run_sql


def save_mark_for_student_a(marker_page: Page, mark: str) -> None:
    marker_page.get_by_label("Mark for Student A", exact=True).fill(mark)
    marker_page.get_by_role("button", name="Save mark for Student A").click()
    expect(marker_page.get_by_role("status")).to_have_text(f"Saved {mark} for Student A.")


def marks_row(database: Path, student_id: int) -> list[tuple]:
    return run_sql(database, f"SELECT mark, status FROM marks WHERE student_id = {student_id}")


def test_supervisor_approves_the_saved_mark_not_the_typed_one(
    marker_page: Page, supervisor_page: Page, database: Path
) -> None:
    """The flaw from the first mock-up: the screen showed 11, but 85 was approved."""
    save_mark_for_student_a(marker_page, "85")

    # The marker types 11 but does not save it.
    marker_page.get_by_label("Mark for Student A", exact=True).fill("11")
    row = marker_page.get_by_role("row", name="Student A")
    expect(row.get_by_text("Not saved yet")).to_be_visible()

    # The supervisor sees the saved mark before approving.
    supervisor_page.reload()
    supervisor_page.get_by_role("button", name="Approve 85 for Student A").click()

    expect(supervisor_page.get_by_role("status")).to_have_text("Approved 85 for Student A.")
    assert marks_row(database, student_id=1) == [(85, "Approved")]


def test_approval_is_stopped_if_the_mark_changed(
    marker_page: Page, supervisor_page: Page, database: Path
) -> None:
    save_mark_for_student_a(marker_page, "85")
    supervisor_page.reload()
    approve_85 = supervisor_page.get_by_role("button", name="Approve 85 for Student A")
    expect(approve_85).to_be_visible()

    # The marker saves a new mark while the supervisor still sees 85.
    save_mark_for_student_a(marker_page, "11")
    approve_85.click()

    expect(supervisor_page.get_by_role("alert")).to_contain_text("Not approved.")
    expect(supervisor_page.get_by_role("button", name="Approve 11 for Student A")).to_be_visible()
    assert marks_row(database, student_id=1) == [(11, "Saved")]


def test_approved_mark_cannot_be_changed(marker_api: APIRequestContext, database: Path) -> None:
    # Student C starts every test with an approved mark of 64.
    response = marker_api.put("/api/marks/3", data={"mark": 90})

    assert response.status == 409
    assert marks_row(database, student_id=3) == [(64, "Approved")]


def test_student_without_a_mark_cannot_be_approved(
    supervisor_api: APIRequestContext, database: Path
) -> None:
    # Student D starts every test with no mark.
    response = supervisor_api.post("/api/marks/4/approve", data={"version": 0})

    assert response.status == 409
    assert marks_row(database, student_id=4) == []
