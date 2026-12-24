# Reports

Last updated: 23 Dec 2026 · `PLAIN.md`, how every message is written · 22 Dec 2026 · messages go through the one outbox, `_tools/outbox.py` · first version

Every update sent to the founder, and every change notice.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `FORMATS.md` | The formats: morning reel email, nightly update, weekly summary, change notice | Founder |
| `PLAIN.md` | How every message to the founder is written: stands alone, plain words, what he must do | Founder |
| `CHANGES.md` | One line per change notice, newest first (written by `_tools/outbox.py notice`) | Agent |
| `outbox.csv` | Every message for the founder, one row each: notices, pings, alarms, replies, updates, summaries (`_tools/outbox.py`) | Agent |
| `sent.csv` | Which outbox rows the host's chat link has sent, and when | Host |
| `costs.csv` | Money spent, one row per job run (when, job, usd); any spend needs the founder's yes first (`decisions/PRD.md` REQ-109) | Host |
| `ALARMS.csv` | Each alarm: since when, last sent, open or fixed (`_tools/alarms.py`) | Agent |
| `alarm_checks.log` | One line per hourly alarm check; the outside watcher reads it | Agent |
| `daily/<date>.md` | Each nightly update | Agent |
| `weekly/<year>-W<nn>.md` | Each weekly summary | Agent |

## Read first

Read the latest file in `daily/` or `weekly/`, or `CHANGES.md`.

## Rules for this folder

- A report that was sent is never edited. A correction is a new line.
