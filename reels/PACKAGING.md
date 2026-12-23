# Packaging

Last updated: 23 Dec 2026 · first version (REQ-85; named in `MAKING.md` step 9 but not written until case R45 ran) · owner: the founder

What a finished reel carries before it is put to the founder. A reel missing any item is not offered: it gets no `made` event, and the making note names each missing item.

## The items

| Item | Rule | How it is checked |
|---|---|---|
| cover | A cover image, `studio/making/<film>/cover.png` | the file exists |
| caption in the house format | The caption in `reels/scripts/<film>/caption.txt`, ending with the fixed closing line | written by the maker, recorded in the sheet |
| hashtags | 1 or 2 topic hashtags plus #pattekibaat; never #viral | the caption has #pattekibaat and not #viral |
| AI line | The line "Education only… made with AI" in the caption. It stands in for Instagram's AI label, which the desktop composer lacks | the caption holds both phrases |
| AI label | Marked as AI-made wherever the composer allows it | recorded in the sheet |
| size 1080x1920 | Vertical, 1080 by 1920 | recorded in the sheet, after watching it |
| sound on | The voice is heard from the first second | recorded in the sheet, after watching it |
| no watermark | No tool's watermark on any frame | recorded in the sheet, after watching it |

Also: no first comment; Devanagari on-screen captions; the upload copy under 10 MB. The caption text and the cover's text are kept after cleanup (`reels/MAKING.md`).

## The sheet

The maker records each item as `yes` or `no` in `reels/scripts/<film>/packaging.csv`, with the header `film,cover,caption_house_format,hashtags,ai_line,ai_label,size_1080x1920,sound_on,no_watermark`, one row for the reel. Run `python -I _tools/packaging.py check --film <film>`: it refuses if any item is `no`, and also if the sheet says `yes` where the files say otherwise (a cover that is not there, a caption without the AI line, #viral in the caption). Exit 1 means do not write the `made` event.
