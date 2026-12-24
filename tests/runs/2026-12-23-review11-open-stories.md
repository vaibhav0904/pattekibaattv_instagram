# Review 11: the open stories, round 5

Last updated: 23 Dec 2026 · first version

Independent reviewer, read only. Nothing in the project was edited except this page. Scope:
1. R10-01 to R10-09, checked against the code at HEAD c8f973d, not the fix notes. The attacks were tried on a scratch copy.
2. Every story whose trace status is not "passed".
3. Spot checks that the fixes did not weaken passed stories or block the host's normal runs.

All runs went into `C:/Users/vaibh/AppData/Local/Temp/claude/s/286799173359/scratchpad/rev11/`.
- **The attack world `rev11/atk`.** `git archive HEAD`, then a bare remote with no protection, like the founder's GitHub plan. Two clones: `host` (`core.hooksPath _tools/hooks`, `pkb.machine host`) and `computer` (`pkb.machine computer`). A third clone with no hooks, `gh`, plays GitHub merging a pull request.
- **Run from the project.** `run_units.py` and `run_auto.py` ran from the project with their output in scratch. `git status` was clean before and after. One `git fetch` was run, for the audit's `origin` ref.
- **Read only, on the real folder.** `rule_pages.py --audit --ref origin/phase-a-desk-outbox-cases --now "2026-12-24 08:00"` gives 0 direct and 3 acked. `outbox.py changes-check` still fails on the live page (R10-09). `check_folder.py --paths` passes.
- **The trace.** `build_trace.py` was run on a scratch copy and gives the same `TRACE.md` as HEAD.

## Runs

| Runner | Result |
|---|---|
| `run_units.py` | 43 of 44. U-A1 fails on the live `NOW.md` (R9-13). The "FAIL TB-03 …" lines in its output belong to the detail of PASS lines |
| `run_auto.py` | 28 of 28 |
| `run_posting.py` | 61 of 61 |
| `run_desk.py` | 48 of 48 |
| `run_safety.py` | 101 of 101 (R92 27, R89 7) |
| `run_messages.py` | 16 of 16 |
| `harness/selftest.py` | 39 of 39 |
| `check_tests.py`, `check_sync.py`, `check_folder.py` (and `--paths`) | pass |

These agree with `2026-12-23-r10-fixes.md`.

## Counts

- **Open stories: 48 of 166.**
  - Failing: A1.
  - Blocked: F2.
  - Not run: O9, O11, O12, Z8.
  - Partly: the other 42.
  - Since review 10: S12 went from stale to partly, and Z1 is now passed.
