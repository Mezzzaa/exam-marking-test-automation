from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext, Page, expect

from tests.helpers import run_sql

# Student B starts every test with a saved mark of 72, not approved yet.
STUDENT_B = "/api/marks/2"
STUDENT_B_MARKS = "SELECT mark, status FROM marks WHERE student_id = 2"


@pytest.mark.parametrize(
    ("method", "url", "body"),
    [
        ("GET", "/api/marks", None),
        ("PUT", STUDENT_B, {"mark": 85}),
        ("POST", f"{STUDENT_B}/approve", {"version": 1}),
    ],
    ids=["read", "save", "approve"],
)
def test_api_needs_login(
    anonymous_api: APIRequestContext, database: Path, method: str, url: str, body: dict | None
) -> None:
    response = anonymous_api.fetch(url, method=method, data=body)

    assert response.status == 401
    assert run_sql(database, STUDENT_B_MARKS) == [(72, "Saved")]


def test_supervisor_cannot_save_a_mark(supervisor_api: APIRequestContext, database: Path) -> None:
    response = supervisor_api.put(STUDENT_B, data={"mark": 85})

    assert response.status == 403
    assert run_sql(database, STUDENT_B_MARKS) == [(72, "Saved")]


def test_marker_cannot_approve_a_mark(marker_api: APIRequestContext, database: Path) -> None:
    response = marker_api.post(f"{STUDENT_B}/approve", data={"version": 1})

    assert response.status == 403
    assert run_sql(database, STUDENT_B_MARKS) == [(72, "Saved")]


def test_marker_cannot_open_the_approval_page(marker_page: Page) -> None:
    marker_page.goto("/approvals")

    expect(marker_page.get_by_role("heading", name="Not allowed")).to_be_visible()
    expect(marker_page.get_by_role("button", name="Approve")).to_have_count(0)
