# Data

Last updated: 23 Dec 2026 · old booked reels get rows (import-booked, review 7) · graph_checks.csv · 22 Dec 2026 · the ledger has one writer; `events/` listed

Every number, with where it came from.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `ledger.csv` | One row per reel: tags, forecast, numbers at each age, graph reading, verdict, link | The agent only, from the computer's events (`agent/SYNC.md`) |
| `COLUMNS.md` | What each ledger column means, who fills it, allowed values | Founder |
| `READING_GUIDE.md` | How the twice-weekly reading is done, and the graph reading | Founder |
| `old_booked.csv` | The reels the old system booked in Business Suite before the switch (23 Dec 2026), each with its rating (keep, archived); posts at these times are expected, not alarms; each gets a ledger row from `ledger.py import-booked` (08:00) | Claude, from the old calendar and Business Suite; verdicts by the founder |
| `followers_history.csv` | Instagram followers by date | `_tools/pull_instagram.py` |
| `pulls/<date>/` | The raw daily API pull | `_tools/pull_instagram.py` |
| `readings/<date>.csv` | The Monday and Thursday readings | Agent, or Claude on the founder's computer |
| `graph_checks.csv` | Each comparison of the agent's graph reading with a careful hand reading; says whether graph readings are checked (`_tools/graph_check.py`, REQ-41) | Agent (`agent/jobs/graph.md`, `monthly.md`) |
| `graphs/<film>.csv` | Each reel's retention graph as points | Agent (`agent/jobs/graph.md`) |
| `events/` | One file per action from the computer or the desk, never edited, and `APPLIED.csv` (the format: `agent/SYNC.md` section 4) | Each file its writer; `APPLIED.csv` the agent |

## Read first

Read `COLUMNS.md` before writing to `ledger.csv`. Use `_tools/ledger.py` to write; never edit the CSV by hand.

## Rules for this folder

- Raw pulls and readings are never edited after they are written.
- Every number carries its date and its source.
