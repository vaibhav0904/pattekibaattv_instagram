# The reading

Last updated: 24 Dec 2026 · the graph switch, off; profile visits no longer read (founder, 24 Dec) · 23 Dec 2026 · the graph file's header named, `second,pct_watching` (ag2, U-F2) · `graph_checks.csv` made by its first run (review 9, R9-11) · is it checked: `graph_check.py` · 22 Dec 2026 · no browser on the host: insights are read on the computer (founder, 22 Dec) · the hand reading writes its files only; the host fills the ledger

The API does not give some numbers. They are read from each reel's insights, on Monday and Thursday at 10 AM.

**Who reads:** Claude on the founder's computer, in the founder's logged-in browser, Monday and Thursday at 10:30 (`agent/local/hand-reading.md`). The host has no browser and never reads insights (founder, 22 Dec 2026); it only applies the files (`agent/jobs/readings.md`).

## What is read, for every reel posted in the last 28 days

| Number | Where in the insights |
|---|---|
| Follows from the reel | Reel insights: "Follows" |
| Share of viewers who do not follow | Reel insights: "Views" split by followers and non-followers |
| Age and gender | Reel insights: "Audience" |
| The retention graph | Reel insights: the watch graph (off: see "The graph switch") |

## The graph switch

**Graph reading: off** (founder, 24 Dec 2026)

Instagram's web insights page does not show the watch graph (looked for on 52 reels, 24 Dec 2026), nor does Business Suite's reel page (read top to bottom on one reel). While the line above says off:

- the reading writes no file in `data/graphs/`, and no job reports a graph as missing;
- the graph job does not run (`_tools/gate.py` stops it), and the graph columns of the ledger stay blank;
- the verdict has no graph line, the weekly review no beat table or beat guess, the monthly page no graph re-check;
- nobody works a graph out from the average watch time or the skip rate.

Skip rate and average watch time still come from the daily pull. To turn it on again, once a page shows the graph: change the line to "Graph reading: on" and name the page, by a pull request. The sandbox builders set it to on in their copies, so the graph cases still run.

**Profile visits are not read** (founder, 24 Dec 2026). The page's "Profile activity" was the same number as "Follows" on all 52 reels, so it cannot be trusted as a count of visits. The ledger's `profile_visits` column stays blank.

## How it is written

- One file per reading: `data/readings/<date>.csv`, with the same columns as the old readings plus `non_follower_pct`.
- The graph (only while the switch is on): points every second, as the share still watching, into `data/graphs/<film>.csv`, with the header `second,pct_watching` (a whole second, then the share as a number such as `61.5`; second 0 is 100), from second 0 to the reel's last second. The picture itself is not kept.
- Push the two files and stop. The host's next run (`ledger.py fill`) copies the reading into the ledger; the computer never writes the ledger (`agent/SYNC.md`).

## Reading the graph against the beats

Only while the graph switch is on.

Done at 7 days, for every reel (`agent/jobs/graph.md`).

1. Record the graph as points: second, share still watching.
2. Join them to the reel's `reels/scripts/<film>/beats.csv`.
3. For each beat: the share watching at its start and end, and the loss across it.
4. Name the biggest single drop: the second, the beat, the line and the shot.
5. Write it in plain words in the verdict: "lost 31% in the hook, held through the worry, lost 9% at the joke, 38% watched to the end".

**Is it checked?** `python -I _tools/graph_check.py status`: "checked" only when the last 3 comparisons in `data/graph_checks.csv` (made by its first run) all matched within 3 points. Each month one reel is read by hand and by the agent and the pair is added (`agent/jobs/monthly.md`); a difference over 3 points raises an alarm and the reading is unchecked until three new pairs match.

**Check before trusting:** the agent's reading of a picture is good to about one second and a few percent. It is checked against a careful reading on three reels before it is used for beliefs. A reading from under 500 views is marked weak.
