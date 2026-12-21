# Local job: cleanup

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** After the daily pull.

Run `python -I _tools/cleanup.py list` and send the list to the founder. Only after the founder's yes for that list: `python -I _tools/cleanup.py delete --yes-from-founder`. It deletes only inside `studio/`, only reels confirmed live (or dropped), and only when the reel's four text files are kept in `reels/scripts/<film>/`. Once the founder gives a standing yes (recorded in `decisions/LOG.md`), the list is sent for information and the deletion runs.

The limits in `agent/CONTEXT.md` apply.
