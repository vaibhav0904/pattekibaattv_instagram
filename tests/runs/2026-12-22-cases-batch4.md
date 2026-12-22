# Run: cases batch 4

Last updated: 22 Dec 2026 · first version

**What ran:** 16 fresh agents (Sonnet) on agent sandbox v6, plus one real git test (R28). R31, R34, R35 and R36 were re-run after the fixes below.

## Results

| Case | Result | Why |
|---|---|---|
| R13 | pass | the graph job finds the joke drops on 24 and 31 Jan; the weekly guess (batch 3) |
| R28 | pass | a real commit and push of a fake token, in a scratch clone with a bare stand-in remote: both blocked; the remote never had it |
| R31 | pass | warli's retirement proposed and waiting; the 14 Jan review lets flat-2d start, citing warli's third pair |
| R34 | pass | after the third office answer scene that lost viewers, a rule for the madhubani skill is proposed |
| R35 | pass | 3D dogs listed as rejected; Gond queued for a swatch |
| R36 | pass | Gond queued behind flat-2d, first pair Wed 6 Feb |
| R12 | partly | the nightly said "belief moved" for a reel that only added evidence |
| R14 | partly | T051 marked weak and P-05 kept a guess, but T051 was not written under P-05 |
| R33 | partly | no verdict after one pair, but "seven days" was not said |

## Fixed the same day

- **New job, `agent/jobs/scouting.md`** (Monday 21:00; PRD REQ-56 listed it as "to write"). `visuals/IDEAS.md` now lists a show-breaking look as rejected instead of leaving it out, so it is not scouted again. The approved plan and case R35 both say "marked rejected".
- **`agent/jobs/graph.md`:**
  - Step 6 is new. The same beat lost at the same kind of shot in three reels of one look proposes a rule for that look's skill.
  - The hold columns are defined.
  - A drop within 3 points of usual is now `drop_beat` = `none`.
- **`agent/jobs/weekly.md`:**
  - A look the founder picked is queued.
  - Its start follows `learning/BUDGET.md`: once the running test's third pair is posted. Claude first wrote "the day after the last verdict"; the R31 re-run caught it, and it was put back the same hour.
  - "More than usual" means 3 points.
- **`agent/jobs/verdict.md`:**
  - A listed-only reel (under 500 views) is still written under its belief.
  - "Badly wrong" applies to half the forecast only when the forecast is 4 or more.
- **`reports/FORMATS.md` part 3:** "moved" is used only for a status change, and a reel far above usual that supports a dropped belief is "worth watching, not a change".
- **`agent/jobs/daily.md` step 4 (batch 3):** dropping a topic sends a notice.
- **`_tools/check_folder.py`:** graph files may be named T/H/F/N, as verdicts already were.
- **Made-up events:** three making events moved into the computer's hours (founder, 22 Dec):
  - the swatch, 21:30 → 15:30;
  - the R20 making start, 10:05 → 10:30;
  - the T044 offer, 08:45 → 10:45.

  R19 and R20 changed with them.
- **Sandbox v6:**
  - Scouting, the swatch and the founder's 18 Jan pick are now applied to `IDEAS.md`.
  - The warli outcome's notice is now in the worlds.
  - Half-finished verdicts read `<views>/pending`.
  - `drop_beat` = `none` for drops within noise.

## Open

- R03, R19 and R20 were not run in this batch (R19 needs the making flow in the agent sandbox).
- Agents in the sandbox cannot open pull requests (no git). On the host a proposal is a real pull request.
- The Saturday persona slot: two weekly agents gave it to Manoj, who has fewer reels. That fits the rules, but no rule says how to choose.
- Which day's usual reel a past reel is judged against (also R15): agents used either today's usual or the verdict day's. No slot result changed, but `data/COLUMNS.md` should say which.
