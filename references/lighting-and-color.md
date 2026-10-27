# Lighting and color recipes for a miniature working world

Target: Blender 5.x, with the concrete API examples exercised in 5.2.3 LTS.
Revision: 2026-10-27. All lighting values below are authored look-development starting points.
Set scale: 1 unit = 1 m; buildings 2–4 m tall; town diameter approximately 24 m.
Use AgX, an sRGB display, fixed exposure, and a neutral gray reference during setup.
Do not present these RGB tints as physically exact conversions of the listed Kelvin temperatures.

## 1. Units, directions, and color conventions

- Elevation is degrees above the horizon; azimuth is measured from +X toward +Y.
- A Sun object's local -Z is the direction light travels, toward the ground.
- Positive elevation therefore requires orienting local -Z opposite the vector toward the sun.
- Sun angle is its angular diameter, not its elevation; 3–6 degrees gives stylized soft shadows.
- Keep `normalize = True` and light `exposure = 0` when using the energy values here.
- Sun energy is W/m²; normalized Point and Area energy is W, not household bulb wattage.
- Use Kelvin mode with neutral RGB, OR the RGB tint with temperature disabled.
- The recipe RGB triples are scene-linear artistic light tints in the 0–1 range.
- Hex material colors are display sRGB; convert them before assigning shader input values.
- HDRI strength is a multiplier; different HDRIs do not share a calibrated brightness.
- Keep the chosen environment fixed while comparing Sun and fill changes.
- Do not combine a bright HDRI sun disk and a second unaligned Sun light.
- Use a soft or sunless HDRI for fill when an explicit Sun provides the key.
- Confirm units and normalization in the official [Light Objects manual](https://docs.blender.org/manual/en/5.2/render/lights/light_object.html).

## 2. Six time-of-day and weather recipes

Read each recipe as a complete lighting arrangement, not a mandatory collection of lights.
Area fills below face the town; the rim is behind the hero relative to camera.
Listed area-light wattages assume the sizes and distances given.

### Morning: readable beginnings

- Sun: elevation 18 degrees, azimuth 135 degrees, energy 1.8 W/m², angle 4 degrees.
- Sun color: 4800 K, or linear RGB `(1.00, 0.72, 0.48)`.
- HDRI: neutral dawn sky without a strong disk; 2K EXR, strength 0.22.
- Fill: 6 m disk Area, 250 W, 7 m from center, RGB `(0.55, 0.72, 1.00)`.
- Rim: 3 m disk Area, 180 W, 5 m behind hero, RGB `(1.00, 0.79, 0.55)`.
- Exposure: 0.0 EV; fog density 0.004–0.008 m⁻¹ if a dawn layer is useful.
- Keep the hero's shadow side readable; target a key-to-fill contribution near 3:1.
- Use long diagonal shadows to point toward the first active building.

### Noon: operational clarity

- Sun: elevation 65 degrees, azimuth 110 degrees, energy 2.5 W/m², angle 3 degrees.
- Sun color: 5600 K, or linear RGB `(1.00, 0.92, 0.80)`.
- HDRI: neutral bright blue sky with soft clouds; 2K, strength 0.35.
- Fill: 8 m disk Area, 180 W, 9 m away, RGB `(0.70, 0.82, 1.00)`.
- Rim: normally omit; if hero merges with ground, add 120 W over a 3 m area.
- Exposure: -0.2 EV; fog 0–0.003 m⁻¹.
- Use a 1.5:1–2.5:1 contribution ratio; avoid black under-roof patches.
- Turn off decorative window emission; keep status indicators distinguishable from daylight.

### Golden hour: achievement and dimensionality

- Sun: elevation 9 degrees, azimuth 150 degrees, energy 1.5 W/m², angle 5 degrees.
- Sun color: 3400 K, or linear RGB `(1.00, 0.48, 0.20)`.
- HDRI: low-contrast sunset sky with disk suppressed; strength 0.15.
- Fill: 6 m disk Area, 220 W, 7 m away, RGB `(0.40, 0.59, 1.00)`.
- Rim: use the Sun first; if needed, 150 W at a 2 m area behind the hero.
- Exposure: -0.1 EV; fog 0.006–0.012 m⁻¹, anisotropy 0.2.
- Target 3:1–5:1 key-to-fill contribution; protect the parcel's label from orange wash.
- Do not tint every material orange; preserve cool shadows and a neutral UI.

### Blue hour: transition into autonomous operation

- Sun: elevation 2 degrees, azimuth 170 degrees, energy 0.12 W/m², angle 6 degrees.
- Sun color: 7000 K, or linear RGB `(0.42, 0.58, 1.00)` as a deliberate cool tint.
- HDRI: post-sunset blue sky without a visible sun; strength 0.10.
- Fill: 6 m disk Area, 100 W, 7 m away, RGB `(0.30, 0.48, 1.00)`.
- Rim: 2 m disk Area, 100 W, 5 m away, RGB `(0.55, 0.72, 1.00)`.
- Practical lights: warm windows strength 2–4; streetlights 25–45 W.
- Exposure: +0.3 EV; fog 0.008–0.015 m⁻¹.
- Keep the central route about 1 stop brighter than inactive surrounding streets.

### Night: islands of work in a dark town

- Moon substitute: elevation 35 degrees, azimuth 145 degrees, Sun energy 0.04 W/m².
- Moon substitute color: 8500 K, or linear RGB `(0.24, 0.40, 1.00)`; angle 5 degrees.
- HDRI: low-contrast night sky, strength 0.015–0.035; avoid a bright horizon seam.
- Fill: 8 m disk Area, 45 W, 9 m away, RGB `(0.18, 0.30, 0.65)`.
- Rim: 2 m disk Area, 70 W, 5 m behind the hero, RGB `(0.35, 0.58, 1.00)`.
- Practical lights: windows strength 3–6; streetlights 35–65 W at 2.5 m height.
- Exposure: +0.5 EV to start; preserve dark negative space instead of lifting the whole image.
- Fog: 0.006–0.012 m⁻¹; keep streetlight halos local.
- Use warm practicals for active nodes; keep inactive buildings cooler and dimmer.
- Do not call a dimmed daytime image a night scene; change source direction and light hierarchy.

### Snowy overcast: soft mass, clear routes

- Sun substitute: elevation 40 degrees, azimuth 120 degrees, energy 0.35 W/m², angle 12 degrees.
- Sun color: 6500 K, or linear RGB `(0.80, 0.88, 1.00)`.
- HDRI: uniform overcast winter sky, strength 0.45–0.65.
- Fill: 10 m disk Area, 150 W, 10 m away, RGB `(0.75, 0.84, 1.00)`.
- Rim: normally omit; use a 100 W cool area only if a roof loses silhouette.
- Exposure: -0.4 EV; fog 0.004–0.010 m⁻¹.
- Snow material: sRGB `#DCE6E8`, roughness 0.80–0.95; avoid white `(1, 1, 1)` everywhere.
- Keep roads 2–3 stops below snow highlights; retain warm windows for scale.
- Place snow on upward-facing surfaces; do not recolor vertical walls white indiscriminately.

### Bundled starter implementation

The four CLI presets are authored for the larger ring-road set; the six recipes above are starting arrangements for custom scenes, not identical CLI parameter tables.
`morning` uses a 32° Sun, 2.0 W/m², RGB (1, .86, .68); `golden` uses a 9° Sun, 2.8 W/m², RGB (1, .42, .12), with cool sky/bounce fill and long shadows. Compare with the **same palette, seed and camera**; daylight ground and house colors do not change between morning and golden.
`snow` separates bright roof caps (#EDF4F4), blue mid-value ground (#B3C6D1), dark road, and darker distant hills (#647E93). Night adds a local courier worklight to preserve the parcel label while the town stays dark.

## 3. Explicit Sun orientation and light tint

The following example implements the morning Sun without relying on Euler-angle guesses.

```python
import bpy
import math
from mathutils import Vector

scene = bpy.context.scene
sun_data = bpy.data.lights.new("Director_SunData", "SUN")
sun = bpy.data.objects.new("Director_Sun", sun_data)
scene.collection.objects.link(sun)
elevation = math.radians(18)
azimuth = math.radians(135)
toward_sun = Vector((
    math.cos(elevation) * math.cos(azimuth),
    math.cos(elevation) * math.sin(azimuth),
    math.sin(elevation),
))
sun.rotation_euler = (-toward_sun).to_track_quat("-Z", "Y").to_euler()
sun_data.normalize = True
sun_data.exposure = 0
sun_data.energy = 1.8
sun_data.angle = math.radians(4)
sun_data.use_temperature = False
sun_data.color = (1.00, 0.72, 0.48)
sun_data.use_shadow = True
sun_data.use_shadow_jitter = True

# Alternative color mode: use these instead of the recipe RGB tint.
# sun_data.color = (1, 1, 1)
# sun_data.use_temperature = True
# sun_data.temperature = 4800
```

Set an Area fill's `shape = 'DISK'`, `size = 6`, `energy = 250`, and `normalize = True`.
Aim its local -Z at the town center with the same `to_track_quat('-Z', 'Y')` method.
If the entire scene is scaled by k, scale point/area distances by k and power by k².
Keep Sun energy unchanged under this geometric scaling.

## 4. EEVEE 5.2 baseline: shadowing, AO, and volumes

The [5.0 API release notes](https://developer.blender.org/docs/release_notes/5.0/python_api/) identify renamed and removed legacy settings.
Use `BLENDER_EEVEE` in 5.x; do not paste the older `BLENDER_EEVEE_NEXT` identifier.
The old `use_gtao` switch is gone; use Fast GI for scene-wide approximate occlusion.

```python
scene.render.engine = "BLENDER_EEVEE"
eevee = scene.eevee
eevee.taa_render_samples = 64
eevee.taa_samples = 16
eevee.use_shadows = True
eevee.shadow_pool_size = "1024"
eevee.shadow_ray_count = 2
eevee.shadow_step_count = 8
eevee.use_raytracing = True
eevee.use_fast_gi = True
eevee.fast_gi_method = "AMBIENT_OCCLUSION_ONLY"
eevee.fast_gi_distance = 1.2
eevee.fast_gi_thickness_near = 0.10
bpy.context.view_layer.eevee.ambient_occlusion_distance = 0.5
eevee.volumetric_tile_size = "8"
eevee.volumetric_samples = 64
eevee.use_volumetric_shadows = True
```

- AO darkens contacts; it does not replace a fill source or supply colored bounce light.
- `ambient_occlusion_distance` on the view layer controls AO-related output; it is not the old enable switch.
- Increase render samples to 96–128 for noisy moving shadows before inflating every setting.
- Shadow pool 1024 means a memory pool choice, not a per-light 1024-pixel shadow map.
- On a constrained GPU, start with 512 and fewer shadow-casting practical lights.
- If shadows break into blocks or report pool exhaustion, reduce distant shadow casters first.
- Jitter improves soft-light shadows at a cost; keep it on the key, not every distant lamp.
- Use Fast GI `GLOBAL_ILLUMINATION` only when the scene benefits from approximate bounce light.
- Screen-space GI can change near frame edges; provide stable fill/probes for critical surfaces.
- Blender 5.2 changed Fast GI and removed its old far-thickness control.
- Recheck 5.1 looks in 5.2 rather than forcing removed properties back into a script.
- Sources: [raytracing manual](https://docs.blender.org/manual/en/5.2/render/eevee/render_settings/raytracing.html), [5.2 EEVEE changes](https://developer.blender.org/docs/release_notes/5.2/eevee/), and [light shadow behavior](https://docs.blender.org/manual/en/5.0/render/eevee/light_settings.html).

## 5. Bloom and fog glow in the 5.2 compositor

There is no legacy `scene.eevee.use_bloom` render switch.
Use a compositor Glare node, not brighter emission as a substitute for the halo.
Blender 5.0 made the scene compositor a separate node group and replaced Composite with Group Output.
In 5.2, Glare options are input sockets; old `glare_type`, `threshold`, and integer `size` examples are outdated.
This construction creates and assigns a new compositor; merge its nodes into an existing pipeline if present.

```python
tree = bpy.data.node_groups.new("Director_Glow", "CompositorNodeTree")
scene.compositing_node_group = tree
tree.interface.new_socket(
    name="Image", in_out="OUTPUT", socket_type="NodeSocketColor"
)
layers = tree.nodes.new("CompositorNodeRLayers")
layers.scene = scene
glow = tree.nodes.new("CompositorNodeGlare")
glow.inputs["Type"].default_value = "Fog Glow"
glow.inputs["Quality"].default_value = "High"
glow.inputs["Threshold"].default_value = 1.5
glow.inputs["Strength"].default_value = 0.15
glow.inputs["Size"].default_value = 0.08
output = tree.nodes.new("NodeGroupOutput")
tree.links.new(layers.outputs["Image"], glow.inputs["Image"])
tree.links.new(glow.outputs["Image"], output.inputs["Image"])
```

- For broad bloom, set Type to `Bloom`; for restrained practical lights, start with `Fog Glow`.
- Size 0.08 is a relative image-scale setting, not the old integer quality/size exponent.
- Use threshold 1.2–2.0 and strength 0.08–0.25; preserve the visible core of windows.
- Apply UI after scene glow so text does not inherit halos.
- For transparent delivery, provide glow separately when the compositing application needs additive light.
- Sources: [Glare node](https://docs.blender.org/manual/en/5.2/compositing/types/filter/glare.html) and [compositor migration](https://developer.blender.org/docs/release_notes/5.0/migration/compositor_migration/).

## 6. Bounded fog rather than a white world

- Use a closed volume box approximately 36 × 36 × 10 m around the town.
- Start density at 0.008 m⁻¹, anisotropy 0.2, and neutral-cool scattering color.
- Approximate straight-path transmittance is `exp(-density * distance)` for uniform extinction.
- At density 0.008 over 20 m, transmittance is approximately 0.85; at 0.05 it is only 0.37.
- This explains why a seemingly small density increase can erase the town.
- Use `ShaderNodeVolumePrincipled`, its `Density` and `Anisotropy` inputs, and Material Output `Volume`.
- Do not connect this volume shader to Material Output `Surface`.
- Keep fog density stable through a shot unless weather change is the point of that shot.
- Use tile size 8 / 64 samples first; try 4 / 96 only for a visible banding problem.
- If lamp cones dominate, reduce density or light volume contribution before raising exposure.

## 7. Windows, streetlights, and HDRI implementation

- Window material: Principled BSDF `Emission Color` warm linear `(1.0, 0.45, 0.16, 1)`.
- Set `Emission Strength` to 3–6 at night and 0 during daytime.
- Emission makes a surface bright; reliable EEVEE room spill needs actual lights or an appropriate GI setup.
- Put a 10–25 W area light behind a cluster of hero windows, not one inside every distant pane.
- Streetlight: Point light at 2.5 m, 35–65 W, radius `shadow_soft_size = 0.20` m.
- Place the light 0.10–0.20 m below its shade to prevent the shade from blocking all illumination.
- Space lamps 4–6 m along main routes; alternate sides only when the street design supports it.
- Enable shadows on nearby hero lamps; disable them on tiny background lamps if the image permits.
- Turn windows on in 3–5 groups staggered by 3–6 frames; avoid one-frame global switching.
- Load a licensed EXR through `ShaderNodeTexEnvironment` into World Background `Color`.
- Use `bpy.data.images.load(bpy.path.abspath('//assets/sky.exr'), check_existing=True)` after the asset exists.
- The asset path is project-relative; choose a redistribution-compatible license before shipping the asset.
- Rotate the environment around Z; align its brightest patch with the explicit Sun or use a sunless sky.
- Use 1K for a blurred fill environment, 2K for this town, and 4K only for visible reflections/background detail.

## 8. AgX exposure and diagnostic order

```python
scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
```

AgX compresses highlights; exposure multiplies scene values by `2**EV` before display rendering.
Use [Displays and Views](https://docs.blender.org/manual/en/5.2/render/color_management/displays_views.html) for the transform behavior.
Keep these settings with the render; PNG output has the display appearance baked in.
Do not apply AgX a second time to those PNGs in the editor.

| Problem | First adjustment | Avoid |
|---|---|---|
| Daytime shadows unreadable | Add 0.5 stop of fill contribution | Raising all material base colors |
| Snow clipped and featureless | Lower exposure 0.3 EV, reduce snow albedo | Dark AO outlines around every flake |
| Night looks like blue daytime | Lower environment, isolate warm practicals | Only changing world hue |
| Halos hide window divisions | Lower glow strength to 0.10 | Making all emission surfaces dim |
| Contact areas look dirty | Reduce Fast GI distance toward 0.5 m | Increasing AO to invent volume |
| Fog erases routing | Halve density and reduce light volume contribution | Raising global contrast to compensate |
| Golden hour turns everything orange | Cool the fill, retain material variety | An orange color overlay over the final image |

Change one lighting cause at a time: source direction, key/fill, practicals, fog, then glow.
Keep daylight and night recognizably different in both source placement and value hierarchy.
