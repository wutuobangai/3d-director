# Worked example: an automation system as a little town

Revision: 2026-10-27. Run this recipe in a fresh working version; acceptance belongs to the files you actually render. It uses existing Blender helper functions; it does not add a conveyor flag to the town CLI.

## 1. Turn the request into a brief

**Request:** “Explain an automation system as a small town, with tasks as parcels on a conveyor.”

**Brief:** Show one task entering, moving through a predictable route, and reaching a completed state. The viewer should understand that the system moves the work after it arrives. Use a friendly low-poly town, an amber parcel, a dark belt, and a green completion lamp. Deliver an 18-second, silent, 1920×1080 H.264 video at 24 fps. No paid generation, external logos, captions, or soundtrack are required in this example.

**Metaphor map:** town = system; intake station = trigger; amber parcel = task; belt = workflow; receiving station = completed work; green lamp = acknowledgment. A single parcel demonstrates one task, not parallel processing or production throughput.

Read [art-direction.md](art-direction.md) for shape, scale, and visual hierarchy; [animation.md](animation.md) for event timing and contact. Use primitives for the first version. Free assets and Meshy are optional, not prerequisites.

## 2. Shot list and locked timeline

Frames are inclusive. Frame `f` starts at `(f - 1) / 24` seconds; 432 frames occupy exactly 18 seconds.

| Shot | Time | Frames | What the viewer sees | Camera | Visible acceptance target |
| --- | --- | --- | --- | --- | --- |
| S01: establish | 0–1 s | 1–24 | Town, intake and route; task starts moving at frame 13 | Wide, fixed 35 mm | Motion begins at 0.5 s, with the full route visible |
| S02: process | 1–13 s | 25–312 | Parcel travels from left to right along the belt | Follow parcel, 35 mm | Parcel remains visible and in contact with the belt |
| S03: acknowledge | 13–14 s | 313–336 | Parcel arrives and holds; receiving lamp turns green | Receiver detail, 50 mm | Green appears at arrival, never before |
| S04: result | 14–18 s | 337–432 | Completed parcel remains at the receiving station; whole system returns to view | Slow pullback, 35 mm | Last view preserves route and completed state |

Animation keys: frames 1–13 hold at intake (0.5 s); frame 313 reaches the receiver; frame 432 holds the result. Travel lasts 12.5 s (16 m, approximately 1.28 m/s). The lamp stays inactive through frame 312 and switches to green at frame 313. S03 holds for 1 s; S04 reveals the whole route with a moving camera. No unchanged establishing hold exceeds 1.5 s. These four shots demonstrate a sequence, not a seamless camera move; the cuts are intentional.

Read [camera.md](camera.md) before changing focal lengths, following offsets, or cut direction.

## 3. Establish the local setup

Run all commands from the skill root. Examples use Bash, Blender on PATH, Python 3, and ffmpeg with `libx264`. If Blender is elsewhere, replace `blender` with its executable path. `BLENDER_BIN` discovery applies to `render.sh`, not to bare `blender` commands below.

The bundled starter is a useful separate look reference:

```bash
bash scripts/render.sh town --palette pastel --preset golden --camera follow-path \
  --resolution 640x360 --frames 48 --fps 24 --samples 16 \
  --output-dir renders/town-look-v001
```

Inspect its `contact-sheet.jpg` and `render.mp4`. Its default road-following parcel is not the conveyor film below. If you want CC0 kits for later dressing, use `bash scripts/fetch_assets.sh assets`; the complete example below needs no downloads.

## 4. Author the conveyor scene with existing helpers

Read [lighting-and-color.md](lighting-and-color.md) for the intended golden-hour look. `lighting_presets.py` implements the script's supported subset; its actual preset names are `morning`, `golden`, `night`, and `snow`.

The following command writes only a new working scene. It imports the existing geometry, lighting, and camera helpers and creates four camera cuts. Keep the file versioned; use `automation-v002` for a revision instead of overwriting this one.

