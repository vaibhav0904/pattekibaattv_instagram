---
name: madhubani
description: Use this when making a reel in the house look: the 2D dogs with a Madhubani outline, acting inside hand-painted Madhubani folk paintings of the place, with ₹ leaves and bordered number cards.
---

# madhubani

Last updated: 21 Dec 2026 · first version · status: **house** · owner: the founder (the making job and the agent propose changes, each with a change notice)

**One line:** the original 2D Kalu and Chinki, given a Madhubani outline, acting inside Madhubani folk paintings of the place the story happens, with ₹ leaves as money and numbers on Madhubani-bordered cards. The camera always moves.

Written from the old `common/production/method/MADHUBANI.md` (6 and 7 Dec 2026, tightened after S118). Reference film: `s116_madhubani_v1.mp4` in the old folder's `method/reference/films/`.

## The look, rule by rule

**Characters**
- The dogs come only from the shared drawing code, through the kit's `Dog`. The Madhubani look on them comes only from the `mad` filter (black-cream-black outline, brighter colours, paper grain).
- Full-body size about 2.0 to 2.1, feet at y ≈ 1500, captions at y ≈ 1660 below them.
- Lip sync from the timeline's speaker and mouth tracks. Avoid the `wave` pose (it turns the face away). The `offer` pose already holds a leaf.

**Worlds (plates)**
- Each scene is one Madhubani painting made for this reel: flat bright red, yellow, green and indigo, black double outlines, fish and lotus border, handmade paper.
- Describe only the place and objects, with **the lower middle left empty** for the dogs. The plate tool adds "no people, no animals, no text".
- **Every plate must look hand-painted all over.** Reject anything that looks like a photograph or a 3D render with a Madhubani border. **Indoor places (hospital, office, shop, bank) drift to photo-real most often** (S118, 7 Dec): describe them as "a Madhubani painting of …" with simple flat shapes, and make 2 to 4 tries.
- Put tries beside S116's plates; if yours look less like paintings, try again.
- Reject any try with letters, people, animals, or no empty ground. Describe busy places empty ("early morning, stalls not yet open").
- 4 to 7 scenes a reel, at least one place no earlier reel used.

**Money and numbers**
- `RLeaf`, `LeafRain`, `LeafFlight` (motions `leaf-rain`, `leaf-flight`).
- Numbers on `Card`: red-yellow triangle border, cream hatched field, big ₹ figure in red, a short Hindi label below. `gold` for the final answer (motion `number-card-reveal`).

**Camera and rhythm:** motion `camera-always-moves`.

**Cover:** the strongest frame (the answer card and both dogs reacting), no captions, 2 to 4 big words in a dark box at the top (y 110 to 460), never over faces. Rendered at 2× and saved as a 1080 × 1920 JPG under 2 MB.

## Steps

1. Plan the shots in `shots.md`: per shot the frames, the line, the plate, what the dogs do, the cards and leaves, the camera move.
2. Paint the plates with the plate tool (needs ComfyUI); pick one try per scene from the contact sheet.
3. Write the reel from the episode template; use only kit parts. New reusable parts go into the kit without breaking old ones.
4. Check one still per shot at phone size before rendering.
5. Render (about 10 minutes for 38 seconds; 4 workers; one heavy job at a time), mix, and check loudness (about -14 LUFS, true peak at most -1 dB).
6. Watch it as a viewer, beside S116.

## Reject

- A plate that looks like a photo, or has letters, people or animals.
- Dogs that look pasted on.
- A framing held more than about 4 seconds.

## Checklist for a finished reel

- [ ] Every rule in `visuals/SHOW.md` holds (dogs unchanged, ₹ leaves as money, Nana's voice, the loop ending, no text over faces).
- [ ] Every scene reads as a Madhubani painting; no photo-like scene, indoor ones included.
- [ ] The dogs never look pasted on.
- [ ] Every card is readable at phone size; the final answer is `gold`.
- [ ] Something new every 1.5 to 3 seconds.

## Changes

| Date | Change | Because |
|---|---|---|
| 21 Dec 2026 | First version | Build plan, Decision 6 |
