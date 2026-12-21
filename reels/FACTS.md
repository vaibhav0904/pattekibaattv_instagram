# Fact rules

Last updated: 21 Dec 2026 · first version, from the old `common/production/method/RESEARCH.md` v3 (steps 2 and 4) · owner: the founder

## Every number

- **Two independent good sources,** official first (Income Tax Department, EPFO, RBI, NPCI, PIB, SEBI, IRDAI), then Mint, Economic Times, Business Standard, Times of India, Reuters.
- **Dated:** each source with the date it was read.
- **Written** in `reels/scripts/<film>/research.md`, one line per number: the number, source 1, source 2.
- **Pages that repeat one origin count as one source.**

`_tools/check_folder.py` fails a `research.md` that has a number with fewer than two sources.

## Never

- **No investment advice:** no "invest in X", no calls on shares, funds, gold or crypto, no promised returns. A success story shows how someone did it, never "you will earn this".
- **No party or leader named.**
- **No bending a fact** to make a topic pass a filter.

## The top of every `research.md`

```
## Who it's for
- Viewer: salaried (or manoj, sonu)
- Profile line: (a line from viewer/VIEWER.md)
- Kind: money, ambition or now
- How many like him face this in the next 12 months: most / many / some, and why
- Forecast: N followers, because (belief ID or similar reel)
```

Then the four must-pass answers, one line each (own money, said out loud, good news, safe to send), then the numbers and their sources.
