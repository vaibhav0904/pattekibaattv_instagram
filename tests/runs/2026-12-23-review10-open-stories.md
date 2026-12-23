# Review 10: the open stories, round 4

Last updated: 23 Dec 2026 · first version

Independent reviewer, read only. Nothing in the project was edited except this page. Scope:
1. Round 3's MUSTs (R9-01 to R9-04) and R9-05 to R9-15, checked against the code and data at HEAD 6c729e3, not the fix notes. The attacks were tried on a scratch copy.
2. Every story whose trace status is not "passed".
3. Spot checks that these fixes did not weaken passed stories.

All runs went into `C:/Users/vaibh/AppData/Local/Temp/claude/s/286799173359/scratchpad/rev10/`.
- **The scratch copy.** `git archive HEAD` into `rev10/repo`, made a fresh git repo. The attack world `rev10/atk` is that copy with a bare remote, `core.hooksPath _tools/hooks` and `pkb.machine host`.
- **Run from the project.** `run_units.py` and `run_auto.py` need the project's git history, so they ran from the project with their output in scratch. `git status` was clean before and after.
- **Read only, on the real folder.** `rule_pages.py --audit --ref origin/phase-a-desk-outbox-cases`, `bank.py check`, `outbox.py changes-check`, `check_folder.py --paths`, `week_page.py compare`.

## Runs

| Runner | Result |
|---|---|
| `run_units.py` | 43 of 44. U-A1 fails on the real `NOW.md` (R9-13, live) |
| `run_auto.py` | 28 of 28 |
| `run_posting.py` | 58 of 58 |
| `run_desk.py` | 45 of 45 |
| `run_safety.py` | 92 of 92 (U-L1 8, R89 6, R92 19, R93 10, R96 14, U-O14 6, U-O8 10, U-B2 7, R09 6, R81 6) |
| `run_messages.py` | 16 of 16 |
| `harness/selftest.py` | 39 of 39 |
| `check_tests.py`, `check_sync.py`, `check_folder.py` (and `--paths`) | pass |

## Counts

- **Open stories: 48.**
  - Failing: A1.
  - Blocked: F2.
  - Stale: S12 (R92, see R10-05).
  - Not run: O9, O11, O12, Z8.
  - Partly: the other 41.
  - Z4 is now passed (R86 can fail).
- **Round-3 MUSTs (4):** fixed 3 (R9-02, R9-03, R9-04). Partly 1: R9-01. The hooks miss an event file whose name git quotes (R10-01).
- **Round-3 SHOULDs and NITs (11):**
  - Fixed: R9-06, R9-07, R9-08, R9-09, R9-11.
  - Partly: R9-05 (a "no" still counts as a yes, R10-04) and R9-12 (R7-05 not enforced).
  - Not fixed: R9-10 (R92 stale again, R10-05), R9-13 (live), R9-14 and R9-15.
- **New findings: 9.** 2 MUST, 4 SHOULD, 3 NIT.

---

## Earlier findings: are they really fixed?

