# The ledger's columns

Last updated: 21 Dec 2026 · first version · owner: the founder

`ledger.csv` has one row per reel. Each column has one owner. Write with `_tools/ledger.py`, never by hand.

**Who fills it:** M = the making job, P = the daily pull (`ledger.py fill`), R = the reading (agent or Claude locally), A = the agent's verdict jobs, F = the founder, C = the cleanup.

## The reel

| Column | Who | Meaning |
|---|---|---|
| `film` | M | Film number, for example S190 |
| `title` | M | Short title |
| `status` | M, P, C | making, shelf, scheduled, released, confirmed, dropped, refused |
| `kind`, `viewer`, `profile_line`, `test`, `pair`, `story`, `joke`, `joke_style`, `side_character`, `opening`, `look`, `motions`, `camera`, `pace`, `why_now`, `length_s` | M | The tags (`reels/TAGS.md`) |
| `tags_source` | M | `made` (tagged when made), `script` (read later from the script), `judgement` (no script; inferred) |
| `topic_id`, `topic_score` | M | The topic's ID and score (`topics/BANK.md`) |
| `gate1`, `gate2` | M | The two recipe scores, out of 24 |
| `forecast_followers`, `forecast_reason` | M (from the topic) | Expected follows from the reel by day 7, and why |

## Posting

| Column | Who | Meaning |
|---|---|---|
| `release_at` | M | Date and time posted, India time, `YYYY-MM-DD HH:MM` |
| `slot` | M | `noon` or `evening` |
| `instagram_id` | P | Instagram's own ID for the reel |
| `link` | P | The reel's Instagram link |
| `confirmed_on` | P | Date of the first pull that found it live with views above zero |

## Numbers

Each age's numbers come from the first daily pull at least that many hours after posting. The `pull_` column says which pull, so every number can be traced.

| Column | Who | Meaning |
|---|---|---|
| `views_48h`, `skip_48h`, `pull_48h` | P | Views, skip rate (%) and the pull date, at 48 hours |
| `views_7d`, `reach_7d`, `skip_7d`, `watch_avg_s_7d`, `likes_7d`, `comments_7d`, `shares_7d`, `saves_7d`, `pull_7d` | P | At 7 days (168 hours) |
| `views_28d`, `pull_28d` | P | At 28 days (672 hours) |
| `follows`, `profile_visits`, `non_follower_pct`, `men_18_24_pct`, `men_25_34_pct`, `reading_on`, `reading_source` | R | From the latest reading at or after 7 days. Until one exists, the latest earlier reading is shown, so the scoreboard is not empty; `reading_on` tells which. A verdict uses follows only from a reading at or after 7 days (`agent/jobs/verdict.md`). Source: `api`, `agent reading` or `hand reading` |

## The graph

| Column | Who | Meaning |
|---|---|---|
| `hold_hook`, `hold_worry`, `hold_joke`, `hold_answer`, `hold_end` | A | Share still watching (%) at the end of each beat |
| `drop_second`, `drop_beat` | A | The second with the biggest drop, and its beat |
| `graph_weak` | A | `yes` if the reel had under 500 views at 7 days |

## Verdict

| Column | Who | Meaning |
|---|---|---|
| `hit` | A | `yes` if 3 times the usual reel at 48 hours |
| `verdict` | A | `above`, `usual` or `below` the usual reel at 7 days, by views and by follows per 1,000 views, for example `above/below` |
| `verdict_on` | A | Date of the verdict |
| `beliefs` | A | Belief IDs the reel counted for (`+P-05`) or against (`-P-05`) |
| `founder_note` | F | The founder's one line on look and feel |
| `files_deleted_on` | C | Date the reel's video files were deleted |
