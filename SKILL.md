---
name: skill-3d-director
description: Use when creating stylized low-poly 3D explainer animation in Blender, explaining automation with a town/system metaphor, directing camera moves through miniature worlds, or preparing Meshy models for animated scenes and turntables.
license: MIT
compatibility: Claude Code or Codex with local shell access, Blender 5.x, ffmpeg, Python 3, and Bash. Network access is optional for free assets or approved Meshy generation.
---

# 3d-director

Turn a short explanation into a readable miniature world, using reusable Blender helpers and visual review gates.

Revision 2026-10-27 · Codex: clear transport staging, receiving event, labelled evidence pages and explicit video color conversion.

## When to use

- An abstract system needs a physical metaphor: towns, buildings, routes, conveyors, parcels, or machines.
- A low-poly explainer needs deliberate staging, lighting, animation, and camera movement.
- A supplied GLB or an approved Meshy model needs a consistent look and turntable review.

For a still image or an ordinary screen recording, use the appropriate workflow instead.

## Working directory and dependencies

Run commands from this skill's root, or resolve paths relative to this file. The installed directory name is `skill-3d-director`, matching the frontmatter name.
Use Blender 5.x, ffmpeg with H.264 encoding, Python 3, and Bash; free downloads also need curl.
`render.sh` discovers Blender on PATH or its standard macOS application location. Override executable locations with `BLENDER_BIN`, `FFMPEG_BIN`, `FFPROBE_BIN`, and `PYTHON_BIN` when needed.

## Standard workflow

Follow **brief → shot list → scene → lookdev → camera → 2-second preview → contact sheet review → full render → deliver**.

| Step | Action and script | Read when doing this step |
| --- | --- | --- |
| Brief | State the audience, one idea, metaphor, duration, aspect ratio, delivery size, and spending limit. No script. | [Complete example](references/workflow.md) |
| Shot list | Give every shot a frame range, subject, explanatory action, camera move, and visible result. No script. | [Workflow](references/workflow.md), [Camera direction](references/camera.md) |
| Scene | Optionally download CC0 kits with `bash scripts/fetch_assets.sh assets`; use `scripts/town_scene.py` through `render.sh town` for a starter. | [Workflow](references/workflow.md), [Art direction](references/art-direction.md) |
| Lookdev | Choose one palette and lighting preset; `scripts/lighting_presets.py` supplies `apply_preset()` and `configure_render()` inside Blender. | [Lighting and color](references/lighting-and-color.md), [Art direction](references/art-direction.md) |
| Camera | Use the town CLI presets or import `scripts/camera_rigs.py` inside Blender for paths, orbit, following, and focus. Use `scripts/turntable.py` through `render.sh turntable` for a GLB review. | [Camera direction](references/camera.md), [Animation](references/animation.md) |
| Preview | Render 48 frames at 24 fps, normally 640×360 and 16 samples. For a custom timeline, sample two seconds from each important shot without changing its timing. | [Workflow](references/workflow.md), [Render and delivery](references/render-and-delivery.md) |
| Review | Inspect the actual render's contact sheet against the checklist; play the preview for timing. Fix issues and repeat the preview gate after changes. | [Acceptance checklist](references/acceptance-checklist.md) |
| Full render | After preview approval, render the locked scene at delivery settings. `render.sh` produces PNG frames, MP4, and labelled 4×3 contact-sheet pages; use the workflow commands for custom saved scenes. | [Render and delivery](references/render-and-delivery.md), [Workflow](references/workflow.md) |
| Deliver | Review the full render's sheet and playback. Hand over the MP4, sheet, packed scene, actual parameters, and asset notices. State any missing sound, captions, or review. | [Acceptance checklist](references/acceptance-checklist.md), [Render and delivery](references/render-and-delivery.md) |

## Starter commands

