# Local job: making

Last updated: 26 Dec 2026 · step 3: room is checked first, so the folder stays under 3 GB (founder) · 24 Dec 2026 · step 2: only requests still open (review 19) · 23 Dec 2026 · the hours rule corrected: only scheduled starts keep 10:30 to 17:30 (founder; review 7, R7-33) · Writes section (U-S1) · step 1 starts with _tools/local_pull.py (batch 13, R53 R55) · swatch requests (case U-V5) · 22 Dec 2026 · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · runs hourly and takes make requests first (round 3 review) · owner: the founder

**When:** each hour from 10:30 to 17:30 while the founder's computer is on, started by the local runner. A scheduled run starts only from 10:30 to 17:30; one started in time may finish after 18:00 (founder, 23 Dec 2026).

1. Run `python -I _tools/local_pull.py`. If the hooks are off it stops with "The hooks are off" (exit 3): do not start, say so. It pulls without losing the founder's own uncommitted edits and lists them as "NOT COMMITTED" (tell him in the run's last line). If the pull fails, stop before writing anything for any reel. Write a `failed` event with `_tools/events.py` (no film; what failed and the error), which goes up with the next push that works, so the nightly update says why nothing was made. Try again at the next hourly run. Never run `git clean` in this folder.
2. **Make requests first:** a follow-up, trending or swatch make request on the week page whose Status is open or waiting, oldest first; never one marked made or lapsed, nor a follow-up `_tools/due.py --today <today>` calls made in time. A swatch request is made as `visuals/TESTS.md` stage 2 says: the fixed 5-second scene, "Kalu reads his salary slip; leaves fall", in the candidate look, and the same scene in the house look, shown side by side for the founder's pick. A swatch is never posted and is not a reel. Then reels for planned slots with no reel. Then shelf reels, while approved shelf reels are fewer than 4.
3. **Room first:** before each new reel run `python -I _tools/space.py check --new <film>`, and before each render `python -I _tools/space.py check`. If it says STOPPED, run the cleanup (`agent/local/cleanup.md` step 1) and check once more; still STOPPED: do not start, say so in the run's last line. At most two reels are in the making at once.
4. For each, follow `reels/MAKING.md` exactly.

The limits in `agent/CONTEXT.md` apply.

## Writes

New files in `reels/scripts/<film>/` (the host never writes there) and new files in `data/events/`, through `_tools/events.py`; the heavy files in `studio/`, which is never on GitHub. Nothing else.