| ID | Verdict | What I found |
|---|---|---|
| R9-01 | **partly** | Done: through the host's hooks I tried three attacks, and pre-commit refused each.<br>- Deleting `..._computer_yes_S195_KYJZ.json`.<br>- Editing `..._computer_made_S193_JKER.json`.<br>- Adding a yes forged as `machine: computer, by: chat`.<br>R89 and R102 cover these.<br>Not done: an event file with one non-ASCII letter in its name gets through pre-commit and pre-push, and the state counts it (R10-01). |
| R9-02 | fixed | `posting_due` reads `posting.py plan`, and the runner never starts `posting.md`. It leaves a desk note and a mail item instead. R93 passes 10 of 10. |
| R9-03 | fixed | `weekly.md` step 2 and Writes name `viewer/GROUP_REELS.md` and say never to write `TEST_GROUPS.md`. R09 has 6 [auto] lines. The agent lines are still not re-run. |
| R9-04 | fixed | `topics/CALENDAR_CHECKS.md` is a data page, named in `daily.md` step 4, Writes and SYNC. `check_sync.py` fails when a host job's Writes names a rule page. R81 runs through the hooks. |
| R9-05 | **partly** | "ok" and "theek hai" are refused. But the check is a bag of words: "S194 bilkul nahi" ("absolutely not") is recorded as `YES S194` (R10-04). |
| R9-06 | fixed | `posting.py record --run-started` takes a step after 18:00 of a run that started before 18:00. A run that starts at 18:00 or later is refused. |
| R9-07 | fixed | A standing yes never deletes a leftover of a reel not yet live. U-O8 passes 10 of 10. |
| R9-08 | fixed (wording) | X1, REQ-103a and `RUNNER.md` match the runner's hours. The evening gap is the founder's choice. |
| R9-09 | fixed | The ack event is on `origin/phase-a-desk-outbox-cases`. The audit for 24 Dec 08:00 against that ref lists all three commits as ACKED, with 0 direct (exit 0). A host can still forge an ack (R10-01, R10-03). |
| R9-10 | **not fixed at HEAD** | S12 and REQ-126 are reworded, and R92's merge line is [read]. But R92 is stale again (R10-05). |
| R9-11 | fixed | REQ-63 and REQ-78 follow `SECRETS.md`. `check_folder.py --paths` finds 0 missing paths. |
| R9-12 | **partly** | Done:<br>- the wording;<br>- `CHANGES.md` order and before checks (`changes-check` fails on the live page, as expected until the host's next notice);<br>- R86 with planted faults.<br>R7-05 is only prose in `GOLIVE.md`, and no tool enforces it (R10-06). |
| R9-13 | open (live) | The live `NOW.md` is still from 08:01 and the ledger from 10:07. U-A1 fails the same way. |
| R9-14 | open (NIT) | The 09:25 row of `CHANGES.md` is host-written and not yet touched. |
| R9-15 | open (NIT) | `bank.made_topics` still takes any `made` event, whatever its machine (R10-08). |

---

## New findings

### P, N · The founder's answers

**R10-01 · MUST · P2, P13, N4 (R9-01 not fully fixed); `_tools/job_guard.py` `staged_problems` and `push_problems`.**

*The hole.* Both functions read paths from `git diff --cached --name-status` and `git diff-tree --name-status`. With git's default `core.quotePath`, a path with a non-ASCII letter comes back quoted (`"data/events/...\303\204BCD.json"`). It then fails `f.startswith("data/events/")` and is never checked. `events.read_all` globs `*.json` and reads it anyway.

*What I tried in `rev10/atk`, as the host, with no `--no-verify`.* Each forged file was committed and pushed through both hooks:
- **A yes after his no.** I added a computer `NO S193`, then a forged `..._computer_yes_S193_ØQQQ.json` that copies the made event's fingerprints. `events.state` then gives S193 the forged yes, so `posting.py plan` would schedule a reel he refused.
- **A list yes and a rule yes.** `..._computer_list_yes_cleanup_ÉXYZ.json` and `..._computer_rule_yes_PR1_ÉXYW.json` both counted (`ignored []`).
- **An audit ack.** `..._computer_audit_ack_none_ÅAAA.json` turned a direct `host:` rule-page commit into ACKED, once the commit adding the ack was made under another author (R10-03).

The wrapper's `--job` path still refuses such a file: it cannot open the escaped name. So the hole is in exactly the route R9-01 was about, a commit the host's AI makes itself.

*Fix:*
- Read the paths NUL-separated (`--name-status -z`), or pass `-c core.quotePath=false`, in both functions.
- Refuse any path under `data/events/` that does not match the event-name pattern (`^\d{4}-\d\d-\d\dT\d{6}_(computer|host)_[a-z_]+_[A-Za-z0-9]+_[A-Z]{4}\.json$`).
- Have `events.read_all` report such a file as broken, never read it.
- Add the attack to R89 and R102.

**R10-02 · MUST · S12, N2, K3; `_tools/rule_pages.py` `audit` / `pr_commits`.**

*The hole.* The audit treats every commit under a "Merge pull request #n" merge as approved. The host's key can open and merge pull requests (S12, `HOSTING.md`).

*How the host could use it.* The host's AI could push a rule change to `rule-change/x`, which is allowed, then open and merge the pull request through the API. No hook runs, no `--no-verify` is needed, and the morning audit stays silent.

*Checked on the copy.* A `host:` commit to `topics/RULES.md`, merged with "Merge pull request #7 from …/rule-change/x", gives "0 direct rule-page commits" (exit 0). No `rule_yes` for PR7 exists. S12's done-when ("the hooks and the morning audit stop it changing a rule page on the working branch") is not true.

*Fix:*
- In `audit`, count a merged pull request as approved only if a counted `rule_yes` event for `PR<n>` (desk or chat, machine computer) exists before the merge's time. Alarm on every other.
- Add an R92 line: a self-merged pull request with no `rule_yes` alarms, and one with it does not.

**R10-04 · SHOULD · P2, R102; `_tools/answer.py` `words_problem`.**

*What is recorded as a yes.* Each of these, with two reels shared, was recorded (`words_problem` returned None):
- `YES S194` for "S193 yes, S194 no";
- `YES S194` for "haan S193, S194 nahi";
- `YES S194` for "S194 bilkul nahi";
- `YES S194` for "S194 approve mat karna";
- `YES LIST` for "do not delete the list, yes I read it".

The check finds an approval word anywhere and the film name anywhere. It was meant to stop Claude recording a misread message, and it lets the plainest misreading through.

*Fix:*
- Refuse when his words hold a negation word or phrase: no, nahi, nahin, na, mat, not, don't, redo, change, dobara.
- Or require the approval word in the same clause as the reel's name.
- Add these five to R102.

**R10-03 · SHOULD · S12, N2; `_tools/rule_pages.py` `audit` and `is_host_commit`.**

*The problem.* A host commit is recognised only by its subject ("host:") or its author name, and the committer sets both.

*Checked on the copy.* A `--no-verify` commit to `viewer/VIEWER.md` made as `-c user.name=vaibhav0904` with a plain subject was not named. A `host:` commit next to it was named. The forged ack of R10-01 counted because the commit adding it was not "the host's".

So against a host that hides itself, the audit adds nothing beyond the hooks. That is the very case it exists for.

*Fix:* recognise the computer's commits positively, and treat every other commit as the host's. Either:
- the computer signs its commits (`gpg.format ssh`, a key only on the computer) and the audit checks `%G?`;
- or the computer's runner keeps a local list of the commit ids it pushed, and audits `origin` itself.

At least say in S12 and SYNC section 3 that the audit catches a host that labels itself, not one that hides.

**R10-05 · SHOULD · S12, N2 (R9-10 not fixed at HEAD); `tests/results.csv` R92 row, `tests/TRACE.md`.**
- **R92 is stale again.** Its last row carries hash 799b8d9f9cbf, but the case at HEAD hashes to 020a398d00e9. The r9a and r9b edits to R92 were merged after the r9b row was recorded. So the trace shows S12 "stale" and N2 "partly (R92 stale)". R92 passes 19 of 19 on HEAD (my run).
- **The results file has duplicates.** 16 cases have more than one row (R09 twice, word for word).

**Fix:**
- Re-record R92 with today's hash and rebuild the trace.
- Have `check_tests.py` fail on a case with two rows, or on a recorded hash that no longer matches.

### W, Z · The week and the switch

**R10-06 · SHOULD · Z1, W3, C1 (R7-05; R9-12's last part); `_tools/week_page.py compare`, `agent/GOLIVE.md` "The old booked reels".**

*The rule.* GOLIVE says S194 (TB-05) may take only S116's slot, or none, while S116 "CTC vs in-hand pay" is booked for 28 Dec 18:00.

*Nothing enforces it.* Neither `week_page.py` nor `posting.py` knows the rule (grep). Today `compare` offers "replace with a new money reel" for the archived 29 Dec 18:00 slot (S113). It says "none made yet" only because S194 has no ledger row yet. After the host's next `apply-events` gives S194 its shelf row, the swap plan can put S194 in that slot, a day after S116 posts the same topic.

**Fix:** make the repeat filter read `data/old_booked.csv` topics (or a `same_topic_as` column), so `compare` never offers a booked reel's topic twice. Then run it on a copy where S194 has its shelf row.

### Notes

**R10-07 · NIT · S4, Q10; `_tools/job_guard.py` `allowed_for`.** Every backticked path in a Writes block counts as allowed, citations included: daily's `week/CONTEXT.md` and `_tools/week_keep.py`. r9b found this and did not fix it. The hooks still refuse those pages on the working branch. **Fix:** skip a path that follows "(" or ": ", as `check_sync.py` already does.

**R10-08 · NIT · C1 (R9-15 carried).** `bank.made_topics` counts a `made` event of any machine. **Fix:** count only `machine: computer` made events, and with R10-01 only files whose names match the pattern.

**R10-09 · NIT · J3 (R9-14 carried).** The 09:25 `CHANGES.md` row still reads "3x usual 1,528". The next notice touching S182 should give the late-read comparison (1,484 at 86 hours, 3.1 times).

### Spot checks of passed stories (nothing weakened found)

- **No false refusals for normal host work.** The new event refusals do not block the host's normal pushes:
  - the host pulls with `--rebase` on its own branch, so the computer's events are already on the remote and outside `remote..local`;
  - the host's own events, `STATE.json` and `APPLIED.csv` go through (R89).
- **The posting stories still pass.** P6, P9, P10 and R100 pass with `--run-started` (run_posting 58 of 58).
- **Desk-side stories.** S4, S11 and R39 pass.
- **K3 is weakened by R10-02.** K3 is passed, but "nothing changes before I say `YES PR<n>`" is untrue while the host can merge its own pull request unseen.

---

## Closable now on made-up data

- **P2, P13, N4:** R10-01 (quoted paths and the name pattern, in both hooks and `read_all`), with the attack in R89 and R102. R10-04's negation lines in R102.
- **S12, N2, K3:** R10-02 (a merged pull request needs a counted `rule_yes`) and R10-03 (positive recognition of the computer's commits) as R92 lines. Then R92 re-recorded (R10-05).
- **Z1, W3:** R10-06 on a copy with S194's shelf row.
- **Carried from round 3, still open:**
  - A2, C1, C6, D3, J1, J2, F1 (scripted part): R01's agent days (daily, nightly, weekly) in `agent_sandbox.py`.
  - H1, J3: R02's agent lines.
  - E6: R87's [read] make-request line.
  - I3: U-I3's monthly page by the agent.
  - S4, S6, S8, S10, X11: the sandbox nightly and weekly lines of R90, R52 and R54.
  - W3: R79's posting half (stand-in adapter).
  - B2, B4, I1: U-B2's first line and R09's agent lines, re-run now that the pages moved.
  - W5: R81's agent lines.
  - F2: the 2-second part from `fixtures/graphs/`.
- **NITs:** R10-07, R10-08.

## Needs the live system

- **Z9, P1, P8, C1:**
  - R98's two live lines, after the host's 24 Dec 08:00 (shelf rows) and 08:30 (bank) runs;
  - the real bank's 4 FAILs gone (TB-04, TB-05, TB-01 still ranked; TB-07 above TB-10).
- **A1:** U-A1 after the next agent run with the rebuild (R9-13). If `NOW.md` still differs, look at `host_run.sh`.
- **J4:** the live `CHANGES.md` reordered by the host's next notice. Then `outbox.py changes-check` passes. J3: R10-09.
- **W3, E6:** R101 after the host's 24 Dec `week_page.py build` (W53). Then the S182 follow-up by 25 Dec 08:00, or its lapse recorded.
- **F1:** three host mornings with the computer off.
- **O8:** the real `studio/work/S193` to `S195` and the 3 COPY lines cleared after his yes.
- **O9, O12:** the host rebuilt from the repo; the memory read after a week.
- **Z8, P6, J6, P2:** R99, the test week with one watched posting run.
- **O14:** a read of the host's `.env`.

## Needs the founder

- **S12, N2, K3:** real protection on GitHub: GitHub Pro with branch protection, or a host key without pull-request write. Either would also close R10-02 at the source. Until then, R10-02's `rule_yes` cross-check is the stand-in.
- **O16, X1, X15:**
  - his yes to the runner's Claude scheduled task and the desk start hook;
  - whether a missed nightly told at 10:30 the next day is enough, or an evening watch-only start is wanted.
- **Z2, Z5, Z6:**
  - the switch day;
  - which old jobs go off ("PKB daily numbers", `pkb-instagram-read`);
  - the way back, tested once.
- **Z8:** the first test-week day.
- **E6:** DRAFT S035g for S182's follow-up, or let it lapse.
- **Z1:** whether S194 replaces S116 (`DRAFT S116`) or waits.
- **O8:** whether a full-size master is kept until a reel is live; his yes or no to the 2.55 GB leftover list.
- **F2:** three real reels read by hand.
- **L1:** the three root lines of `AGENTS.md`.
- **J4:** whether a withdrawal is a notice.
- **O11, X15:** WhatsApp and its gateway, when he sets it up.
