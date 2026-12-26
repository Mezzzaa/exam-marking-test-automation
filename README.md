# Exam Marking Test Automation

[![Tests](https://github.com/Mezzzaa/exam-marking-test-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/Mezzzaa/exam-marking-test-automation/actions/workflows/tests.yml)

UI, API and SQL tests for a small exam marking app that runs on your own computer.

The tests check the same rule in up to three places: the web page, the API and the database. A page can show one mark while the database holds another, so the page alone is not enough.

| Marker | Supervisor |
| --- | --- |
| ![Marker page: 85 is saved, 11 is typed and marked "Not saved yet"](docs/images/marker-page.png) | ![Approval page: the button says "Approve 85 for Student A"](docs/images/approval-page.png) |

All students, marks, accounts and grade cut-offs are invented. This is not an official marking system.

## Who made what

- **The app (`app/`)** was built with help from Claude, an AI assistant, so there is something realistic to test.
- **The tests (`tests/`)** were built with AI assistance (Claude). I ran, checked and merged each step.
- **The approval rules** come from a flaw I found in the first mock-up: the screen showed 11, but the database still had 85, and 85 was approved.

## Run the app

You need [uv](https://docs.astral.sh/uv/).

1. Copy `.env.example` to `.env`.
2. Run:

   ```bash
   uv run python -m app
   ```

3. Open <http://127.0.0.1:8000>.

| Username | Password | Can do |
| --- | --- | --- |
| `marker` | `marker-demo-pass` | Enter and change marks |
| `supervisor` | `supervisor-demo-pass` | Approve marks |

The data goes back to the start each time the app starts. The API page is at <http://127.0.0.1:8000/docs>.

## Run the tests

You don't need to start the app first. The tests start it on a free port with their own database, and reset the data before every test.

```bash
uv run playwright install chromium
uv run pytest
```

To watch the browser: `uv run pytest --headed --slowmo 500`

| File | What it checks |
| --- | --- |
| `tests/test_login.py` | Login and a wrong password |
| `tests/test_marks.py` | Saving a mark, and keeping other typed marks |
| `tests/test_database.py` | The saved mark and its history, with SQL |
| `tests/test_api_marks.py` | Mark limits and every grade cut-off, with the API |
| `tests/test_roles.py` | What each role is not allowed to do |
| `tests/test_approval_rules.py` | The approval rules, with two users logged in at once |

The [test cases](docs/TEST_CASES.md) list every check with its expected result. Ruff and all the tests run on GitHub Actions for every pull request.

## The rules

1. A mark is a whole number from 0 to 100.
2. Only a marker can save marks. Only a supervisor can approve them.
3. The supervisor sees the saved mark and can't type in it. The button says what it approves, for example "Approve 85 for Student A".
4. A mark that is typed but not saved shows "Not saved yet".
5. If the marker saves a new mark while the supervisor's page is open, the approval is stopped and the supervisor is asked to check the new mark.
6. An approved mark can't be changed.
7. Every save and every approval is recorded in the `mark_history` table.

| Grade | A+ | A | A- | B+ | B | C+ | C | D | E | G |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| From mark | 90 | 80 | 70 | 65 | 60 | 55 | 50 | 45 | 40 | 0 |
