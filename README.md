# Exam Marking Test Automation

UI, API and SQL tests for a small exam marking app that runs on your own computer.

> **Work in progress.** The app is ready. The tests are being added step by step, see the [test plan](docs/TEST_PLAN.md).

All students, marks, accounts and grade cut-offs are invented. This is not an official marking system.

## Who made what

- **The app (`app/`)** was built with help from Claude, an AI assistant, so there is something realistic to test.
- **The tests (`tests/`)** are written by me with help from Claude.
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
