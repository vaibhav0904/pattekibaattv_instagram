# Local job: cleanup

Last updated: 26 Dec 2026 · what is scheduled goes by itself, the folder stays under 3 GB; the old folder's daily check retired, the folder is deleted (founder) · 24 Dec 2026 · a yes to the list in his chat counts too; how the `deleted` events are pushed (R102; review 21) · 23 Dec 2026 · a standing yes never deletes the leftovers of a reel not yet live (review 9, R9-07) · step 1: the leftovers in `studio/work/` and `studio/making/` of a reel on the shelf are listed too (review 8, R8-03) · the hours rule corrected: only scheduled starts keep 10:30 to 17:30 (founder; review 7, R7-33) · step 5: the old folder's change check (case R71) · Writes section (U-S1) · a `listed` event for the ping · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · the list is approved at the desk and each deletion is an event (round 3 review) · owner: the founder

**When:** at each run of the local runner (10:30, 14:30 and 17:30) the script part runs by itself; this whole page at 17:30 each day while the computer is on (`agent/SYNC.md`), and right after a posting run (`agent/local/posting.md` step 8). A scheduled run starts only from 10:30 to 17:30; one started in time may finish after 18:00 (founder, 23 Dec 2026).

**The rule (founder, 26 Dec 2026: "Delete whichever is scheduled, only keep the links of the files"; the folder stays under 3 GB):**

| Moment | What goes | What stays |
|---|---|---|
| The final video is made | the render's bundle (`reels/MAKING.md` step 6) | everything else |
| Scheduled on Instagram and read back | its `studio/making/` and `studio/work/` folders and its ComfyUI pictures | `studio/shelf/<film>/`: the upload video and the cover, about 10 MB |
| Seen live, with its link in the ledger | the shelf folder too | the link, and the text files in `reels/scripts/<film>/` |

His standing yes for this is row SG2 of `agent/STANDING.csv`, read by `_tools/cleanup.py`; he gave it in chat, so nothing is typed at the desk. A later NO at the desk stops it. A reel deleted this way is not re-cut: a change after scheduling means making it again from its text files.

1. Pull. Run `python -I _tools/cleanup.py delete`. It deletes only inside `studio/`, only what the table names, only when the reel's text files are in `reels/scripts/<film>/`, and only when the shelf video is the very cut that was scheduled.
2. **What it never takes by itself:** the working files of a finished reel that is not scheduled (WAIT lines). Run `python -I _tools/cleanup.py list --record` and put that list on the desk (`agent/local/approval.md`); `--record` writes a `listed` event so the host's ping can name it. They go only with a `list_yes` event from the desk (`desk.py`) or his chat (`answer.py`) for that dated list. A yes given after 18:00 waits for the next run, which deletes only the folders he said yes to that are still listed.
3. `python -I _tools/cleanup.py shelf`: a COPY line (the same bytes as a shelf `upload.mp4` elsewhere in `studio/`) goes in the desk note.
4. For each folder deleted, `cleanup.py` writes a `deleted` event but does not push: commit only the new `data/events/*_deleted_*.json` files, also those the runner's earlier runs left, and push them (the working files' event says `leftover`; the host fills `files_deleted_on` only from the reel's own deletion).
5. **The size:** `python -I _tools/space.py size`. Above 2.5 GB no new reel or render starts, and the runner tells him once a day.

The limits in `agent/CONTEXT.md` apply.

## Writes

New files in `data/events/` (`listed`, `deleted`); inside `studio/` it deletes only what the table or his yes to a list names. Nothing else.
