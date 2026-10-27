# Contact-sheet acceptance checklist

Revision 2026-10-27 · Codex: labelled shot/frame/time pages and automatic event neighbors.

Use this on both preview and final renders. A pass applies only to the rendered version and sampled frames you actually inspected.

## Evidence layout

- Use the render's own 4×3 contact sheet, ordered left-to-right then top-to-bottom. Never substitute a viewport screenshot or a different version's sheet.
- Include at least the first, middle, and last visible pose of every shot. For multiple shots, use a sheet per shot or add sheets until every shot is represented.
- The wrapper writes frame/time/shot labels and `contact-sheet-map.json`; numbered supplementary 4×3 pages cover shot endpoints and event neighbors. Read every page, not only `contact-sheet.jpg`.
- Around a transfer, landing, hidden cut, or light change, add adjacent-frame tiles. Label tiles with shot ID, source frame, and time so continuity can be compared.
- Preserve aspect ratio. Label letterboxing as sheet padding; distinguish it from black borders baked into the actual video.
- When judging fine detail, use higher-resolution crops from the actual frames alongside the overview.

Mark each item **PASS**, **FAIL**, or **NOT SHOWN**. NOT SHOWN requires another real sample; it is not a pass. An optional element may be **N/A** only when the brief does not require it.

## Composition

- [ ] **C1 — Subject:** the intended main object can be pointed out in every tile where its action matters; it is not hidden by buildings, scenery, or overlays.
- [ ] **C2 — Margins:** critical silhouettes and annotations stay inside the agreed safe area; default inset is 5% on all sides.
- [ ] **C3 — Hierarchy:** the task or event has stronger local contrast than decorative roofs, trees, and street furniture.
- [ ] **C4 — Separation:** critical parcels, machine openings, and route edges have distinguishable silhouettes; important shapes do not merge into one mass.
- [ ] **C5 — Depth:** wide shots show readable foreground, subject plane, and background, without foreground scenery covering the explanatory action.

## Camera

- [ ] **K1 — Shot purpose:** each shot's opening and closing tiles show the action and result promised in the shot list.
- [ ] **K2 — Framing:** the subject remains inside the frame throughout the sampled start/middle/end positions; a turntable model fits at every sampled angle.
- [ ] **K3 — Movement:** camera displacement in consecutive tiles has the planned direction; sampled views contain no flipped horizon, abrupt backward step, or accidental roll.
- [ ] **K4 — Continuity:** samples on either side of a cut retain the intended screen direction and identifying shape/color of the parcel.
- [ ] **K5 — Focus:** the active parcel, receiving opening, or result indicator is sharp enough to read at the sheet's crop scale.
- [ ] **K6 — Screen entry, if used:** adjacent samples before/after the transition align the screen image and town view without a conspicuous scale or position jump.

## Light and color

- [ ] **L1 — Exposure:** the parcel's label, bright roof planes, and lamps retain visible detail; shadow-side critical shapes remain distinguishable.
- [ ] **L2 — Grounding:** feet, supports, machines, and parcels show contact/shadow cues consistent with the surface beneath them.
- [ ] **L3 — Semantic color:** task, machine, and completion colors stay consistent across sampled shots, except for explicit status changes.
- [ ] **L4 — Light direction:** neighboring shots keep a coherent key-light direction unless the shot list explicitly calls for a change.
- [ ] **L5 — Night or atmosphere, if used:** the working route and task remain legible; glow or fog does not erase their silhouettes.

## Art direction

- [ ] **A1 — Style:** buildings, parcels, trees, and imported models share the intended low-poly shape language; no unintended realistic asset dominates.
- [ ] **A2 — Scale:** parcels fit the belt and machine openings; doors, windows, and repeated town elements have a plausible relative size.
- [ ] **A3 — Materials:** visible models have intended colors/textures; there are no magenta missing-texture surfaces or unexplained blank materials.
- [ ] **A4 — Dressing:** scenery supports the story; repeated props do not form distracting grids, visible overlaps, or dense clutter around the route.
- [ ] **A5 — Consistency:** the same subject retains its proportions, material, and distinctive features across shots.
- [ ] **A6 — Text, if used:** annotations are legible at delivery viewing size in real-frame crops; no clipped letters, unintended placeholders, or private information appear.

## Animation: sampled poses and events

- [ ] **M1 — Route:** chronological tiles place the parcel on the intended route, with no sampled teleport to an unrelated position.
- [ ] **M2 — Contact:** dense event samples show the parcel resting on the belt, floor, or receiving support without a visible gap or penetration.
- [ ] **M3 — Clearance:** every sampled parcel pose clears nearby props and machine edges; multiple parcels have visible spacing if the brief requires a queue.
- [ ] **M4 — Cause/result:** the completion signal appears only in tiles at or after the visible receiving event, never before it.
- [ ] **M5 — Poses:** start, transfer, arrival, and hold frames match the intended story order; intentional squash or bounce does not destroy the identifying silhouette.
- [ ] **M6 — Ending:** final tiles show the promised result and a readable held state rather than an unfinished mid-transfer pose.

These checks cannot establish continuous speed, smooth easing, flicker, sound sync, or collision-free motion between samples. Review playback and event-adjacent frames before accepting those properties.

## Technical appearance visible in the sheet

- [ ] **T1 — Aspect:** every tile keeps the intended proportions; circles and parcel faces are not stretched.
- [ ] **T2 — Frame coverage:** tile frame labels span all shot ranges in the shot list; missing first/last/event coverage is marked NOT SHOWN.
- [ ] **T3 — Frame content:** sampled frames contain rendered scene content, with no accidental blank frame, broken render, viewport UI, or diagnostic overlay.
- [ ] **T4 — Edge quality:** actual-frame crops show no unacceptable jagged silhouettes, noisy patches, texture seams, or block artifacts at the intended viewing size.
- [ ] **T5 — Crop and padding:** the output framing matches the brief, and any encoded bars are intentional.
- [ ] **T6 — Delivery match:** the final render's own sheet shows the same approved scene, palette, camera intent, and event order as the approved preview excerpts.

## Required companion evidence outside this visual checklist

Exact technical parameters cannot be inferred from a contact sheet. Read the actual video with the `ffprobe` command in [workflow.md](workflow.md): width, height, codec, pixel format, frame rate, frame count, and duration must match the brief.
Play the actual MP4 for timing, transitions, flicker, and any required audio. Check the packed `.blend` and asset notices separately if they are part of delivery.
Record these as separate checks. Passing the sheet alone does not establish a fully accepted film.
