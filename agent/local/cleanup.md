# Local job: cleanup

Last updated: 23 Dec 2026 · a standing yes never deletes the leftovers of a reel not yet live (review 9, R9-07) · step 1: the leftovers in `studio/work/` and `studio/making/` of a reel on the shelf are listed too (review 8, R8-03) · the hours rule corrected: only scheduled starts keep 10:30 to 17:30 (founder; review 7, R7-33) · step 5: the old folder's change check (case R71) · Writes section (U-S1) · a `listed` event for the ping · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · the list is approved at the desk and each deletion is an event (round 3 review) · owner: the founder

**When:** 17:30 each day while the computer is on (`agent/SYNC.md`); started by the local runner. A scheduled run starts only from 10:30 to 17:30; one started in time may finish after 18:00 (founder, 23 Dec 2026).

1. Pull. Run `python -I _tools/cleanup.py list --record`: only inside `studio/`, only reels confirmed live (or dropped), and the leftovers of a reel already on the shelf (its `studio/work/<film>/` and `studio/making/<film>/`, `reels/MAKING.md` "The studio's folders"; its shelf folder stays until it is live), and only when the reel's text files are kept in `reels/scripts/<film>/`. Then `python -I _tools/cleanup.py shelf`: a COPY line (the same bytes as a shelf `upload.mp4` elsewhere in `studio/`) goes in the desk note with the list.
2. Put the list on the desk (`agent/local/approval.md`). `--record` also writes a `listed` event for a list with no yes yet, pushed with the next push, so the host's ping can name it (the host cannot see `studio/`). The deletion runs only for a list with a `list_yes` desk event from `desk.py` whose list matches this one exactly; no flag or note can stand in for it. **When it runs:** a yes given at the desk before 18:00 starts the deletion at once (`python -I _tools/cleanup.py delete`, then step 4); a yes given later (for example at the 20:00 desk) waits for the next 17:30 run. By then the list has usually grown, so that run deletes only the folders he said yes to that are still listed, and the new ones wait on that day's list for a fresh yes (`cleanup.py` does this; the desk shows the list and keeps its folders in the yes).
3. A standing yes is itself a desk event (`YES STANDING CLEANUP`); with it, the list is shown at the desk for information and the deletion runs. **It never covers a leftover of a reel not yet live** (its `studio/work/` full-size renders and `studio/making/`): those go only with his yes to that day's dated list, until he decides whether a master is kept until a reel is live (review 9, R9-07). Once the reel is confirmed live its folders are ordinary lines.
4. For each reel deleted, write a `deleted` event with the date, and push (`cleanup.py delete` writes it; a leftover's says `leftover`). The host fills `files_deleted_on` from it.
5. **The old reel folder:** run `python -I _tools/old_folder.py check --folder "C:\Users\vaibh\OneDrive\Documents\CODING\OtherLLMS\YouTube Channel" --snapshot studio/old_folder_snapshot.csv`. It only reads names and change times there, never writes. A change becomes one `old_folder` event, pushed with the next push, and the host's nightly update reports it.

The limits in `agent/CONTEXT.md` apply.

## Writes

New files in `data/events/` (`listed`, `deleted`); inside `studio/` it deletes only a list the founder said yes to. Nothing else.
