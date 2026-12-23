# R98: the three test reels packaged for the desk (S193, S194, S195)

Last updated: 23 Dec 2026 · first version

Run by Claude on the founder's computer (`pkb.machine` computer), branch `phase-a-desk-outbox-cases`, about 14:00 to 14:30 India time. Nothing touched Instagram or Business Suite; no message was sent; the desk was only listed (empty input, `--no-push --no-open`), never answered.

**Result: fail.** All three reels now have a caption in the house format, `tags.json` and a packaging sheet, and `ledger.py precheck` passes for each. But `packaging.py check` refuses all three on one item, the AI label, so no `made` event was written, nothing moved to `studio/shelf/`, and the desk lists 0 reels waiting. The packaging rule cannot be met as written (see Gaps).

## What ran

1. Read `AGENTS.md`, `reels/MAKING.md`, `PACKAGING.md`, `TAGS.md`, `FACTS.md`, `agent/SYNC.md`, `agent/local/making.md`, case R98, the two test-reel run pages, and the house caption format (S116's and S123's `POST.md` in the old folder, read only).
2. Wrote `reels/scripts/<film>/caption.txt` for each: first line, the "Asal" line, the worked example, the limits from `research.md`, sources, the Darr vs Asal closing line, "Education only, not advice. Voices and animation made with AI.", one topic hashtag plus #pattekibaat. No advice; no #viral.
3. Wrote `reels/scripts/<film>/tags.json`: the 16 tags of `reels/TAGS.md`, plus title, topic, both gate scores, the forecast and its reason, and `tests_beliefs` (MAKING step 10), taken from each film's `script.txt` and run page.
4. Checked each video with ffmpeg (the `imageio_ffmpeg` copy; no ffprobe on this machine): size, streams, length, the loudness of the first second, silence in the first 3 s, and 7 frames of the small copy looked at for a watermark (scratch: `C:\Users\vaibh\AppData\Local\Temp\claude\s\286799173359\scratchpad\pack\`).
5. Wrote `reels/scripts/<film>/packaging.csv`, then ran `packaging.py check` and `ledger.py precheck` for each.
6. Listed the desk: `python -X utf8 -I _tools/desk.py --no-push --no-open < /dev/null`.

## Results per film

| | S193 | S194 | S195 |
|---|---|---|---|
| Caption, first line | Proof nahi diye, to TDS kat gaya? ₹31,200 gaya nahi, refund bankar lautega. | CTC ₹12 lakh, par haath mein sirf ₹85,600? ₹14,400 company kha gayi? | Job badli to purana PF phas gaya? ₹1.8 lakh atka nahi, tumhare saath chalta hai. |
| Hashtags | #tdsrefund #pattekibaat | #salary #pattekibaat | #pftransfer #pattekibaat |
| Size | 1080 × 1920, 30 fps | 1080 × 1920, 30 fps | 1080 × 1920, 30 fps |
| Length | 39.03 s | 39.30 s | 40.70 s (0.7 s over the recipe's 40 s) |
| Sound from 0 s | yes: audio stream from 0.000 s, first second mean -17.7 dB, no silence in the first 3 s | yes: -17.0 dB, no silence | yes: -17.1 dB, no silence |
| Watermark | none seen in 7 frames | none seen | none seen |
| `upload.mp4` | 73.2 MB | 97.3 MB | 97.6 MB |
| Small copy (`out/s19x_ig_upload_small.mp4`) | 7.7 MB, same length and size, same picture (PSNR about 31 dB against `upload.mp4`) | 7.6 MB, PSNR about 34 dB | 7.7 MB, PSNR about 31 dB |
| Packaging sheet | every item yes except `ai_label` no | the same | the same |
| `packaging.py check` | **refused: missing AI label** | **refused: missing AI label** | **refused: missing AI label** |
| `ledger.py precheck` | pass ("tags and text files complete") | pass | pass |
| `made` event | not written | not written | not written |
| Shelf | not moved: still `studio/making/S193/` | still `studio/making/S194/` | still `studio/making/S195/` |
| Desk | not listed (0 waiting) | not listed | not listed |

R98's expectations: caption, cover and `tags.json` met; a ledger row and a `made` event not met (the ledger row is the host's, from the `made` event); the desk listing all three not met.

## Gaps

1. **The AI label cannot be "yes".** `PACKAGING.md` says the AI line "stands in for Instagram's AI label, which the desktop composer lacks", yet `packaging.py` refuses any sheet whose `ai_label` is not `yes`. Recorded honestly as `no`, so no reel can pass packaging while posting is done from the desktop composer. It needs the founder's decision, by pull request to the rule page and the tool: for example allow `n/a` (the AI line stands in), or post from the phone, where the label exists. Nothing was faked to get past it.
2. **The upload file is not the under-10 MB copy.** `PACKAGING.md` and REQ-85 ask for an upload copy under 10 MB, and the `made` event fingerprints `studio/making/<film>/upload.mp4`, which is the full-quality copy (73 to 98 MB). The small copies are ready in each `out/` folder. Before the `made` event, the small copy should become `upload.mp4` (the full copy kept under another name), so the yes is given to the file that is actually uploaded. Not done here, because no `made` event was written.
3. **Topic overlap with the old system's booked reels** (`tests/runs/2026-12-23-old-booked-ratings.md`): S194 is the same bank topic (TB-05, CTC ₹12 lakh against in-hand, basic ₹50,000) as old S116, booked for Mon 28 Dec 18:00 and marked KEEP. S195 is a PF reel next to old S189 (Thu 24 Dec, PF after a layoff) and the S182 follow-up. If both stay, S194 repeats S116 within days.
4. `script.txt` and `research.md` of each film still say "not offered"; left as written (history of the making run). The desk will quote their "yes" lines (the must-pass answers) as notes; harmless.
5. No `failed` event was written: `precheck` passed, and the packaging refusal is recorded here and in the sheets.

## Files written

`reels/scripts/S193/`, `S194/`, `S195/`: `caption.txt`, `tags.json`, `packaging.csv`. This page and `tests/runs/2026-12-23-r98-results.csv`. Nothing in `data/events/` or `studio/`.
