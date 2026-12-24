---
name: madhubani
description: Use this when making a reel in the house look: the 2D dogs with a Madhubani outline, acting inside hand-painted Madhubani folk paintings of the place, with ₹ leaves and bordered number cards.
---

# madhubani

Last updated: 23 Dec 2026 · where the parts are in `studio/`, how to paint, check and render, a scene with no film number, the slip, plate edges (test case U-V3) · 21 Dec 2026 · first version · status: **house** · owner: the founder (the making job and the agent propose changes, each with a change notice)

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
- Reject any try with letters, people, animals, or no empty ground. Fish and birds drawn as border or wall patterns are part of the look, not animals. Describe busy places empty ("early morning, stalls not yet open").
- 4 to 7 scenes a reel, at least one place no earlier reel used.

**Money and numbers**
- `RLeaf`, `LeafRain`, `LeafFlight` (motions `leaf-rain`, `leaf-flight`).
- Numbers on `Card`: red-yellow triangle border, cream hatched field, big ₹ figure in red, a short Hindi label below. `gold` for the final answer (motion `number-card-reveal`).

**Camera and rhythm:** motion `camera-always-moves`.

**Cover:** the strongest frame (the answer card and both dogs reacting), no captions, 2 to 4 big words in a dark box at the top (y 110 to 460), never over faces. Rendered at 2× and saved as a 1080 × 1920 JPG under 2 MB.

## Where the parts are (studio)

All under `studio/engine/` (`studio/engine/COPIED.md`); every path below is from there.
- Kit: `production/render/popup/src/madhubani/kit.jsx` (`Dog`, `Card`, `RLeaf`, `LeafRain`, `LeafFlight`, `Plate`, `World`, `Phone`, `Confetti`; hand position `SHOP.handAt(pose, x, y, s, flip)`). Starter: `EpisodeTemplate.jsx` beside it. Worked examples: `src/films/S193.jsx` to `S195.jsx` (S193 has a salary `Slip`; the kit has none, so draw it in the film file in the kit's colours).
- Plates: `public/madhubani/<ID>/<name>.jpg`. Reference plates: `public/styles2/m_*.jpg` (S116).
- Plate tool: `tools/madhubani/plates.py`, run with ComfyUI's own Python; its first lines say how to start ComfyUI. Point ComfyUI's `--output-directory`, `--temp-directory`, `--user-directory` and `--input-directory` at `studio/comfy/`, and stop it when the plates are picked. It takes only a film number (S193): for a swatch or test scene with none, call its `make` and `pick` from Python with `ep_dir` set to the scene's `studio/making/<ID>/`.
- Heavy work: `python tools/heavy_lock.py take <ID>` before ComfyUI or a render, `free <ID>` after.
- Render: from `production/render/popup`, a private entry `src/films/<ID>.entry.jsx` (copy `S193.entry.jsx`; do not edit `Root.jsx`), then `npx remotion render src/films/<ID>.entry.jsx <ID> <studio/making/<ID>/out/x.mp4> --concurrency=4`. A still for step 4: `npx remotion still … --frame=N --scale=0.4` (light, no lock).
- A scene with no voice: pass no `TL` to `Dog` (no lip sync) and leave out `Captions`; the voice, mix and loudness steps do not apply.

## Steps

1. Plan the shots in `shots.md`: per shot the frames, the line, the plate, what the dogs do, the cards and leaves, the camera move.
2. Paint the plates with the plate tool (needs ComfyUI); pick one try per scene from the contact sheet.
3. Write the reel from the episode template; use only kit parts. New reusable parts go into the kit without breaking old ones.
4. Check one still per shot at phone size before rendering. Keep the camera from showing past the plate: at zoom z, an x offset of more than about (z - 1) × 540 shows a cream strip at the edge.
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
| 23 Dec 2026 | Where the parts are in `studio/`, the plate tool for a scene with no film number, render and still commands, a scene with no voice, plate edges, fish patterns | Test case U-V3: a fresh maker had to find these outside the skill (`tests/runs/2026-12-23-uv3-scene.md`) |
