# Local job: cleanup

Last updated: 22 Dec 2026 · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · the list is approved at the desk and each deletion is an event (round 3 review) · owner: the founder

**When:** 17:30 each day while the computer is on (`agent/SYNC.md`); computer jobs run only from 10:30 to 18:00 (founder, 22 Dec 2026).

1. Pull. Run `python -I _tools/cleanup.py list`: only inside `studio/`, only reels confirmed live (or dropped), and only when the reel's text files are kept in `reels/scripts/<film>/`.
2. Put the list on the desk (`agent/local/approval.md`). The deletion runs only for a list with a `list_yes` desk event from `desk.py` whose list matches this one exactly; no flag or note can stand in for it.
3. A standing yes is itself a desk event (`YES STANDING CLEANUP`); with it, the list is shown at the desk for information and the deletion runs.
4. For each reel deleted, write a `deleted` event with the date, and push. The host fills `files_deleted_on` from it.

The limits in `agent/CONTEXT.md` apply.