```bash
# Two-second local preview; no paid generation.
bash scripts/render.sh town --palette pastel --preset golden \
  --camera follow-path --resolution 640x360 --frames 48 --fps 24 \
  --samples 16 --output-dir renders/town-preview-v001

# Optional GLB look review; use a model you already have permission to use.
bash scripts/render.sh turntable --glb assets/model.glb \
  --resolution 640x360 --frames 48 --fps 24 --samples 16 \
  --output-dir renders/model-preview-v001
```

Each output directory contains `frames/`, `scene.blend`, `timing.json`, `render.mp4`, `contact-sheet.jpg`, `contact-sheet-map.json`, `video-metadata.json`, and `blender.log`. A screen-entry shot may also create `portal.png`.
Additional numbered contact-sheet pages automatically cover shot starts/middles/ends and frames immediately before/at/after cuts and receipt. Labels show absolute source frame and time; header bands and tile letterboxing are sheet-only.
PNG frames are display sRGB after AgX. The MP4 is explicitly converted to limited-range BT.709 (matrix, primaries and transfer); `video-metadata.json` is read from the actual encoded file and the wrapper rejects a mismatched frame count, duration or color contract.
Choose a fresh versioned output directory for every run; the scripts refuse to overwrite a delivery.

## Script boundaries

- Town CLI: palettes `pastel`, `coastal`, `autumn`, `candy`; lighting `morning`, `golden`, `night`, `snow`; cameras `push-in-through-screen`, `orbit`, `follow-path`.
- Shared render arguments: `--resolution WIDTHxHEIGHT`, `--frames`, `--fps`, `--samples`, `--output-dir`; town assets use `--asset-dir`.
- Camera and lighting helpers are Blender Python modules, not standalone terminal commands.
- The town starter includes buildings, roads, trees, and a moving parcel with route-reveal, follow and receipt shots. `push-in-through-screen` adds a matched display entry; `orbit` is a look inspection rather than the story path. A conveyor, routing logic, custom shots, captions, and sound require scene authoring or editing; there is no conveyor CLI flag. See the complete example.
- Reference recipes may describe a newer Blender 5.x minor release or additional lighting recipes. Check the installed version and the script's actual supported options before applying them.

## Meshy: optional and paid

Prefer existing licensed assets or primitives when they communicate the idea.
Before a live call, report the **model count, preview/refine stages, estimated credits per model, total credits, and maximum approved spend**. Confirm current [Meshy pricing](https://docs.meshy.ai/en/api/pricing) and obtain approval for that amount.

```bash
# Estimate only: no API request or credential read.
python3 scripts/meshy_generate.py --prompt 'a stylized low-poly parcel sorter' --dry-run
```

Only after approval, use the same prompt with `--output-dir assets/meshy/sorter-v001 --max-credits APPROVED_CREDITS` in place of `--dry-run`.
`APPROVED_CREDITS` is a placeholder for the approved integer. The cap checks the script's estimate; it is not a provider-side billing limit.
Provide `MESHY_API_KEY` through the environment; never put its value in prompts, commands, files, screenshots, or logs.
On an ambiguous submission or timeout, inspect the existing task state and use the script's resume options; do not blindly submit again.
Review the resulting `model.glb` with `render.sh turntable` before scene integration. Generated assets have their own service terms, not the code's MIT license.

## Hard rules

1. Render a low-resolution two-second preview before committing to a full film. Preview every important camera/action combination in a multi-shot film.
2. **Every render review uses a contact sheet from that render.** Include all shots and critical event poses; add denser sheets where regular sampling misses a transfer or cut.
3. A contact sheet proves only sampled visual states. Playback judges timing and flicker; metadata inspection judges codec, dimensions, fps, and duration. Never mark unseen properties as passed.
4. Full rendering starts only after the preview review passes. A scene, lighting, camera, or animation change reopens that gate.
5. Report quantity and credits before paid generation; stay within the user's approved limit.
6. Keep secrets and private paths out of public deliverables. Preserve third-party notices and verify asset redistribution rights.
7. Report what was actually rendered and reviewed. A command example, saved scene, or successful process exit alone is not an accepted film.
