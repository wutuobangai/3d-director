# Art direction for stylized low-poly explainers

Target: Blender 5.x; material node construction exercised in Blender 5.2.3 LTS.
Revision: 2026-10-27. Palettes, dimensions, and layout rules below are authored recipes.
Design a legible miniature system: every district, route, parcel, and status has a role.
Use 1 unit = 1 m, a 24 m town, 2–4 m buildings, and 0.5 m parcels as the base scale.
Keep silhouette complexity low; put detail where the camera will actually see it.

## 1. Choose one palette and assign semantic roles

Hex values here are sRGB; do not assign their normalized bytes directly to linear shader inputs.
Use approximately 60% quiet base, 25% supporting surfaces, 10% vegetation, and 5% active accents.
These proportions describe visible image area, not the count of materials or objects.
An accent can occupy only 2% of the image and still be the brightest, clearest story element.

### Palette A: warm civic automation

| Role | Hex | Application |
|---|---|---|
| Light base | `#E9E2CF` | Plaster, sidewalks, neutral UI surfaces |
| Ground | `#A7BA83` | Quiet grassy masses, not every individual leaf |
| Structure | `#496A76` | Roofs, machines, route borders |
| Deep anchor | `#253B45` | Road, window recesses, dark UI |
| Process accent | `#EAA34A` | Parcels, active machines, current route |
| Secondary signal | `#58A6A0` | Successful processing and secondary depot |
| Warm detail | `#BD7157` | Brick, benches, a few roof variants |

### Palette B: blue laboratory with coral activity

| Role | Hex | Application |
|---|---|---|
| Light base | `#E5EDF0` | Platforms, light building bodies |
| Cool midtone | `#9AB7C4` | Secondary roofs, distant districts |
| Structure | `#4F7891` | Machines and transport supports |
| Deep anchor | `#1F3448` | Roads, deep facades, log cards |
| Process accent | `#EE815F` | Current parcel and active sorter |
| Secondary signal | `#73BFA4` | Completed routes and small planted masses |
| Warm neutral | `#D3BB94` | Wood, packing material, selected pavement |

### Palette C: nocturnal indigo and amber

| Role | Hex | Application |
|---|---|---|
| Sky/base dark | `#151F37` | Background and inactive districts |
| Structure dark | `#293E5C` | Roofs, roads, platforms |
| Cool edge | `#568EA8` | Railings, lit edges, secondary roofs |
| Warm light | `#F2BF69` | Windows and current process |
| Light neutral | `#CED9D8` | Select building bodies and UI text |
| Vegetation | `#3E695F` | Foliage, subdued ground shapes |
| Alert accent | `#D97780` | One local exception or blocked route |

- Keep semantic colors stable: a blue destination remains blue after a lighting transition.
- Reserve the alert hue for a real exception; do not distribute it randomly through flowers.
- Use hue plus shape/icon/text for status; never depend on red versus green alone.
- If the whole town is green, make the parcel amber and give the roadway a cooler dark value.
- When switching from day to night, change lighting first; do not swap every surface hue.

## 2. Build a value hierarchy before decorating

Inspect display-rendered grayscale, after AgX, rather than raw shader RGB values.
Use normalized displayed brightness estimates as staging targets, not calibrated scene radiance.

| Layer | Approximate display range | Role |
|---|---|---|
| Dark anchors | 0.10–0.25 | Roads, recesses, card background |
| Ground and distant masses | 0.30–0.50 | Quiet support for the route |
| Main building bodies | 0.50–0.70 | Readable neighborhood structure |
| Active hero surface | 0.65–0.85 | Current sorter, parcel, or destination |
| Tiny highlights | 0.85–0.95 | Window cores and selective trim |

