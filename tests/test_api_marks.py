from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext

from tests.helpers import run_sql

STUDENT_A = "/api/marks/1"
STUDENT_A_MARKS = "SELECT mark, grade, status FROM marks WHERE student_id = 1"


@pytest.mark.parametrize("mark", [0, 100])
def test_lowest_and_highest_marks_are_accepted(marker_api: APIRequestContext, mark: int) -> None:
    response = marker_api.put(STUDENT_A, data={"mark": mark})

    assert response.status == 200
    assert response.json()["mark"] == mark


@pytest.mark.parametrize("mark", [-1, 101])
def test_marks_out_of_range_are_rejected(
    marker_api: APIRequestContext, database: Path, mark: int
) -> None:
    response = marker_api.put(STUDENT_A, data={"mark": mark})

    assert response.status == 422
    assert run_sql(database, STUDENT_A_MARKS) == []


@pytest.mark.parametrize(
    ("mark", "grade"),
    [
        (39, "G"),
        (40, "E"),
        (44, "E"),
        (45, "D"),
        (49, "D"),
        (50, "C"),
        (54, "C"),
        (55, "C+"),
        (59, "C+"),
        (60, "B"),
        (64, "B"),
        (65, "B+"),
        (69, "B+"),
        (70, "A-"),
        (79, "A-"),
        (80, "A"),
        (89, "A"),
        (90, "A+"),
    ],
)
def test_grade_changes_at_each_cutoff(
    marker_api: APIRequestContext, database: Path, mark: int, grade: str
) -> None:
    response = marker_api.put(STUDENT_A, data={"mark": mark})

    assert response.status == 200
    assert run_sql(database, STUDENT_A_MARKS) == [(mark, grade, "Saved")]


@pytest.mark.parametrize("body", [{"mark": "eighty"}, {"mark": 85.5}, {"mark": None}, {}])
def test_marks_that_are_not_whole_numbers_are_rejected(
    marker_api: APIRequestContext, database: Path, body: dict
) -> None:
    response = marker_api.put(STUDENT_A, data=body)

    assert response.status == 422
    assert run_sql(database, STUDENT_A_MARKS) == []
