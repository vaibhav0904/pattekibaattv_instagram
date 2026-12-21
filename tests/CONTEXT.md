# Tests

Last updated: 21 Dec 2026 · first version

The user stories, their test cases, made-up rehearsal data and test runs.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `STORIES.md` | The user stories, each with "done when" checks | Founder |
| `cases/rehearsal.md` | 37 situations played over five made-up weeks | Founder |
| `cases/unit.md` | Cases for one piece at a time | Founder |
| `fixtures/` | The made-up world (see its `README.md`) | Script and by hand |
| `runs/<date>-<what>.md` | Each test run: what ran, pass or fail, what was fixed | Whoever ran it |
| `check_tests.py` | Checks that stories, cases and data agree |  |
| `run_auto.py` | Runs every [auto] check: the real folder, then a five-week replay in a sandbox copy | |
| `agent_sandbox.py` | Makes a sandbox for one agent test, played to a morning, with the answer keys removed | |

## Read first

Read `STORIES.md`, then the case you are running.

## Rules for this folder

- Tests run in a sandbox copy; the real ledger is never touched.
- Nothing in `fixtures/` may look real.
