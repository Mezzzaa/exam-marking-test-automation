# Test cases

17 test cases, automated as 41 tests, because some run once for each value. They are grouped by the order they were built, one pull request per step.

## Step 1: First UI tests

| ID | Test | Expected |
| --- | --- | --- |
| UI-01 | Log in as marker | The "Enter marks" page opens |
| UI-02 | Log in with a wrong password | "Wrong username or password." |
| UI-03 | Save 85 for Student A | Saved mark 85, grade A, status Saved |

## Step 2: First SQL checks

| ID | Test | Expected |
| --- | --- | --- |
| SQL-01 | Save 85 on the page, then read the `marks` table | 85, A, Saved |
| SQL-02 | Save 85, then read the `mark_history` table | One new "Saved" row with 85 and `marker` |

## Step 3: Boundaries with the API

| ID | Test | Expected |
| --- | --- | --- |
| API-01 | Save 0 and 100 | 200 |
| API-02 | Save -1 and 101 | 422, and the database is unchanged |
| API-03 | Save the marks on both sides of each grade cut-off, such as 79 and 80 | The correct grade |
| API-04 | Save text, a decimal or nothing | 422 |

## Step 4: Roles

| ID | Test | Expected |
| --- | --- | --- |
| ROLE-01 | Call the API without logging in | 401 |
| ROLE-02 | Supervisor tries to save a mark | 403 |
| ROLE-03 | Marker tries to approve a mark | 403 |
| ROLE-04 | Marker opens the approval page | "Not allowed" |

## Step 5: The approval rules

| ID | Test | Expected |
| --- | --- | --- |
| APP-01 | Save 85, type 11 without saving, then approve as supervisor | The marker sees "Not saved yet". The supervisor sees 85. The database has 85, Approved |
| APP-02 | Supervisor opens the page, marker saves 11, then supervisor approves 85 | Approval is stopped, and the database has 11, Saved |
| APP-03 | Change an approved mark with the API | 409, and the database is unchanged |
| APP-04 | Approve a student with no mark, using the API | 409 |

APP-01 is the flaw I found in the first mock-up.

## Step 6: Run on GitHub

Add GitHub Actions so Ruff and all the tests run on every push, then add screenshots and a badge to the README.

## To explore by hand

- Type marks for two students, then save only one. What happens to the other typed mark? Is that good for the marker?
