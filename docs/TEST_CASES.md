# Test cases

18 test cases, automated as 42 tests, because some run once for each value.

Each test case has manual steps, so anyone can check it by hand, and the name of the automated test that does the same check. Pass or fail is not written here, because it can change on every run. The latest results are on [GitHub Actions](https://github.com/Mezzzaa/exam-marking-test-automation/actions).

## Before you test by hand

- **Start the app:** follow "Run the app" in the [README](../README.md). The data goes back to the start each time the app starts, so restart it to get fresh data.
- **Log in:** use the accounts in the README. To use the marker and the supervisor at the same time, open one of them in an incognito window.
- **API steps:** open <http://127.0.0.1:8000/docs>. Run `POST /api/login`, copy the token, click **Authorize** and paste it. Then use **Try it out** on the request you need.
- **SQL steps:** open `exam_marking.db` with a tool such as DB Browser for SQLite.
- **Student ids:** A is 1, B is 2, C is 3, D is 4 and E is 5. At the start, B has a saved mark of 72, C has an approved mark of 64, and the others have no mark.

## Login and saving a mark

Automated in [test_login.py](../tests/test_login.py) and [test_marks.py](../tests/test_marks.py). UI-04 comes from a bug I found with exploratory testing.

| ID | Test case | Manual steps | Expected result | Automated test |
| --- | --- | --- | --- | --- |
| UI-01 | Marker can log in | 1. Open the login page<br>2. Log in as marker | The "Enter marks" page opens | `test_marker_can_log_in` |
| UI-02 | Wrong password | 1. Open the login page<br>2. Type `marker` and a wrong password<br>3. Click Log in | "Wrong username or password." | `test_wrong_password_shows_error` |
| UI-03 | Save a mark | 1. Log in as marker<br>2. Type 85 for Student A<br>3. Click Save | Saved mark 85, grade A, status Saved | `test_marker_can_save_a_mark` |
| UI-04 | Saving one mark keeps the other typed marks | 1. Log in as marker<br>2. Type 70 for Student D, but don't save<br>3. Type 85 for Student A<br>4. Click Save for Student A | Student A is saved. Student D still shows 70 and "Not saved yet" | `test_saving_one_mark_keeps_other_typed_marks` |

## Database

Automated in [test_database.py](../tests/test_database.py).

| ID | Test case | Manual steps | Expected result | Automated test |
| --- | --- | --- | --- | --- |
| SQL-01 | The saved mark is in the database | 1. Save 85 for Student A on the page<br>2. Run `SELECT mark, grade, status FROM marks WHERE student_id = 1` | 85, A, Saved | `test_saved_mark_is_in_marks_table` |
| SQL-02 | Saving a mark is recorded in the history | 1. Save 85 for Student A on the page<br>2. Run `SELECT action, mark, username FROM mark_history WHERE student_id = 1` | One row: Saved, 85, marker | `test_saving_a_mark_adds_one_history_row` |

## Boundaries

Automated in [test_api_marks.py](../tests/test_api_marks.py). Log in to the API as marker and use `PUT /api/marks/1`.

| ID | Test case | Manual steps | Expected result | Automated test |
| --- | --- | --- | --- | --- |
| API-01 | Lowest and highest marks | 1. Send `{"mark": 0}`<br>2. Send `{"mark": 100}` | 200 both times | `test_lowest_and_highest_marks_are_accepted` |
| API-02 | Marks out of range | 1. Send `{"mark": -1}`<br>2. Send `{"mark": 101}` | 422 both times, and nothing is saved | `test_marks_out_of_range_are_rejected` |
| API-03 | Grade cut-offs | 1. Send the marks on both sides of a cut-off, such as 79 and 80<br>2. Repeat for every cut-off in the README | The correct grade, such as A- for 79 and A for 80 | `test_grade_changes_at_each_cutoff` |
| API-04 | Not a whole number | 1. Send `{"mark": "eighty"}`<br>2. Send `{"mark": 85.5}`<br>3. Send `{"mark": null}`<br>4. Send `{}` | 422 every time, and nothing is saved | `test_marks_that_are_not_whole_numbers_are_rejected` |

## Roles

Automated in [test_roles.py](../tests/test_roles.py).

| ID | Test case | Manual steps | Expected result | Automated test |
| --- | --- | --- | --- | --- |
| ROLE-01 | The API needs a login | 1. Open the API page without clicking Authorize<br>2. Send `GET /api/marks`<br>3. Send `PUT /api/marks/2` with `{"mark": 85}`<br>4. Send `POST /api/marks/2/approve` with `{"version": 1}` | 401 every time, and Student B still has 72, Saved | `test_api_needs_login` |
| ROLE-02 | Supervisor can't save a mark | 1. Log in to the API as supervisor<br>2. Send `PUT /api/marks/2` with `{"mark": 85}` | 403, and Student B still has 72, Saved | `test_supervisor_cannot_save_a_mark` |
| ROLE-03 | Marker can't approve a mark | 1. Log in to the API as marker<br>2. Send `POST /api/marks/2/approve` with `{"version": 1}` | 403, and Student B still has 72, Saved | `test_marker_cannot_approve_a_mark` |
| ROLE-04 | Marker can't open the approval page | 1. Log in as marker<br>2. Open <http://127.0.0.1:8000/approvals> | "Not allowed" | `test_marker_cannot_open_the_approval_page` |

## Approval rules

Automated in [test_approval_rules.py](../tests/test_approval_rules.py). APP-01 comes from the flaw I found in the first mock-up.

| ID | Test case | Manual steps | Expected result | Automated test |
| --- | --- | --- | --- | --- |
| APP-01 | The supervisor approves the saved mark, not the typed one | 1. As marker, save 85 for Student A<br>2. Type 11, but don't save<br>3. As supervisor, open the approval page<br>4. Click "Approve 85 for Student A" | The marker sees "Not saved yet". The database has 85, Approved | `test_supervisor_approves_the_saved_mark_not_the_typed_one` |
| APP-02 | The mark changes before approval | 1. As marker, save 85 for Student A<br>2. As supervisor, open the approval page<br>3. As marker, save 11<br>4. As supervisor, click "Approve 85 for Student A" | "Not approved." The database has 11, Saved | `test_approval_is_stopped_if_the_mark_changed` |
| APP-03 | An approved mark can't be changed | 1. Log in to the API as marker<br>2. Send `PUT /api/marks/3` with `{"mark": 90}` | 409, and Student C still has 64, Approved | `test_approved_mark_cannot_be_changed` |
| APP-04 | A student without a mark can't be approved | 1. Log in to the API as supervisor<br>2. Send `POST /api/marks/4/approve` with `{"version": 0}` | 409, and Student D still has no mark | `test_student_without_a_mark_cannot_be_approved` |