```bash
blender -b --factory-startup --python-exit-code 1 --python-expr "$(cat <<'PY'
from pathlib import Path
import sys
import math
import json
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path('scripts').resolve()))
from town_scene import material, cube, cylinder, primitive_house, house_colors
from lighting_presets import configure_render, apply_preset
from camera_rigs import (empty, create_camera, follow_target,
                         path_camera, focus_follow, ease_keyframes)

out = Path('_work/automation-v001').resolve()
if out.exists():
    raise RuntimeError('Choose a fresh working version; do not overwrite')
out.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
configure_render(scene, width=1920, height=1080, fps=24, samples=64)
scene.frame_start, scene.frame_end = 1, 432
apply_preset(scene, 'golden')

grass = material('Quiet sage ground', (0.28, 0.40, 0.31))
dark = material('Belt graphite', (0.08, 0.12, 0.15))
metal = material('Frame blue', (0.20, 0.37, 0.46))
cream = material('Paper and trim', (0.91, 0.86, 0.72))
amber = material('Task amber', (1.0, 0.55, 0.03))
cube('Town base', (0, 2, -0.25), (34, 30, 0.5), grass, 0.15)
for i, (x, y) in enumerate((x, y) for y in (4, 11) for x in (-10, -3.4, 3.4, 10)):
    primitive_house((x, y, 0), 0, house_colors('pastel', i),
                    snow=False, index=i, night=False)
cube('Town path', (0, 0, 0.025), (25, 1.3, 0.05), cream)
cube('Conveyor surface', (0, -6, 1.14), (18, 1.8, 0.24), dark, 0.06)
for x in (-8, -4, 0, 4, 8):
    for y in (-6.65, -5.35):
        cube('Conveyor support', (x, y, 0.51), (0.2, 0.2, 1.02), metal)
for x in (-8, 8):
    cube('Station canopy', (x, -4.8, 2.9), (2.6, 1.0, 0.25), metal, 0.06)
    for dx in (-1.15, 1.15):
        cube('Station post', (x + dx, -4.6, 1.4), (0.18, 0.18, 2.8), metal)
    bpy.ops.object.text_add(location=(x, -5.32, 2.65), rotation=(math.pi / 2, 0, 0))
    label = bpy.context.object
    label.data.body = 'INTAKE' if x < 0 else 'DONE'
    label.data.align_x = 'CENTER'
    label.data.size = 0.36
    label.data.materials.append(cream)

parcel = empty('Task parcel', (-8, -6, 1.261))
for name, loc, size, mat in (
    ('Task box', (0, 0, 0.45), (1.1, 0.85, 0.9), amber),
    ('Task tape', (0, 0, 0.905), (0.18, 0.86, 0.02), cream),
):
    obj = cube(name, loc, size, mat, 0.025)
    obj.parent = parcel
for frame, x in ((1, -8), (13, -8), (313, 8), (432, 8)):
    parcel.location = (x, -6, 1.261)
    parcel.keyframe_insert(data_path='location', frame=frame)
ease_keyframes(parcel, 'LINEAR', 'location')
focus = empty('Task focus', (0, 0, 0.45))
focus.parent = parcel

lampmat = material('Completion lamp', (0.10, 0.14, 0.12))
lamp = cylinder('Completion signal', (8, -4.6, 3.3), 0.25, 0.5, lampmat, 12)
shader = lampmat.node_tree.nodes.get('Principled BSDF')
for frame, color, strength in (
    (1, (0.10, 0.14, 0.12, 1), 0),
    (312, (0.10, 0.14, 0.12, 1), 0),
    (313, (0.12, 0.90, 0.28, 1), 2),
):
    for socket in ('Base Color', 'Emission Color'):
        shader.inputs[socket].default_value = color
        shader.inputs[socket].keyframe_insert('default_value', frame=frame)
    shader.inputs['Emission Strength'].default_value = strength
    shader.inputs['Emission Strength'].keyframe_insert('default_value', frame=frame)

ease_keyframes(lampmat.node_tree, 'CONSTANT')

center = empty('System center', (0, 1, 1))
receiver = empty('Receiver focus', (8, -6, 2))
c1 = create_camera('S01 wide', (26, -36, 25), center.location, lens=35)
c2 = create_camera('S02 follow', lens=35)
follow_target(c2, focus, offset=(3, -10, 6), start=25, end=312)
focus_follow(c2, focus, fstop=8)
c3 = create_camera('S03 arrival', (13, -16, 8), receiver.location, lens=50)
focus_follow(c3, receiver, fstop=8)
c4 = create_camera('S04 pullback', lens=35)
path_camera(c4, [(16, -20, 12), (26, -36, 25)], center, start=337, end=432)
for frame, camera in ((1, c1), (25, c2), (313, c3), (337, c4)):
    marker = scene.timeline_markers.new(camera.name, frame=frame)
    marker.camera = camera
scene.camera = c1
scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'scene.blend'))
(out / 'timing.json').write_text(json.dumps(dict(frames=432, fps=24,
    shots=[dict(id=name, first=a, last=b) for name, a, b in
           [('S01', 1, 24), ('S02', 25, 312), ('S03', 313, 336), ('S04', 337, 432)]],
    events=[13, 313], source_color=dict(display='sRGB', transfer='srgb', view='AgX')),
    indent=2) + '\n')
PY
)"
```

The belt is a static support surface with a parcel moving above it. Animated belt treads, mechanical sorting, queues, and complex physics are beyond this minimal example. Add them only when the brief needs them, using [animation.md](animation.md). Review relative scale, station clearance, lamp visibility, and the cut from follow to arrival in the preview.

## 5. Render two-second previews without retiming

