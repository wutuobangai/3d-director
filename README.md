# 3d-director

> Last checked: 2026-11-26. The asset download script was updated in this revision: Kenney's automatic download endpoint has changed, so the script now works with a manually downloaded official pack. Scripts pass a syntax check; rendering in Blender 5.x was not re-tested this time.

> 3D animation director notes and Blender scripts by Ahao. Chinese guide: [README.zh-CN.md](https://github.com/wutuobangai/3d-director/blob/main/README.zh-CN.md). More hands-on AI practice (in Chinese): [cal.wutuobangai.com](https://cal.wutuobangai.com).

**Turn a one-line idea into a stylized low-poly 3D explainer: a miniature town, moving tasks, and camera moves that make the system understandable.**

[简体中文](README.zh-CN.md) · [Skill instructions](SKILL.md) · [Complete example](references/workflow.md)

## Demo

![Golden-hour route reveal, parcel follow and receipt](docs/demo.gif)

Actual Blender render: 960 pixels wide, 3 seconds, silent. Follow one parcel from route reveal to arrival and a green receipt signal.

## What you get

- Blender helpers for miniature towns, GLB turntables, camera paths, subject following, and four lighting presets.
- A director workflow from brief and shot list to preview, contact sheet review, and delivery.
- PNG frames, a packed `.blend`, H.264 MP4, labelled 4×3 contact-sheet pages, an exact frame map, and timing/video metadata from the render wrapper.
- Optional CC0 asset downloads and budget-aware Meshy model generation.

The starter reveals a route, follows a parcel and holds its receipt; screen-entry mode adds a matched display transition. A custom conveyor, story, captions, soundtrack, and custom edit need authoring; the [worked example](references/workflow.md) shows a small conveyor film using the existing helpers.

## Requirements

- **Blender 5.x**, available as `blender` on PATH or through `BLENDER_BIN`.
- **ffmpeg**, including the `libx264` encoder; `ffprobe` for delivery inspection.
- **Python 3**, **Bash**, and **curl** for the optional free-asset downloader.
- **Claude Code or Codex** with permission to run local commands.
- **Optional Meshy** account and API credits, only when you choose paid model generation.

`render.sh` also checks the standard macOS Blender application location. `FFMPEG_BIN`, `FFPROBE_BIN`, and `PYTHON_BIN` can override executable discovery. Commands below use a POSIX shell; on Windows use an environment that provides Bash and configure the executable paths.
The detailed references include Blender 5.2 recipes; confirm compatibility with your installed 5.x minor version.

## Install

From the repository root, copy the package into **one** of these locations. Start a new agent session if it does not discover the new skill immediately.

Claude Code:

```bash
mkdir -p ~/.claude/skills/skill-3d-director
cp -R SKILL.md scripts references LICENSE ~/.claude/skills/skill-3d-director/
```

Codex:

```bash
mkdir -p ~/.codex/skills/skill-3d-director
cp -R SKILL.md scripts references LICENSE ~/.codex/skills/skill-3d-director/
```

The directory and YAML `name` both use `skill-3d-director`, as required by the [Agent Skills specification](https://agentskills.io/specification). Do not merge into an older installation without preserving your local changes.

Ask the agent: “Use skill-3d-director to explain an automation system as a little town, with tasks as conveyor parcels. Preview before rendering the full film. No paid generation.”

## Quick start: three commands

Run from the repository root or the installed skill directory. Each render needs a fresh output directory.

```bash
# 1. Optional free CC0 assets; skip this for a primitive-only town.
# Optional Kenney download currently needs a manual download; skip for a primitive preview.

# 2. Render a two-second, low-resolution preview and its contact sheet.
bash scripts/render.sh town --palette pastel --preset golden --camera follow-path --resolution 640x360 --frames 48 --fps 24 --samples 16 --output-dir renders/preview-v001

# 3. ONLY after reviewing the preview MP4 and contact sheet: render 10 seconds.
bash scripts/render.sh town --palette pastel --preset golden --camera follow-path --resolution 1920x1080 --frames 240 --fps 24 --samples 64 --output-dir renders/final-v001
```

**Pause between commands 2 and 3:** inspect `renders/preview-v001/contact-sheet.jpg` and play `render.mp4` with your video player. The short starter preview compresses the route into two seconds; it does not establish the final ten-second pacing. For unchanged-timing excerpts and multiple shots, use the [complete workflow](references/workflow.md).
Numbered sheet pages automatically include cut/receipt neighbors; `contact-sheet-map.json` records the exact order. AgX display PNGs use sRGB; the MP4 is converted to limited-range BT.709, with actual decoded count, duration and color tags in `video-metadata.json`.
Review the final render's own sheet and playback with the [acceptance checklist](references/acceptance-checklist.md). The starter MP4 is silent and has no captions.

## Optional Meshy models

`scripts/meshy_generate.py` supports an estimate-only `--dry-run` and live preview/refine/download. Before live generation, the agent must state model count and estimated credits, check current pricing, and obtain a budget approval. Supply `MESHY_API_KEY` through the environment without putting its value in a command or file. `--max-credits` limits the local estimate, not Meshy's billing system. See [SKILL.md](SKILL.md).

## Assets and license

The code and documentation are **MIT**: see [LICENSE](LICENSE).

Downloaded [Kenney game assets](https://kenney.nl/support) and [Poly Haven assets](https://polyhaven.com/license) are **CC0** and permit commercial use. Keep the included asset notices; they remain separate from MIT. The downloader preserves kit notices and creates `assets/ASSET-LICENSES.txt`.
Meshy output and any additional models, fonts, music, or logos retain their respective terms. The repository license does not grant rights to unrelated third-party material.

Rendered outputs, downloaded assets, environment files, and `_work/` are excluded by [.gitignore](.gitignore). Review the actual publication contents before publishing; ignore rules do not untrack files already committed.

## More free tools

Made by **Happy AI**. [Free AI knowledge base](https://wutuobangai.top/knowledge.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director) · [More tools](https://wutuobangai.top/index.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director#tools) · [Contact](https://wutuobangai.top/index.html?utm_source=github&utm_medium=readme&utm_campaign=3d-director#wechat)
