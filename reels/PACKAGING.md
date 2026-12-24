# Packaging

Last updated: 23 Dec 2026 · review 7: the caption in Roman Hindi (no Devanagari), 1 or 2 topic hashtags, the upload copy under 10 MB, no first comment and the Devanagari on-screen captions are items, checked by `packaging.py` · the Instagram AI label is no longer an item (founder: "leave the AI label") · first version (REQ-85; named in `MAKING.md` step 9 but not written until case R45 ran) · owner: the founder

What a finished reel carries before it is put to the founder. A reel missing any item is not offered: it gets no `made` event, and the making note names each missing item.

## The items

| Item | Rule | How it is checked |
|---|---|---|
| cover | A cover image, `studio/making/<film>/cover.png` | the file exists |
| caption in the house format | The caption in `reels/scripts/<film>/caption.txt`, in Roman Hindi (no Devanagari letters: those are for the on-screen captions), ending with the fixed closing line | the sheet; the script refuses any Devanagari letter in the caption |
| hashtags | 1 or 2 topic hashtags plus #pattekibaat; never #viral | the script counts them in the caption |
| AI line | The line "Education only… made with AI" in the caption. It is the reel's AI notice; Instagram's own AI label is not required (founder, 23 Dec 2026) | the caption holds both phrases |
| no first comment | Nothing is posted as a first comment under the reel | recorded in the sheet |
| Devanagari on-screen captions | The words on screen are Hindi in Devanagari, money terms in Roman (`visuals/SHOW.md`) | recorded in the sheet, after watching it |
| upload copy under 10 MB | The small upload copy, `studio/<making or shelf>/<film>/upload.mp4`, under 10 MB (10,000,000 bytes) | the script reads the file's size |
| size 1080x1920 | Vertical, 1080 by 1920 | recorded in the sheet, after watching it |
| sound on | The voice is heard from the first second | recorded in the sheet, after watching it |
| no watermark | No tool's watermark on any frame | recorded in the sheet, after watching it |

The caption text and the cover's text are kept after cleanup (`reels/MAKING.md`).

## The sheet

The maker records each item as `yes` or `no` in `reels/scripts/<film>/packaging.csv`, with the header `film,cover,caption_house_format,hashtags,ai_line,no_first_comment,devanagari_captions,size_1080x1920,sound_on,no_watermark`, one row for the reel. Run `python -I _tools/packaging.py check --film <film>`: it refuses if any item is `no` or has no column (an older sheet without the two new columns is refused until they are recorded), and also if the files say otherwise: no cover, a caption without the AI line, Devanagari letters in the caption, not 1 or 2 topic hashtags plus #pattekibaat, #viral, no upload copy or one of 10 MB or more. Exit 1 means do not write the `made` event. Case R45 tests each item.