- Separate adjacent major shapes by approximately 0.12–0.20 in displayed brightness.
- The hero can be distinguished by hue, value, silhouette, movement, or isolation; use at least two.
- Keep a 0.5–1.0 m quiet zone around the hero's base in the set.
- Do not cover that quiet zone with trees, flowers, labels, and street furniture.
- Keep the far background lower contrast than the active middle ground.
- Avoid outlining every building with identical black AO; lighting should explain the planes.
- For a night shot, let inactive ground remain dark while the route is selectively illuminated.

## 3. Shape language and a scale ladder

| Element | Dimension recipe | Variation |
|---|---|---|
| Main building | 2.4 × 2.0 × 3.2 m | Width ±12%, height ±20% |
| Small service building | 1.8 × 1.6 × 2.2 m | Roof pitch 25–40 degrees |
| Landmark tower | 1.8 × 1.8 × 5.0 m | One per main district |
| Tree | Height 1.8–3.5 m; crown 0.8–1.6 m | 3 silhouettes, 4 color variants |
| Road | 2.2–3.0 m wide | Curves with radius at least 3 m |
| Sidewalk | 0.45–0.75 m wide | Keep 0.15 m clear of trunks |
| Belt | 0.8–1.2 m wide; deck height 0.7 m | Rail height 0.12–0.20 m |
| Parcel | 0.35–0.65 m long | Hero 10–20% larger than background parcels |
| Vehicle | 1.2–1.8 m long | Cabin visibly separated from cargo body |
| Streetlight | 2.2–2.8 m high | Align to road, not arbitrary world rotation |

- Use a big/medium/small grouping ratio near 1 : 0.6 : 0.3 for neighborhood masses.
- Give the hero a distinguishable roofline: tower, round tank, or taller entrance.
- Do not make every roof, tree crown, and vehicle the same visual size.
- A low-poly tree can use a 6–10 sided crown and 5–7 sided trunk.
- Use 2–3 crown masses for the hero tree; one clean mass is enough in the distance.
- Flat-shade intentional facets; smooth-shade rounded pipes where a faceted silhouette distracts.
- Use tiny bevels on manufactured edges: 0.01–0.03 m, 1–2 segments at this scale.
- Avoid bevels smaller than approximately one output pixel; they cost work without a visible result.
- Low polygon count is a silhouette decision, not a reason to leave materials and lighting unfinished.

## 4. Scatter in designed groups

- Start with 0.08–0.16 trees/m² of plantable land, not of the whole town footprint.
- Use tree-center spacing 1.3–2.0 m; accept 2–4 tree clusters separated by 3–5 m gaps.
- Use 3–7 trees per cluster, with one tall tree and smaller supporting crowns.
- Plant flower patches at 8–16 stems/m², then leave 40–60% of flower-bed area empty.
- Use flower groups of 3, 5, or 7 with radius 0.15–0.4 m; avoid a uniform dot texture.
- Streetlights are infrastructure: place every 4–6 m with position jitter at most 0.15 m.
- Keep their vertical scale within ±3%; random 20% lamp heights look broken.
- Trees can use height 0.75–1.25 times the base and width 0.85–1.15 times the base.
- Rotate tree crowns over 0–360 degrees; rotate buildings only ±3 degrees around their plot alignment.
- Keep road intersections, loading bays, and the camera travel corridor as exclusion masks.
- Maintain at least 0.5 m between a crown and the current parcel's projected silhouette.
- Use a seeded generator so a material or camera change does not reshuffle the town.
- Randomness needs constraints: preserve entrances, zoning, route widths, and believable supports.

This sampler returns candidate tree positions only; apply the resulting transforms to linked assets.
Its count is a request, not a guarantee: report the returned count if spacing prevents full placement.
For production meshes, reject crown/footprint overlap as well as center distance.

