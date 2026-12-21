# Tags

Last updated: 21 Dec 2026 · first version · owner: the founder

Every reel carries these tags in its ledger row before it is posted. `_tools/ledger.py` refuses a reel with a missing tag or a value not listed here. The values grow only by a change to this page.

| Tag | Allowed values | Meaning |
|---|---|---|
| `kind` | money, ambition, now | The kind of reel (`topics/RULES.md`) |
| `viewer` | salaried, manoj, sonu, other | Who it is for (`viewer/`). `other` only for reels made before 21 Dec 2026 |
| `profile_line` | the line names in `viewer/VIEWER.md` | The line the topic came from |
| `test` | none, look-pair:<look>, persona:<group>, visual-first, follow-up, topic-test:<id> | The test the reel is part of |
| `pair` | none, <look>-p<n> | The look pair it belongs to |
| `story` | yes, no | A character in a scene, against a plain explainer |
| `joke` | yes, no | At least one clear joke |
| `joke_style` | situational, wordplay, none | Where the joke comes from |
| `side_character` | yes, no | Anyone besides Kalu, Chinki and Nana speaks or acts |
| `opening` | caught-mid-action, number-in-your-face, object-drops-in, his-point-of-view, question, statement | The first 3 seconds (`visuals/openings/`) |
| `look` | a skill name in `visuals/styles/` | The look |
| `motions` | skill names in `visuals/motion/`, separated by `;` | The motions used |
| `camera` | still, slow-push, layered-depth, mixed | How the camera moves |
| `pace` | slow, medium, fast | Cuts and moves per ten seconds: under 3, 3 to 5, over 5 |
| `why_now` | yes, no | Tied to a date in his year or to news |
| `length_s` | a number | Length in seconds |

## Older reels

The 53 reels posted before 21 Dec 2026 were tagged once, from their scripts. Where a tag could not be known, its value is `unknown`, and `tags_source` in the ledger says how each row was tagged.
