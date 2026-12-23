# Local job: making

Last updated: 23 Dec 2026 · step 1 starts with _tools/local_pull.py (batch 13, R53 R55) · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · runs hourly and takes make requests first (round 3 review) · owner: the founder

**When:** each hour from 10:30 to 17:30 while the founder's computer is on, started by the local runner. Never before 10:30 or after 18:00 (founder, 22 Dec 2026).

1. Run `python -I _tools/local_pull.py`. If the hooks are off it stops with "The hooks are off" (exit 3): do not start, say so. It pulls without losing the founder's own uncommitted edits and lists them as "NOT COMMITTED" (tell him in the run's last line). If the pull fails, stop before writing anything for any reel. Write a `failed` event with `_tools/events.py` (no film; what failed and the error), which goes up with the next push that works, so the nightly update says why nothing was made. Try again at the next hourly run. Never run `git clean` in this folder.
2. **Make requests first:** a follow-up or trending make request on the week page, oldest first. Then reels for planned slots with no reel. Then shelf reels, while approved shelf reels are fewer than 4.
3. For each, follow `reels/MAKING.md` exactly.

The limits in `agent/CONTEXT.md` apply.
