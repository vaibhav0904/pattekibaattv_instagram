# Visuals

Last updated: 21 Dec 2026 · first version

How the reels look and move, and how new looks are tested.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `SHOW.md` | What never changes: Kalu, Chinki, Nana, leaves as money, the ending | Founder |
| `TESTS.md` | The house look, the test running, past verdicts, the queue, the exploration stages | Founder; agent proposes |
| `IDEAS.md` | Looks and motions spotted, with links and why | Agent and founder |
| `styles/<name>/` | One skill per look | Founder; making job and agent propose changes |
| `motion/<name>/` | One skill per kind of motion | Same |
| `openings/<name>/` | One skill per kind of opening picture | Same |

## Read first

Read `SHOW.md`, then `TESTS.md` for the house look, then that look's `SKILL.md`.

## Rules for this folder

- A look that needs the dogs redrawn is rejected.
- Only the founder moves a look from swatch to pilot, and from test to house. A move to pilot first runs `_tools/look_gate.py check <look>`, which allows it only after his `PICK <look>` at the desk.
- At most one look test at a time.