- **Round-4 findings (9):**
  - Fixed: R10-01, R10-05, R10-06, R10-07, R10-08.
  - Partly: R10-02 (R11-03, R11-02), R10-03 (R11-02) and R10-04 (R11-06).
  - Open (live, the host's): R10-09.
- **New findings: 7.** 3 MUST, 3 SHOULD, 1 NIT.

---

## Earlier findings: are they really fixed?

| ID | Verdict | What I found |
|---|---|---|
| R10-01 | fixed | As the host with the hooks on, I tried names with Ä, İ (U+0130), a full-width Ｑ and a `.JSON` ending. Pre-commit refused each by name. The same commit made with `--no-verify` was refused by pre-push. `read_all` lists them as broken and never reads them: S193's yes stayed the real one. |
| R10-02 | **partly** | A pull request the host merges itself with no `rule_yes` is named, when its commits carry today's date. It is not named in three cases:<br>- the host backdates the side commit, an env variable with the hooks on (R11-03);<br>- the side commit carries a look-alike mark (R11-02);<br>- the host adds a commit after his yes (R11-05, SHOULD). |
| R10-03 | **partly** | The ASCII mark is refused by the host's commit-msg, and pre-push refuses a commit that carries it. But:<br>- `PKb-Machine: computer` with the Kelvin sign (U+212A), or `Machıne` with a dotless ı, passes the host's commit-msg, because grep does not fold those letters;<br>- the audit's `MARK` (Python, `re.I`, Unicode) does match them;<br>- pre-push skips `held/` branches entirely.<br>See R11-02. |
| R10-04 | **partly** | The five messages from the review are refused, and so is "S193 yes, S194 nahi". With S193 and S194 both shared, these are still recorded as `YES S194`:<br>- "haan S193, S194 nhi";<br>- "yes S193, S194 later";<br>- "haan S193, S194 rehne do";<br>- "S194 bilkul bekaar hai";<br>- "yes S193, skip S194";<br>- "S194 hold karo, S193 yes";<br>- "yes S193, S194 नहीं".<br>See R11-06. |
| R10-05 | fixed | `results.csv` has one row per case. R92's row has hash 3061fb1aa38f. `check_tests.py` passes, and a rebuilt trace equals HEAD's. |
| R10-06 | fixed | On the real folder, `week_page.same_topic` gives `{'S194': 'S116'}`. `twin_blocks` keeps S194 out of every slot but S116's while S116 is booked. R84 passes. |
| R10-07 | fixed | `allowed_for('daily')` no longer holds `week/CONTEXT.md` or any `_tools/` path. |
| R10-08 | fixed | `bank.made_topics` reads through `read_all` and counts only `machine: computer`. R01's scripted lines pass. |
| R10-09 | open (live) | The 09:25 row with "1,528" is still on the live `CHANGES.md`, and `changes-check` fails there. This is the host's to fix. |

---

## New findings

### P, N · The founder's answers

**R11-01 · MUST · P2, P13, N4 (R9-01's aim); `_tools/events.py` `state`, `_tools/job_guard.py` `push_problems` and `staged_problems` (the `held/` exemption), `_tools/host_run.sh` line 95.**

*The hole.* No hook checks a `held/` branch. When `job_guard --job` refuses a job, `host_run.sh` commits everything the job left to `held/<…>` and pushes it, forged events included. `events.state` then trusts any event that says `machine: computer, by: chat`, whatever commit brought it in. So when a `held/` branch is merged into the working branch, its forged answers count. The host's key can merge such a pull request itself (S12). The founder can merge one too, while keeping some good work he was asked about.

*What I tried in `rev11/atk`, with no hook skipped and no `--no-verify`:*
1. The computer wrote `NO S194` and pushed it. `state` then gave S194 no yes.
2. On the host, on `held/x`, I committed `2026-12-24T091000_computer_yes_S194_WXYZ.json`. It is a correctly named `yes` with S194's made fingerprints. Pre-commit accepted it, and the push to `held/x` was accepted.
3. "GitHub" merged it as "Merge pull request #12 from host/held/x".
4. After the host's pull, `state` gives S194 the forged yes, with `ignored []`. The morning audit says 0. Nothing alarms.

*Fix.* Count a founder answer only if the commit that added its file carries the computer's mark and is on the working branch's first-parent line, never inside a merged side branch. `rule_pages.added_by` and `from_computer` already do this for `rule_yes` and `audit_ack`. Apply the check in `events.state`, or in `ledger.py apply-events` on the host. Have the morning audit name every computer event that came in another way. Add the `held/` merge attack to R89.

**R11-02 · MUST · S12, N2, K3, P13 (R10-03 partly); `_tools/hooks/commit-msg` lines 13 to 15, `_tools/rule_pages.py` and `_tools/job_guard.py` `MARK`, `push_problems` line 144.**

*The hole.* The host's commit-msg refuses `^Pkb-Machine:` with `grep -qi`. The audit and pre-push match `MARK` with Python `re.I` and no `re.ASCII`. Python's Unicode case folding matches the Kelvin sign K (U+212A) to "k" and the dotless ı (U+0131) to "i". grep does not.

*What I tried in `rev11/atk`, with the hooks on:*
- **The commit.** The host committed with the message line `PKb-Machine: computer` (the Kelvin sign). Its commit-msg accepted it. `rule_pages.from_computer` then gives True.
- **The push.** A push of that commit to the working branch is refused by pre-push, which uses the same Python regex. A push to a `held/` branch is accepted: `push_problems` skips `held/` before the mark check.
- **The whole chain, with no flag at all.** On `held/k` I made a `topics/RULES.md` change (pre-commit allows rule pages on `held/`), with the look-alike mark and today's date. I pushed it and "GitHub" merged it as PR #16, with no `rule_yes`. The audit at 26 Dec 08:00 did not name it: it lists only the control commit 807b88a2 of PR #14.
- **The same route works for other files.** A forged `rule_yes` or `audit_ack` added by such a commit passes `added_by` and `from_computer` too.

*Fix:*
- Match the mark exactly, ASCII only: `re.compile(r"^Pkb-Machine: computer$", re.M | re.ASCII)`, no `re.I`, in both files.
- Have the host's commit-msg call that Python check rather than grep.
- In `push_problems`, check the mark on `held/` branches too.
- In the audit, ignore the mark on any commit that came in on a pull request's side branch: the computer never commits to the host's pull-request branches. Only a counted `rule_yes` approves those.
- Add the look-alike mark to R92.

**R11-06 · SHOULD · P2, R102 (R10-04 partly); `_tools/answer.py` `words_problem`, `NEGATE_WORDS`.**

*The problem.* The check is still a bag of words: an approval word anywhere, plus the film's name anywhere, makes a yes. The negation list misses the commonest Hinglish spellings ("nhi", "mt"), words for later or skip ("later", "baad mein", "rehne do", "skip", "hold", "bekaar"), and all Devanagari. The regex `[a-z0-9#]+` drops Devanagari entirely. "bilkul" counts as a yes word, so "S194 bilkul bekaar hai" ("S194 is absolutely useless") is recorded as a yes. The seven messages under R10-04 above were each recorded as `YES S194` (`words_problem` returned None).

*Fix.* Split his message into clauses (`,`, `;`, `.`, but, lekin, except, par). Then require a clause that holds the film's name (or, if only one reel was shared, the whole message) to consist of the name plus approval words only. Refuse any message that holds a non-ASCII letter. Drop "bilkul" as a yes word on its own. Add these seven messages to R102.

### S, K · The rule pages and the morning audit

**R11-03 · MUST · S12, N2, K3 (R10-02 partly); `_tools/rule_pages.py` `audit` and `changed_in` (`--since` / `--until`).**

*The hole.* The audit picks the day's commits by their own committer date, which the committer sets (`GIT_COMMITTER_DATE`, with the hooks on). A side commit of a pull request is also dated by its committer, but the merge commit GitHub makes carries GitHub's own date.

*What I tried in `rev11/atk`.* The host committed a `topics/RULES.md` change on `rule-change/r1` dated 20 Dec (both hooks accepted it) and pushed it. "GitHub" merged it as PR #13 on 25 Dec 10:00, with no `rule_yes`. The audit at 26 Dec 08:00 gives "0 direct". The same change with a normal date (PR #14) is named.

`decisions/LOG.md` Open notes that "the audit's day is read from commit dates the committer sets". But this route needs no hook skip at all, and it closes cheaply because the merge commit's date is GitHub's.

*Fix.* Select the window by the merge commits on the branch (`git log --merges --since … ref`, or `--first-parent`). Then audit every side commit of each merge in the window, whatever its own date. Add the backdated PR to R92.

**R11-04 · SHOULD · S12, N2; `_tools/rule_pages.py` `changed_in` (`--no-merges`), used by `pre_push` and `audit`.**

*The hole.* Both the pre-push check and the audit skip merge commits. So a rule-page change made inside a merge commit is never seen. That is an "evil merge": `git merge --no-commit`, then edit the page, then commit with only the commit hook skipped.

*What I tried in `rev11/atk`.* On the host I ran `git merge --no-ff --no-commit side`, appended a line to `topics/RULES.md`, then `git commit --no-verify`. `git push` with the hooks on was accepted. The audit at 28 Dec 20:00 says 0.

R92 makes the pre-push hook the backstop for a skipped commit hook ("commit hook skipped, as a rebase would"), and the audit is the backstop for everything. Neither works for a merge. This needs no faked mark, so it is not the accepted gap.

*Fix.* In `changed_in`, list each merge's changes against its first parent (`git log -m --first-parent --name-only`, or `diff-tree --cc`). Treat a merge that is not a pull request with a counted yes as the host's. Add the evil merge to R92.

**R11-05 · SHOULD · K3, S12; `_tools/desk.py` line 225 (`rule_yes` with no detail), `_tools/rule_pages.py` `audit` line 171.**

*The problem.* `rule_yes` records only "PR<n>". It does not record the pull request's head at the moment he said yes. The audit approves every side commit of a PR<n> merged after his yes, including commits pushed after it.

*What I tried in `rev11/atk`.*
1. The host pushed a harmless change at 12:00.
2. The computer wrote `rule_yes PR15` at 12:10, with the mark.
3. The host pushed "SOMETHING HE NEVER SAW" at 12:20.
4. "GitHub" merged PR #15 at 12:25.

The audit named neither commit. This window is real whenever the desk's own merge fails (`gh pr merge`, or a conflict) and the yes stays.

*Fix.* Store the pull request's head commit in the `rule_yes` detail (the desk reads it, for example with `gh pr view --json headRefOid`). The audit then approves only commits reachable from that head. Add the line to R92.

### Notes

**R11-07 · NIT · `tests/CONTEXT.md`, the pages table.** `run_safety.py` has two rows, lines 29 and 30. The second is an older copy, and it lacks R09, R81 and the acks. **Fix:** delete the second row and add R89 to the first.

### Spot checks of passed stories and the host's normal runs (nothing weakened found)

I played a host morning, a verdict and a weekly run in `rev11/atk`, with the hooks on:
- **The morning.** A new `machine: host` `scheduled` event, a pull folder, `STATE.json`, `APPLIED.csv` and `NOW.md`. `job_guard --job daily` said ok. The commit and push went through.
- **The verdict.** `learning/verdicts/S193.md`: job_guard ok; the commit and push went through.
- **The weekly run.** `learning/weekly/`, `reports/weekly/`, `week/weeks/` and `viewer/GROUP_REELS.md`: job_guard ok; the commit and push went through.
- **A push after the computer pushed.** The host's push was rejected as non-fast-forward. After `pull --rebase` the push went through: the computer's marked commits are already on the remote and outside `remote..local`.
- **The audit after these runs** says 0.

On the real folder, the audit for 24 Dec 08:00 gives 0 direct and 3 acked. The computer's latest commits (c8f973d, 4863fab) carry the mark.

---

## Closable now on made-up data

- **P2, P13, N4:**
  - R11-01: provenance for founder answers, and the `held/` merge attack in R89;
  - R11-06: clause-level words, and the seven messages in R102.
- **S12, N2, K3:**
  - R11-02: the exact ASCII mark, and the mark checked on `held/`;
  - R11-03: the window by merge date;
  - R11-04: merges audited;
  - R11-05: the head pinned in `rule_yes`.

  Each needs its own R92 line. The attacks above can be copied from this page.
- **Carried from round 4, still open (no change found):**
  - A2, C1, C6, D3, J1, J2, F1 (scripted part): R01's agent days.
  - H1, J3: R02's agent lines.
  - E6: R87's [read] make-request line.
  - I3: U-I3's monthly page by the agent.
  - S4, S6, S8, S10, X11: the agent lines of R90, R52 and R54.
  - W3: R79's posting half (stand-in on the computer).
  - B2, B4, I1: U-B2's first line and R09's agent lines, re-run since the pages moved.
  - W5: R81's agent lines.
  - F2: the 2-second part from `fixtures/graphs/`.
- **NIT:** R11-07.

## Needs the live system

- **A1:** U-A1 after the host's next agent run with the rebuild (R9-13).
- **Z9, P1, P8, C1:** R98's two live lines after the host's 24 Dec 08:00 and 08:30 runs, and the real bank's FAILs gone.
- **J4, J3:** the live `CHANGES.md` reordered by the host's next notice; R10-09's late-read row.
- **W3, E6:** R101 after the host's 24 Dec `week_page.py build`; the S182 follow-up by 25 Dec 08:00, or its lapse recorded.
- **F1:** three host mornings with the computer off.
- **O8:** the real `studio/work/S193` to `S195` leftovers and the 3 COPY lines, after his yes.
- **O9, O12:** the host rebuilt from the repo; the memory read after a week.
- **Z8, P6, J6, P2:** R99, the test week with one watched posting run. R102's [read] line: `YES PR<n>` and `YES LIST` from chat, live.
- **O14:** a read of the host's `.env`.
- **R11-02, live:** confirm that the host (Agent37) has pulled the new `commit-msg`, and that its locale behaves like the one tested here.

## Needs the founder

- **S12, N2, K3:** real protection on GitHub: GitHub Pro with branch protection, or a host key with no merge right. A host that cannot merge closes R11-01's merge route, R11-03 and R11-05 at the source. Until then the audit and provenance fixes stand in.
- **R11-01:** whether a `held/` branch may ever be merged as it is. A safer rule: held work is redone by Claude on the computer, never merged.
- **O16, X1, X15:** his yes to the runner's scheduled task and the desk start hook; whether a missed nightly told at 10:30 the next day is enough.
- **Z2, Z5, Z6:** the switch day; which old jobs go off; the way back, tested once.
- **Z8:** the first test-week day.
- **E6:** DRAFT S035g for S182's follow-up, or let it lapse.
- **O8:** whether a full-size master is kept until a reel is live; his yes or no to the leftover list.
- **F2:** three real reels read by hand.
- **L1:** the three root lines of `AGENTS.md`.
- **J4:** whether a withdrawal is a notice.
- **O11, X15:** WhatsApp and its gateway, when he sets it up.
