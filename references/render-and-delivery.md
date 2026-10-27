# Rendering and delivery with Blender 5.2

Target: Blender 5.2; RNA settings and command-line options checked against 5.2.3 LTS.
Revision: 2026-10-27. Commands below are reusable delivery recipes, not a claim of rendered footage.
Render an image sequence first, then encode with FFmpeg.
Use project-relative paths and a unique version directory for every changed scene.
Examples assume a 30 s film, 24 fps, frames 1–720, and an existing `town.blend`.
The commands do not require a paid service, account, or remote render farm.

## 1. Version boundary: do not confuse format selection with codec availability

Blender 5.x introduced `ImageFormatSettings.media_type` before choosing a specific format.
The legacy single assignment `image_settings.file_format = 'FFMPEG'` is not the image-sequence workflow.
Blender 5.2.3 and the official manual still support a Video media type and FFmpeg encoding.
Do not state that all Blender 5.x builds categorically removed video output.
For this skill, always render PNG frames and use external FFmpeg for the movie deliverables.
This preserves completed frames after interruption and allows different codecs without rerendering 3D.
Sources: [5.0 API changes](https://developer.blender.org/docs/release_notes/5.0/python_api/) and [5.2 output settings](https://docs.blender.org/manual/en/5.2/render/output/properties/output.html).

## 2. Resolution, frame rate, and temporal quality

| Delivery | Resolution | Frame rate | Notes |
|---|---|---:|---|
| Landscape explainer | 1920 × 1080 | 24 | Default for these references |
| Landscape smooth transport | 1920 × 1080 | 30 | Re-time all motion from seconds |
| Portrait explainer | 1080 × 1920 | 24 or 30 | Recompose camera and UI |
| Editorial master | 3840 × 2160 | Same as timeline | About 4× pixels versus 1080p |
| UI overlay | Match final picture | Match final picture | PNG RGBA, not chroma-subsampled video |

- Keep `fps_base = 1.0` for exact 24/30 fps; do not accidentally mix 24 and 23.976.
- A 30 s 24 fps delivery contains 720 frames, not 721.
- Use square pixels: `pixel_aspect_x = pixel_aspect_y = 1.0`.
- Choose frame rate before keying animation; changing only output fps changes playback duration.
- Motion blur shutter 0.25–0.35 frame is a useful start for readable moving packages.
- At 24 fps, shutter 0.35 corresponds to approximately 1/69 s of exposure.
- Disable blur on screen-space UI; composite labels after the blurred 3D image.
- Keep a clean unlabelled picture sequence if copy is likely to change during editing.

## 3. Engine and sample budgets

| Scene characteristic | EEVEE final samples | Cycles alternative | Main limitation to inspect |
|---|---:|---:|---|
| Daylight matte town | 64 | 64–96 + denoise | Tree and railing shimmer |
| Night with practicals | 96–128 | 96–160 + denoise | Shadow noise and small bright cores |
| Broad soft shadows | 96–128 | 96–128 + denoise | Jitter noise in motion |
| Glass mechanism close-up | 128 | 128–256 + denoise | Reflection/refraction stability |
| Visible fog | 96–128; volume 64–96 | 128–256 + denoise | Banding and light-cone noise |

- These are starting allocations, not promised times or quality guarantees.
- Prefer EEVEE for a matte low-poly explainer unless a concrete shot needs path tracing.
- Do not switch engines after approval without checking the resulting lighting and materials.
- Cycles denoising is not a generic switch that denoises an EEVEE render.
- EEVEE raytracing has its own reconstruction/denoising settings; inspect moving reflections for smearing.
- In Cycles, use OpenImageDenoise where available; do not assume an NVIDIA-only denoiser on every machine.
- Denoising can remove small labels and thin wires; move labels to a separate overlay.
- Sources: [EEVEE raytracing](https://docs.blender.org/manual/en/5.2/render/eevee/render_settings/raytracing.html) and [Cycles denoising](https://docs.blender.org/manual/en/5.2/render/cycles/render_settings/sampling.html).

## 4. Blender scene configuration

Set this in the intended file before saving it, or use the same assignments in a command expression.
This snippet changes settings but does not save a file or render anything by itself.
If the file has compositor File Output nodes, check their separate destinations too.

```python
import bpy

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 96
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.pixel_aspect_x = 1.0
scene.render.pixel_aspect_y = 1.0
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.frame_start, scene.frame_end = 1, 720
scene.frame_step = 1
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "16"
scene.render.image_settings.compression = 15
scene.render.image_settings.color_management = "FOLLOW_SCENE"
scene.render.filepath = "//renders/v001/frame_######"
scene.render.use_file_extension = True
scene.render.use_overwrite = False
scene.render.use_placeholder = False
scene.render.film_transparent = False
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.35
scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
```

For Cycles, choose `scene.render.engine = 'CYCLES'`, set `scene.cycles.samples = 128`,
and set `scene.cycles.use_denoising = True`; device selection depends on actual hardware support.
Do not silently fall back to CPU and retain an old GPU time estimate.
For long-term regrading, use scene-linear EXR instead of treating display-rendered PNG as raw radiance.

## 5. Background command-line rendering

Put the Blender executable on PATH or substitute its installed executable location locally.
Keep machine-specific installation paths out of a redistributable command example.
Run from the project directory; `//` paths resolve relative to the loaded blend file.
Load the file first, apply options second, and put the render action last.
Blender processes arguments in order; a later file load can overwrite earlier settings.
Use `--python-exit-code 1` so command-expression errors produce a failure status.
Source: [Blender command-line arguments](https://docs.blender.org/manual/en/5.2/advanced/command_line/arguments.html).

```bash
mkdir -p renders/v001
blender -b town.blend --python-exit-code 1 \
  --python-expr "import bpy; s=bpy.context.scene; s.render.image_settings.media_type='IMAGE'; s.render.image_settings.file_format='PNG'; s.render.use_overwrite=False; s.render.use_placeholder=False; s.frame_step=1" \
  -E BLENDER_EEVEE -o //renders/v001/frame_###### -x 1 \
  -s 1 -e 720 -a
```

This assumes the resolution, fps, color, alpha, and sample settings were saved as specified above.
The expression selects image output explicitly even if the saved file used video output.
Do not enable automatic script execution just to render an unknown downloaded blend file.
Keep the same Blender patch version and dependencies across all segments of a deliverable.

## 6. Segment rendering and interruption recovery

Divide 720 frames into three disjoint 10-second segments: 1–240, 241–480, 481–720.
Each segment keeps the original absolute scene time; do not reset animation frame numbering.
Run a segment with the same settings expression as the full render:

```bash
blender -b town.blend --python-exit-code 1 \
  --python-expr "import bpy; s=bpy.context.scene; s.render.image_settings.media_type='IMAGE'; s.render.image_settings.file_format='PNG'; s.render.use_overwrite=False; s.render.use_placeholder=False; s.frame_step=1" \
  -E BLENDER_EEVEE -o //renders/v001/frame_###### -x 1 \
  -s 241 -e 480 -a
```

- Resume an interrupted segment by issuing its same range with Overwrite disabled.
- File existence alone does not prove a valid frame; a crash may leave a truncated file.
- Disable placeholders for this single-worker workflow; zero-byte placeholders can be mistaken for finished frames.
- Before resuming, inspect existing PNGs for decodability and the expected resolution/channels.
- If a file is corrupt, move that named file to a separate quarantine directory; do not delete it.
- Render missing or quarantined frame numbers with `-f`; preserve valid existing frames.
- Example missing-frame selection, after the same settings expression and output options: `-f 287,288,410`.
- Do not run overlapping frame ranges from two processes into the same filenames.
- Bake simulations and caches before splitting; keyed motion should evaluate identically at arbitrary frames.
- If scene, lighting, materials, or compositor settings change, start `v002`; never mix versions into `v001`.
- To replace an existing whole shot, use a new output directory rather than overwriting approved frames.
- Source for Overwrite/Placeholders: [Output settings](https://docs.blender.org/manual/en/5.2/render/output/properties/output.html).

## 7. Time, storage, and headroom estimates

- Measure representative daytime, night, close-up, and fog frames at the actual final settings.
- Ignore first-frame shader compilation when estimating steady-state per-frame cost; add startup separately.
- Use the median and slow-tail time, not the fastest empty frame.
- Basic estimate: `remaining_frames * seconds_per_frame / 3600` hours.
- Safer estimate: `remaining_frames * p90_seconds_per_frame * 1.2 / 3600 + startup_hours`.
- Example only: 720 frames × 4 s/frame = 48 min; with 20% allowance, about 58 min plus startup.
- Example only: 720 × 18 s/frame = 3.6 h; with 20% allowance, about 4.3 h plus startup.
- These examples are arithmetic, not a benchmark of a specific computer.
- Increasing resolution from 1080p to UHD multiplies pixels by 4; actual time scaling depends on bottlenecks.
- Increasing samples often increases shading cost approximately proportionally, not necessarily total render time.
- Uncompressed RGB16 at 1080p is approximately 12.4 MB/frame, or 8.96 GB for 720 frames.
- RGBA16 is approximately 16.6 MB/frame, or 11.94 GB for 720 frames, before PNG compression.
- PNG compression depends on image content; reserve space for sequences, masters, and at least 20% headroom.
- A 30 s 20 Mb/s H.264 file is about 75 MB; an editing master may be much larger.

## 8. H.264 review/delivery from opaque PNGs

The bundled wrapper and complete workflow share this contract: AgX-rendered sRGB-display PNG input → explicit sRGB-transfer conversion → limited-range BT.709 H.264 (`bt709` matrix, transfer and primaries; `tv` range). `render.sh` stores actual decoded video properties in `video-metadata.json` and rejects a color/timing mismatch. These declarations do not change the scene's authored light colors.

Use `-framerate` before `-i` to establish sequence timing; `-r` alone is not a substitute.
Confirm every expected frame is decodable before encoding; image2 input may stop at a numbering gap.
The following filter converts sRGB-display PNG values to limited-range BT.709 video explicitly.
The first conversion produces high-precision YUV while preserving the source transfer function.
The colorspace step then converts sRGB transfer to BT.709; metadata tags alone cannot do that.
This uses FFmpeg's `scale` and `colorspace` filters, without requiring the optional `zscale` filter.

```bash
ffmpeg -n -framerate 24 -start_number 1 \
  -i renders/v001/frame_%06d.png -frames:v 720 \
  -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p10le,colorspace=ispace=bt709:iprimaries=bt709:itrc=srgb:irange=tv:all=bt709:range=tv:format=yuv420p" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -movflags +faststart delivery_v001.mp4
```

- CRF 18 is a quality starting point; 20–22 can serve smaller review copies.
- Use even image dimensions for yuv420p and the colorspace filter.
- `-n` refuses to overwrite an existing delivery; increment the version intentionally.
- These commands assume opaque RGB PNGs; composite transparency over the intended background first.
- If the source uses a different display transform/encoding, change input declarations, not only output tags.
- Sources: [image2 timing](https://ffmpeg.org/ffmpeg-formats.html#image2-1), [colorspace filter](https://ffmpeg.org/ffmpeg-filters.html#colorspace), and [libx264](https://ffmpeg.org/ffmpeg-codecs.html#libx264_002c-libx264rgb).

## 9. ProRes editing master and sound

Use ProRes 422 HQ for an opaque editing master; it does not retain alpha.
This uses the same color conversion with 10-bit 4:2:2 output.

```bash
ffmpeg -n -framerate 24 -start_number 1 \
  -i renders/v001/frame_%06d.png -frames:v 720 \
  -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p10le,colorspace=ispace=bt709:iprimaries=bt709:itrc=srgb:irange=tv:all=bt709:range=tv:format=yuv422p10" \
  -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  master_v001.mov
```

For final sound, mux the approved 30 s WAV with the approved picture:

```bash
ffmpeg -n -i delivery_v001.mp4 -i mix_v001.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k \
  -t 30 -movflags +faststart delivery_sound_v001.mp4
```

Check the WAV length first; `-t 30` does not create missing audio or repair synchronization.
For an editing master, use PCM audio and keep its sample rate at 48 kHz.
Source: [FFmpeg ProRes encoder options](https://ffmpeg.org/ffmpeg-codecs.html#ProRes).

## 10. Transparency and compositing handoff

- Render with `scene.render.film_transparent = True` and image `color_mode = 'RGBA'`.
- Use PNG16 for transparent plates; retain resolution, fps, numbering, and version with the plate.
- A visible background plane still renders; Film Transparent affects the world background, not mesh geometry.
- Keep an alpha sequence separate from an opaque H.264 review movie.
- H.264 yuv420p has no alpha; ProRes 422 HQ also has no alpha.
- A ProRes 4444 derivative uses `prores_ks -profile:v 4 -pix_fmt yuva444p10le`, but requires an alpha-preserving color pipeline.
- Keep PNG RGBA as the authoritative alpha delivery if that pipeline has not been verified in the receiving editor.
- PNG uses straight/unassociated alpha; verify the editor's interpretation rather than forcing premultiplied.
- Scene-linear EXR typically uses associated/premultiplied color; it is a different handoff contract.
- Inspect edges over both black and white backgrounds to detect bright/dark fringes.
- Glow and blur can extend beyond the opaque silhouette; provide a separate additive pass when needed.
- Do not bake display UI into the alpha plate if the editor needs to reposition it.

## 11. Contact sheet and actual playback acceptance

Create a 4 × 4 overview from the encoded 30 s movie, sampling every 1.875 s:

```bash
ffmpeg -n -i delivery_v001.mp4 \
  -vf "fps=8/15,scale=480:-2,tile=4x4:padding=4:margin=4" \
  -frames:v 1 contact_v001.jpg
```

For a critical shot, make a denser sheet around contact, a hidden cut, or a lighting transition.
Inspect the source frames immediately before and after the event as well as full-speed playback.
Sources: [FFmpeg fps and tile filters](https://ffmpeg.org/ffmpeg-filters.html).

| Acceptance question | Observable evidence |
|---|---|
| Does the film explain a process? | Visible trigger, transport, processing, and acknowledgment |
| Do shot sizes vary? | Overview, local follow, detail, and return to overview |
| Are there collisions or ground penetrations? | Frame-by-frame contact/camera inspection, not just thumbnails |
| Is motion smooth? | Full-speed playback across joins, turns, and handoffs |
| Are day/night/season distinct? | Contact-sheet value/source changes and continuous transition playback |
| Can labels be read? | Final-resolution playback at the intended viewing size |
| Are all frames present? | 720 decodable source PNGs with continuous indices 1–720 |
| Is the movie complete? | Decoded frame count, duration 30 s, 24 fps, correct final event |
| Is alpha usable? | RGBA plate opens and composites cleanly in the receiving editor |

Read the encoded movie's actual metadata and decoded frame count:

```bash
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=width,height,avg_frame_rate,nb_read_frames,pix_fmt,color_space,color_transfer,color_primaries,color_range:format=duration \
  -of json delivery_v001.mp4
```

An encoder exit code alone does not prove the final frame, readable text, correct color, or usable alpha.
Deliver the approved movie, editing master if requested, required image plates, and the actual settings.
State any unrendered shots, unchecked editor import, or unverified device performance explicitly.