```python
import random
import math

def tree_positions(count=60, seed=42, minimum=1.5):
    rng = random.Random(seed)
    accepted = []
    for _ in range(count * 200):
        x, y = rng.uniform(-14, 14), rng.uniform(-14, 14)
        if x*x + y*y > 14*14:
            continue
        # Keep the cross-road and central process plaza clear.
        if abs(x) < 1.6 or abs(y) < 1.6 or x*x + y*y < 4*4:
            continue
        if any((x-a)**2 + (y-b)**2 < minimum**2 for a, b in accepted):
            continue
        accepted.append((x, y))
        if len(accepted) == count:
            break
    return accepted

positions = tree_positions()
variant_rng = random.Random(43)
transforms = [
    (x, y, variant_rng.uniform(0, math.tau), variant_rng.uniform(0.75, 1.25))
    for x, y in positions
]
```

Use a district-specific seed offset, such as `42 + district_index * 100`, for repeatable variety.
To create clusters, first place cluster centers, sample offsets within 1.5–2.5 m, then apply spacing.
Do not repeatedly increase count until every gap is filled; negative space is part of the composition.

## 5. Focus, guiding lines, and foreground depth

- Lead the incoming road from the lower-left third toward the hero near the right third.
- Let belts curve gently into a sorter instead of running tangent to a building silhouette.
- Keep at least 3–5 output pixels between important overlapping edges at final resolution.
- Avoid a tree trunk directly behind a parcel, chimney, clock, or status pointer.
- Put a foreground branch, roof, or pillar 1–3 m from camera for parallax.
- Foreground occlusion should cover roughly 5–15% of frame area during a reveal.
- A brief motivated wipe can reach 80–100% for 4–8 frames to conceal a cut.
- Do not leave that occluder across the destination after the reveal.
- Establish three distance layers: foreground 1–3 m, action 4–12 m, background 15–35 m.
- Use detail, contrast, and saturation to separate them; do not rely only on shallow focus.
- Give transport a clear source, intermediate station, and destination visible in sequence.
- A circular road is decoration until a moving object makes its function understandable.

## 6. Materials: quiet variation rather than featureless paint

| Surface | Roughness | Metallic | Variation recipe |
|---|---:|---:|---|
| Painted plaster | 0.70–0.85 | 0 | Broad color variation ±4–6% |
| Road asphalt | 0.85–0.95 | 0 | Low-amplitude noise at 4–10 cycles/m |
| Cardboard | 0.78–0.90 | 0 | Subtle warm mottling; printed label |
| Coated machinery | 0.40–0.60 | 0–0.15 | Narrow edge highlights, sparse panel seams |
| Bare metal rails | 0.28–0.45 | 0.8–1 | Keep reflection silhouettes simple |
| Foliage | 0.75–0.95 | 0 | 3–4 related material variants per species |
| Water | 0.15–0.30 | 0 | Broad dark/cool base; restrained reflection |

Use Object or Generated coordinates intentionally; their behavior differs under object scaling.
For comparable world-size texture detail, use a shared reference object or world-space mapping.
Keep microtexture below the strength that produces crawling pixels during movement.
Do not use full-amplitude noise directly as roughness, displacement, or base color.

The following Blender 5.2 material converts an sRGB hex swatch and makes mild broad variation.
It creates a new material; assigning it to an object is a separate art-direction choice.

```python
import bpy

def hex_linear(value):
    value = value.lstrip("#")
    channels = [int(value[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def convert(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055)**2.4
    return tuple(convert(c) for c in channels)

material = bpy.data.materials.new("Director_Plaster")
tree = material.node_tree
bsdf = tree.nodes.get("Principled BSDF")
bsdf.inputs["Roughness"].default_value = 0.76
bsdf.inputs["Metallic"].default_value = 0.0
coordinates = tree.nodes.new("ShaderNodeTexCoord")
noise = tree.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 7.0
noise.inputs["Detail"].default_value = 2.0
ramp = tree.nodes.new("ShaderNodeValToRGB")
base = hex_linear("E9E2CF")
ramp.color_ramp.elements[0].color = tuple(c * 0.94 for c in base) + (1.0,)
ramp.color_ramp.elements[1].color = tuple(min(1.0, c * 1.04) for c in base) + (1.0,)
tree.links.new(coordinates.outputs["Generated"], noise.inputs["Vector"])
tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
```

