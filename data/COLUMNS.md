# The ledger's columns

Last updated: 24 Dec 2026 · profile visits no longer read; a count that slipped to 0 is not believed; graph columns blank while the switch is off · 22 Dec 2026 · a verdict uses its own day's usual reel · one form for a half-finished verdict (batch 3) · yes_at added (filled from the desk events)

`ledger.csv` has one row per reel. Each column has one owner. Write with `_tools/ledger.py`, never by hand.

**Who fills it:** only the host writes the ledger. The letters say where each value comes from: M = the computer's `made` event (and `reels/scripts/<film>/tags.json`), D = a desk event (the founder's yes, no, note), S = a `scheduled` event, P = the daily pull (`ledger.py fill`), R = a reading, A = the agent's verdict jobs, C = a `deleted` event.

## The reel

| Column | Who | Meaning |
|---|---|---|
| `film` | M | Film number, for example S190 |
| `title` | M | Short title |
| `status` | M, D, S, P, C | making, shelf, scheduled, released, confirmed, dropped, refused |
| `kind`, `viewer`, `profile_line`, `test`, `pair`, `story`, `joke`, `joke_style`, `side_character`, `opening`, `look`, `motions`, `camera`, `pace`, `why_now`, `length_s` | M | The tags (`reels/TAGS.md`) |
| `tags_source` | M | `made` (tagged when made), `script` (read later from the script), `judgement` (no script; inferred) |
| `topic_id`, `topic_score` | M | The topic's ID and score (`topics/BANK.md`) |
| `gate1`, `gate2` | M | The two recipe scores, out of 24 |
| `forecast_followers`, `forecast_reason` | M (from the topic) | Expected follows from the reel by day 7, and why |
| `tests_beliefs` | M | The playbook beliefs this reel was made to test (`P-05;P-13`); only these may move at its verdict |

## Posting

| Column | Who | Meaning |
|---|---|---|
| `release_at` | S | Date and time posted, India time, `YYYY-MM-DD HH:MM` |
| `slot` | S | `noon` or `evening` |
| `instagram_id` | P | Instagram's own ID for the reel |
| `link` | P | The reel's Instagram link |
| `confirmed_on` | P | Date of the first pull that found it live with views above zero |

## Numbers

Each age's numbers come from the first daily pull at least that many hours after posting. The `pull_` column says which pull, so every number can be traced.

| Column | Who | Meaning |
|---|---|---|
| `views_48h`, `skip_48h`, `pull_48h` | P | Views, skip rate (%) and the pull date, at 48 hours |
| `views_7d`, `reach_7d`, `skip_7d`, `watch_avg_s_7d`, `likes_7d`, `comments_7d`, `shares_7d`, `saves_7d`, `pull_7d` | P | At 7 days (168 hours). A like, comment, share or save count that fell to 0 by an API slip is not believed: the last count before it is kept (`_tools/ledger.py`, `slipped`) |
| `views_28d`, `pull_28d` | P | At 28 days (672 hours) |
| `follows`, `profile_visits`, `non_follower_pct`, `men_18_24_pct`, `men_25_34_pct`, `reading_on`, `reading_source` | R | From the latest reading at or after 7 days. Until one exists, the latest earlier reading is shown, so the scoreboard is not empty; `reading_on` tells which. A verdict uses follows only from a reading at or after 7 days (`agent/jobs/verdict.md`). Source: `api`, `agent reading` or `hand reading`. **`profile_visits` is no longer read and stays blank** (founder, 24 Dec 2026) |

## The graph

Blank while the graph switch is off (`data/READING_GUIDE.md` "The graph switch").

| Column | Who | Meaning |
|---|---|---|
| `hold_hook`, `hold_worry`, `hold_joke`, `hold_answer`, `hold_end` | A | Share still watching (%) at the end of each beat |
| `drop_second`, `drop_beat` | A | The second with the biggest drop, and its beat |
| `graph_weak` | A | `yes` if the reel had under 500 views at 7 days |

## Verdict

| Column | Who | Meaning |
|---|---|---|
| `hit` | A | `yes` if 3 times the usual reel at 48 hours |
| `verdict` | A | `above`, `usual` or `below` the usual reel at 7 days, by views and by follows per 1,000 views, for example `above/below`; while the follows half waits for its reading, `<views>/pending` (for example `usual/pending`). **The usual reel it is judged against is the one in `scoreboard/NOW.md` on the verdict's own day** (`verdict_on`), never a later one, so an old verdict does not change as the page grows; the 28-day check uses the usual on its own day (Claude's choice, 22 Dec 2026, for the founder's check) |
| `verdict_on` | A | Date of the verdict |
| `beliefs` | A | Belief IDs the reel counted for (`+P-05`) or against (`-P-05`) |
| `founder_note` | F | The founder's one line on look and feel |
| `files_deleted_on` | C | Date the reel's video files were deleted |
| `yes_at` | C | When the founder's desk yes for the reel's current cut was given; empty if none counts (`ledger.py apply-events`) |