Render one 48-frame excerpt around each shot at 640×360, 24 fps, 16 samples. The first and arrival excerpts include the neighboring cuts at frames 25, 313 and 337. These excerpts use the final timeline's exact frame numbers and motion speed.

Unlike `render.sh`, these commands render an already-authored scene; the wrapper's `town` mode would rebuild the starter. Use fresh directories. Read [render-and-delivery.md](render-and-delivery.md) for longer jobs and interrupted renders.

```bash
for item in S01:1:48 S02:145:192 S03:297:344 S04:361:408; do
  IFS=: read -r shot first last <<< "$item"
  dir="renders/automation-preview-v001/$shot"
  mkdir -p "$dir"
  blender -b _work/automation-v001/scene.blend --python-exit-code 1 \
    --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_x=640; s.render.resolution_y=360; s.eevee.taa_render_samples=16" \
    -s "$first" -e "$last" -o "$dir/frame_" -a
  ffmpeg -n -framerate 24 -start_number "$first" -i "$dir/frame_%04d.png" \
    -frames:v 48 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p10le,colorspace=ispace=bt709:iprimaries=bt709:itrc=srgb:irange=tv:all=bt709:range=tv:format=yuv420p" \
    -c:v libx264 -crf 20 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
    -movflags +faststart "$dir/preview.mp4"
  python3 scripts/contact_sheet.py --timing _work/automation-v001/timing.json \
    --frames-dir "$dir" --output-dir "$dir" --first "$first" --last "$last"
done
```

Every `contact-sheet.jpg` has source frame, absolute scene time and shot labels. Additional numbered 4×3 pages automatically cover missing shot endpoints and event-adjacent frames; `contact-sheet-map.json` lists their exact row-major order. Thus the arrival evidence includes frames 312, 313, 314, and the final cut includes 336, 337, 338. Header bands and any tile letterboxing are sheet padding only.

Inspect every shot's sheet with [acceptance-checklist.md](acceptance-checklist.md), then play every preview MP4. Require visible parcel clearance and contact, readable status, consistent screen direction, and intentional cuts. Add real-frame samples for unshown opening/closing poses or events; the excerpts do not cover every frame of their shots.
If any shot fails, revise the working scene under a new version and repeat the affected preview gate. Do not render the full film while preview issues remain.

## 6. Render and encode the approved full scene

Only after approval of the preview version, render that same saved scene. These commands do not rebuild the town, change the animation timing, or invoke any AI service.

```bash
mkdir -p renders/automation-final-v001/frames
blender -b _work/automation-v001/scene.blend --python-exit-code 1 \
  -s 1 -e 432 -o renders/automation-final-v001/frames/frame_ -a
ffmpeg -n -framerate 24 -start_number 1 \
  -i renders/automation-final-v001/frames/frame_%04d.png -frames:v 432 \
  -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p10le,colorspace=ispace=bt709:iprimaries=bt709:itrc=srgb:irange=tv:all=bt709:range=tv:format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -movflags +faststart renders/automation-final-v001/automation.mp4
```

Create labelled pages from the actual final frames and read the encoded MP4 metadata. Inspect both; the source sheet does not prove encoding quality.

```bash
python3 scripts/contact_sheet.py --timing _work/automation-v001/timing.json \
  --frames-dir renders/automation-final-v001/frames --output-dir renders/automation-final-v001
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_read_frames,color_space,color_transfer,color_primaries,color_range:format=duration \
  -of json renders/automation-final-v001/automation.mp4
```

Read the per-page tile map in `contact-sheet-map.json`. It includes each shot's first/middle/last poses and adjacent samples at every cut, release and receipt.
Expected file parameters: H.264, 1920×1080, `yuv420p`, 24/1 fps, 432 decoded frames, 18 seconds, matrix/primaries/transfer `bt709`, limited (`tv`) range. PNGs have the sRGB display transform baked in; the encoder converts sRGB transfer to BT.709 rather than just tagging it. These are acceptance targets; inspect the actual `ffprobe` output before reporting a pass.

## 7. Review and deliver

Review the final contact sheet against the checklist and play the entire MP4 at normal speed. Check cuts, holds, legibility, continuity, and any flicker that sampling cannot reveal. Do not claim audio, captions, or playback were checked when they were not.

Deliver the actual `automation.mp4`, its `contact-sheet.jpg` and tile map, the approved packed `scene.blend`, actual technical parameters, and any asset notices. This example uses original primitives; downloaded Kenney/Poly Haven assets must retain their separate CC0 notices. The authoring command writes `timing.json` for contact-sheet coverage. Capture Blender stdout separately if you need a `blender.log`; do not claim a log you did not capture.

For a future optional Meshy replacement, quote model count and current preview/refine credits before generation, obtain the spending approval, and use `scripts/meshy_generate.py` with the approved estimated ceiling. Review the downloaded `model.glb` with `render.sh turntable` before integration, then reopen the scene preview gate. Never embed an API key in this document or a scene file.
