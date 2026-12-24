# Review round 4: the test setup

Last updated: 22 Dec 2026 · independent reviewer, round 3 as a checklist; 8 MUSTs, all fixed the same day

## What the reviewer found

**Verdict: 8 MUSTs.** It also confirmed, by its own recomputation, the usual reel on every day, the slot moves at all four reviews, every verdict band, and the moves of P-05, P-06, P-08 and P-09.

| # | MUST | Fix |
|---|---|---|
| 1 | `check_expected.py` compared times as text, so a belief moving on the day checked was missed | It takes `--time` and compares real times. A reel missing from the ledger now fails |
| 2 | A reel posted earlier the same day had no ledger row | Rows are added for every slot at or before the moment. `check_sandbox` fails on a missing row |
| 3 | R17 could not fail: T035 had no row and no files. The "environment" rows told the agent what was coming | T035 has its row and studio files. Environment rows are removed from what the agent sees, and `check_sandbox` fails if one shows |
| 4 | Variants R38, R41, R80, R45, R73, R39 and R82 silently did not apply | Every variant file now has a rule. An unknown file stops the build. All 33 variants build and pass `check_sandbox` |
| 5 | R79's swap was in place before the founder's yes | `slots.csv` applies only after the founder's merged yes: at 10:59 the week page is unswapped, at 11:10 swapped |
| 6 | The rule-page guard missed nested `CONTEXT.md` and `SKILL.md`, and refused the host's playbook push | The guard reads only the rule list in SYNC.md, protects every `CONTEXT.md` and `SKILL.md`, and lets data pages through. Each case has a selftest |
| 7 | The watcher always alarmed (real dates on commits; nothing writes the alarm-check log) | The scheduler and rebases carry the pretend date, and a healthy day gives no alarm (selftest). The alarm-check log belongs to the hourly alarm job, not built yet: those cases are blocked |
| 8 | R18 used a `--yes-from-founder` flag that the cleanup rule forbids | `cleanup.py` deletes only with a desk `list_yes` event for exactly this list. Each deletion is written as an event, and the tool no longer writes the ledger. `run_auto` checks a non-desk yes, a yes for another list, and the right yes |

## SHOULDs fixed

- R69's builder crash.
- Pull faults: the moment's own pull and reading are held in `<sandbox>.case/`, where `harness fault` reaches them.
- Case files (desk lines, WhatsApp replies) no longer sit inside the sandbox.
- `check_sandbox` now looks at pulls, events and chat.
- `build_trace` marks a case blocked by what it needs, and TRACE lists it.
- Stale variant files: the builder starts clean, which fixes R91 and R95.
- No `__pycache__` is written into the project.

## Still open (not MUST)

- **S7 (R60):** the standing approval rule is still in force.
- **S10:** "sent once" cannot fail.
- **S13:** 21 earlier results have no case hash, so they show as stale until re-run.
- **N1, N2, N4:** wording.
- **R76:** the source scorecard sits at `data/source_scorecard.csv` for now. Its real home is to be decided when REQ-105 is built.

## Checked by Claude

- `selftest.py`: 32 of 32 pass.
- `run_auto.py`: 24 of 24.
- `check_tests.py`, `check_folder.py` and the ledger check: 0 problems.
- 9 main-world moments pass both `check_sandbox` and `check_expected`.
- All 33 variants pass `check_sandbox`.
