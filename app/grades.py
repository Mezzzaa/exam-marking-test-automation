"""Practice grade cut-offs, invented for this project. They are not official rules."""

# (lowest mark for the grade, grade), highest first
GRADE_CUTOFFS = [
    (90, "A+"),
    (80, "A"),
    (70, "A-"),
    (65, "B+"),
    (60, "B"),
    (55, "C+"),
    (50, "C"),
    (45, "D"),
    (40, "E"),
    (0, "G"),
]


def grade_for(mark: int) -> str:
    """Return the grade for a mark from 0 to 100."""
    for lowest_mark, grade in GRADE_CUTOFFS:
        if mark >= lowest_mark:
            return grade
    raise ValueError(f"No grade for mark {mark}")