Generated coordinates make this seven noise cycles across the object's normalized bounds.
Change the mapping deliberately when a building is stretched; this is not seven cycles per meter.
New Blender 5.2 materials already have a node tree; avoid unnecessary deprecated `use_nodes` assignment.
For an earlier 5.x material without nodes, enable nodes before accessing its tree.
Source: [Principled BSDF](https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/principled.html).
Use [color management](https://docs.blender.org/manual/en/5.2/render/color_management/displays_views.html) to distinguish scene-linear values from display appearance.

## 7. UI overlays: annotate the event, preserve the world

Use a 1920 × 1080 coordinate system, origin at top left, with a 96 px horizontal safe margin.
Use a 54 px minimum vertical safe margin; expand it for the actual platform's controls/captions.
Scale these measurements by output width / 1920 for equivalent landscape layouts.
For a portrait delivery, recompose; do not center-crop a dense landscape UI automatically.

| Overlay | Placement and size | Type and spacing | Timing |
|---|---|---|---|
| Log card | x=96, y=110, w=600, h=280 | Header 34 px; body 28–32 px; line 40 px | 0.25 s enter, 2.5–4 s read |
| Hero label | 24–40 px above projected subject; w=180–300 | 30–36 px, 12–16 px inner padding | Fade over 6 frames |
| Clock | Top right, w=180, h=110; 96 px right margin | Time 42 px; secondary line 24 px | Stable anchor, discrete updates |
| Status pill | Top left; w=260–380, h=64 | 30–34 px plus 12 px status dot | Update on actual event |

- Put no more than one log card and three short labels on screen during a close explanation.
- During overview, label only active districts; show dots for inactive nodes.
- Use a dark card at 90–96% opacity over busy scenes; avoid a barely visible glass effect.
- Use light text near `#F0F3F4` on `#1F3448`; retain approximately 4.5:1 text contrast.
- Body copy: 3–4 short lines, ideally under 45 characters per line in English.
- Reveal related log rows 0.35–0.6 s apart; allow at least 2 s to read the finished card.
- Use fixed-width digits for the clock; update minutes at story beats rather than every frame.
- Leader lines: 2 px; use a 6–8 px dot; keep the line out of the hero silhouette.
- Keep anchors in screen space; project world labels and offset them to avoid collisions.
- If two labels overlap, hide the lower-priority one or move it by 24–48 px with a leader.
- For phone viewing of landscape video, simplify to 2 lines and 44–56 px type.
- Rasterize UI at final output resolution; do not enlarge a low-resolution screenshot.
- Composite UI after depth of field, motion blur, and glow.
- Store the clean picture and the UI overlay separately for editorial revisions.

## 8. Common visual failures and useful corrections

| Symptom | Correction |
|---|---|
| Rows of identical houses | Use 3 building masses, 3 roof variants, ±12% width, and irregular gaps |
| Every tree evenly spaced | Cluster 3–7 trees and preserve 3–5 m gaps |
| More detail but no clearer story | Remove decoration from the hero's 0.5–1.0 m quiet zone |
| Everything shares the same green value | Darken road, cool roofs, and reserve amber for the active parcel |
| Town appears pasted onto a flat plane | Add foreground parallax, height variation, and grounded shadows |
| Noise makes low-poly surfaces look dirty | Reduce color amplitude to ±4% and remove micro-bump |
| Clock/logs cover the route | Use screen-safe corners and switch labels off outside their event |
| Every state looks equally important | Dim inactive nodes and animate only the current process first |

Use [camera.md](camera.md) for changing scale and [lighting-and-color.md](lighting-and-color.md) for time-of-day hierarchy.
Independent upstream reading: [cc-blender-skill](https://github.com/roble3/cc-blender-skill), used for topic coverage only.
The palettes, layouts, examples, and numeric recipes here are newly authored.
