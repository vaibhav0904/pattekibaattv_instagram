# His year: the yearly checks

Last updated: 23 Dec 2026 · first version: the January checks moved here from `CALENDAR.md`, a rule page the host's hooks hold back (review 9, R9-04) · owner: the agent (the host's daily job, step 4)

A data page, not a rule page (`agent/SYNC.md` section 3). On the first daily run of each January the agent reads the official source for every row of `CALENDAR.md` marked "check" (`python -I _tools/calendar_check.py checks`) and adds one line here per row: the date it found, the source and the day it read it, or "not reached" if it could not open it. Never a date it did not read. `python -I _tools/calendar_check.py checked --year <year>` fails while a row has no line. The rows and their wording stay in `CALENDAR.md`, the founder's.

| Year | Row (its "When") | Date found | Source used | Read on |
|---|---|---|---|---|
