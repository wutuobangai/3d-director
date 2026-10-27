# Animation direction for parcels, machines, and miniature towns

Target: Blender 5.x; keyed properties and path constraints exercised in 5.2.3 LTS.
Revision: 2026-10-27. Timing recipes below are authored examples at 24 fps.
Use meters and seconds; convert each event boundary with `1 + round(seconds * fps)`.
Animate a causal chain: request arrives, system reacts, parcel travels, destination acknowledges.
Movement should reveal what changed and why; looping traffic alone does not explain automation.

## 1. Apply all twelve principles with a restrained system vocabulary

The historical foundation is Lasseter's [1987 paper on traditional animation in 3D](https://www.cs.cmu.edu/afs/cs/academic/class/15462-f13/www/lec_slides/Lesseter.pdf).
The following applications and numbers are original recipes for this explainer format.

| Principle | Practical application | Starting recipe |
|---|---|---|
| Squash and stretch | Soft packaging or a stylized robot reacts to impact | 5–12% deformation for 2–4 frames |
| Anticipation | Sorter arm prepares before redirecting a box | Pull back 5–10 degrees over 4–6 frames |
| Staging | Only one important process changes at a time | Give the trigger a 0.4–0.7 s clear window |
| Straight ahead / pose to pose | Design event poses, then add flowing ambient motion | Block start/contact/result; add foliage later |
| Follow-through / overlapping action | Label, antenna, or suspension settles after body stops | Delay 2–4 frames, settle over 8–12 frames |
| Slow in / slow out | Start or finish a deliberate movement | Use 15–25% of travel time for each ramp |
| Arcs | Robot arm or parcel handoff follows a readable arc | Lift 0.2–0.5 m across a 0.8–1.5 m handoff |
| Secondary action | Status lamp acknowledges a completed delivery | Pulse 3–5 frames after contact, not before |
| Timing | Weight and urgency differ | Heavy gate 18–28 frames; light flap 6–10 frames |
| Exaggeration | Make routing change visible at overview scale | Enlarge hero parcel 10–20%, pause 6 frames at branch |
| Solid drawing / form | Preserve convincing volume, support, and silhouette | Keep wheels grounded; retain clear gap under robot arm |
| Appeal | Give each functional object a memorable readable design | One silhouette, one accent, one characteristic motion |

- Use squash on soft or intentionally cartoon objects, not on rigid steel buildings by default.
- If stretching Z to s, use X and Y near `1 / sqrt(s)` to approximately preserve volume.
- A wall that bends without setup reads as a modeling error rather than appealing animation.
- The main machine action should have larger amplitude and clearer timing than background motion.
- Keep vegetation sway near 1–3 degrees and stagger phase; avoid a synchronized forest dance.
- Secondary motion should stop or become quieter when new text needs attention.

## 2. Pop-in, rise, and drop recipes

Use an origin at the ground/contact point for growth and squash.
If the model origin is central, parent it to a ground-level empty and animate that empty.
Apply these scale multipliers to the asset's existing scale, not blindly to a non-unit object.
Do not apply transforms after animation in an attempt to repair its pivot.

### Scale pop: light, graphic arrival, 0.75 seconds

| Relative frame | Scale multiplier | Meaning |
|---:|---|---|
| 0 | `(0.001, 0.001, 0.001)` | Effectively absent without a singular zero scale |
| 6 | `(0.90, 0.90, 1.05)` | Fast arrival with slight vertical stretch |
| 10 | `(1.06, 1.06, 0.90)` | First overshoot/compression |
| 14 | `(0.99, 0.99, 1.03)` | Small recovery |
| 18 | `(1, 1, 1)` | Settled |

Use this for a new small station or package, not every tree in a forest simultaneously.
Stagger a group by 2–4 frames; cap a district reveal at roughly 1.5–2.5 s.
For rigid architecture, use uniform scale overshoot at 1.04 rather than squash.

### Rise from ground: construction or activation, 1.0–1.25 seconds

- Put the asset base 0.6–1.2 m below ground initially.
- Rise to base height +0.05 m by frame 20, settle at base height by frame 28.
- Keep the bottom hidden with the ground or a designed platform; do not expose an open underside.
- Start a ring or dust accent 2 frames after emergence; fade it over 10–14 frames.
- For a rigid building, use no deformation or at most 2–3% uniform overshoot.
- Shift the camera's attention to the emerging building before motion starts.

### Drop and bounce: parcel arrival, about 1.1 seconds (26 frames at 24 fps)

- Drop from 1.2 m; physical free fall takes approximately `sqrt(2*1.2/9.81) = 0.49 s`.
- At 24 fps, first contact is around 12 frames after release.
- A stylized box can rebound 0.18 m, then 0.04 m; reduce bounce height each time.
- Use roughly 9 frames for the first full rebound and 4 for the second; settle by frame 26.
- Contact squash: 1–2 frames near `(1.06, 1.06, 0.89)` for a soft package.
- For a rigid parcel, use a 2–4 degree tilt and a tiny translation instead of visible squash.
- Gravity accelerates the descent; a symmetric ease-in-out makes a falling box float.
- Set ballistic position keys per frame or use carefully shaped tangents between contacts.
- Insert exact contact frames; do not let a smooth tangent push the box below its support.

## 3. A reusable Blender 5.x entrance

This function operates on an existing object's scale and inserts keyframes only.
Call it on a ground-pivot empty for a complex assembled model.

```python
import bpy

def scale_pop(obj, start=1):
    base = tuple(obj.scale)
    poses = [
        (0, (0.001, 0.001, 0.001)),
        (6, (0.90, 0.90, 1.05)),
        (10, (1.06, 1.06, 0.90)),
        (14, (0.99, 0.99, 1.03)),
        (18, (1.0, 1.0, 1.0)),
    ]
    for offset, multiplier in poses:
        obj.scale = tuple(a*b for a, b in zip(base, multiplier))
        obj.keyframe_insert(data_path="scale", frame=start + offset)

def curves_for_id(id_block):
    ad = id_block.animation_data
    if ad is None or ad.action is None or ad.action_slot is None:
        return
    for layer in ad.action.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                bag = strip.channelbag(ad.action_slot)
                if bag is not None:
                    yield from bag.fcurves

# Example, after choosing the intended asset:
# scale_pop(bpy.data.objects["ParcelRoot"], start=25)
# for fc in curves_for_id(bpy.data.objects["ParcelRoot"]):
#     if fc.data_path == "scale":
#         for key in fc.keyframe_points:
#             key.interpolation = "BEZIER"
#             key.handle_left_type = "AUTO_CLAMPED"
#             key.handle_right_type = "AUTO_CLAMPED"
```

Auto-clamped handles keep explicit overshoot poses from gaining accidental extra extrema.
For a precisely designed two-key ease, use the flat-handle construction in [camera.md](camera.md).
For property animation, key the owning data block: object location, light data energy, or shader socket value.
Avoid the removed `action.fcurves` API; use the object's active Action slot and channel bags.

## 4. Conveyor motion and parcel spacing

- Belt travel speed: 0.6–1.0 m/s; start at 0.8 m/s for a 0.5 m parcel.
- Parcel center spacing: 1.0–1.4 m; at 0.8 m/s, arrivals are 1.25–1.75 s apart.
- Set parcel bottom at deck height +0.01 m; make deck and rail geometry consistent.
- Use the same velocity for belt texture/slats and parcel travel to avoid visible sliding.
- Belt roller angular speed is `v / r` radians/s; at v=0.8 and r=0.12, approximately 382 degrees/s.
- Keep rotating geometry simple; fine evenly spaced stripes can alias or appear to reverse.
- Use linear path progress during cruising, with 0.2–0.35 s acceleration ramps at start/stop.
- A 6 m straight belt at 0.8 m/s takes 7.5 s from center entry to center exit.
- A package half-length must clear the endpoint before disappearing or transferring.
- Cover recycle points inside a depot or behind a foreground occluder; never teleport in open view.

For an existing path and parcel root, attach a Follow Path constraint as follows.
The root's forward axis is local +X, up is +Z, and its local location starts at zero.
For a strict constant-speed example, `BeltPath` must be a straight path with applied object scale.

```python
parcel = bpy.data.objects["ParcelRoot"]
path = bpy.data.objects["BeltPath"]
parcel.location = (0, 0, 0)
follow = parcel.constraints.new("FOLLOW_PATH")
follow.target = path
follow.use_fixed_location = True
follow.use_curve_follow = True
follow.forward_axis = "FORWARD_X"
follow.up_axis = "UP_Z"
for frame, factor in [(1, 0.0), (181, 1.0)]:
    follow.offset_factor = factor
    follow.keyframe_insert(data_path="offset_factor", frame=frame)
for fc in curves_for_id(parcel):
    if fc.data_path == follow.path_from_id("offset_factor"):
        for key in fc.keyframe_points:
            key.interpolation = "LINEAR"
```

Use 180 frame intervals, not 180 inclusive frame numbers, for the 7.5 s traversal.
For curved paths, progress parameterization may not equal distance: sample and remap by arc length.
At a branch, transfer between tangent-aligned paths or use one continuous route per destination.
Do not add two active full-strength path constraints and expect automatic route switching.
Give each parcel its own timing; do not accidentally edit a shared Action slot for the whole fleet.

## 5. Vehicles and machine follow-through

- Vehicle cruise: 1.0–2.0 m/s in the miniature; choose 1.2 m/s for explanatory follows.
- Curve radius: at least 2–3 times vehicle length for a calm delivery route.
- Slow to 0.4–0.7 m/s through tight turns; keep body roll within 1–3 degrees.
- Wheel rotation in radians is traveled distance / wheel radius; integrate variable speed.
- Keep wheels on the ground; animate body suspension separately from the path root.
- Suspension reaction: 0.02–0.05 m vertical, 2–3 frame lag, 8–12 frame settle.
- A sorter arm can anticipate -8 degrees for 5 frames, sweep +35 degrees for 10 frames, settle 8 frames.
- A hanging tag can lag by 3 frames and swing ±6 degrees, then ±2 degrees, then stop.
- An indicator pulse can peak at 1.25 times normal brightness for 4 frames and settle over 8.
- Offset background vehicles by 1–3 s; avoid every object turning or stopping simultaneously.
- Keep the hero route unobstructed for at least 0.5 s around a key transfer.

## 6. Day-to-night transition over six seconds

Treat lighting, windows, sky, and clock as one story event with staggered components.
Use the recipes in [lighting-and-color.md](lighting-and-color.md); do not only animate exposure.

| Time within transition | Lighting / material action | System action |
|---|---|---|
| 0–1.5 s | Lower Sun elevation 18 to 9 degrees; energy 1.8 to 1.0 | Parcels keep the same speed |
| 1.5–3 s | Reduce warm Sun toward 0.12; cool environment | Clock advances to evening |
| 2.5–4 s | Window groups fade on over 10–16 frames each | Status shows continued processing |
| 3.5–5 s | Streetlights fade to 45 W; cool rim rises | Vehicle reaches the same depot |
| 5–6 s | Warm Sun energy reaches 0; separate moon light reaches 0.04 | One final receipt event confirms continuity |

- Use separate Sun and moon lights; do not rotate one luminous source through the ground.
- Crossfade world color/strength over the same beat; align two HDRIs if crossfading environments.
- Keep camera exposure fixed first; use a gradual correction of at most 0.5 EV if necessary.
- Interpolate energy and color smoothly; abrupt switches should be motivated by a power event.
- To key a Point light: `lamp.data.keyframe_insert(data_path='energy', frame=frame)`.
- To key emission: set the Principled `Emission Strength` socket, then key its `default_value`.
- Key the actual node socket; a material's viewport display color does not animate its rendered emission.
- Avoid blending Euler rotations through a wraparound discontinuity; choose a continuous angle range.

## 7. Season change without uncontrolled simulation

- Autumn over 3–4 s: shift foliage materials toward muted amber, ochre, and rust in 3 groups.
- Keep 20–30% evergreen vegetation unchanged to preserve structure and contrast.
- Blend color-ramp colors or material mix factors; do not assign a new material every frame.
- Snow over 4–6 s: reveal roof caps and ground patches with a material/geometry mask.
- Roof caps: thickness 0.02–0.06 m with 0.03–0.08 m overhang, matching the roof surface.
- Grow accumulation from 0 to 1 using a continuous mask, not uniform global mesh scaling.
- Use a few drifting snow particles only if they remain readable; accumulation carries the seasonal change.
- For loops, stagger particle phases and hide births/deaths outside frame or in low-contrast regions.
- Keep roads and conveyor tops cleared enough to preserve the route's function.
- Update fog, sky, Sun softness, and practical lighting as described in the snowy lighting recipe.
- Avoid one-frame visibility changes during motion blur; use a designed cut or smooth material reveal.
- Bake any required simulation before distributing frames across workers; keyed animation is simpler here.

## 8. A concrete 30-second explanatory timeline

| Seconds | Frames at 24 fps | Story / motion | Camera |
|---|---|---|---|
| 0–2 | 1–48 | One request appears on display; parcel source activates | Short push |
| 2–4 | 49–96 | Match through display into the junction | Continue push |
| 4–8 | 97–192 | Parcel enters belt; destination becomes apparent | Follow |
| 8–11 | 193–264 | Sorter anticipates, redirects, settles | Detail push |
| 11–14 | 265–336 | Log acknowledges the actual routing result | Near-static reading view |
| 14–18 | 337–432 | Vehicle carries parcel to depot | Side follow |
| 18–24 | 433–576 | Day becomes night; processing continues | Slow crane |
| 24–27 | 577–648 | Snow/season change demonstrates persistence | Stable overview |
| 27–30 | 649–720 | Final parcel receipt; active network remains visible | Gentle pullback |

Frame 721 is the 30 s boundary; it need not be included in a 720-frame delivery.
Leave 6–12 frame editorial handles outside cut ranges when the project requires them.
Move or omit a season beat if it adds no meaning to the narrated process.
Synchronize contact and acknowledgments to actual on-screen events, not arbitrary clock ticks.
Use a 0.2–0.4 s lead for anticipation and a 0.2–0.5 s lag for acknowledgment.

## 9. Motion faults and concrete repairs

| Symptom | Repair |
|---|---|
| Parcel floats into a landing | Use gravity-shaped descent and exact contact frames |
| Parcel sinks below belt | Fix pivot/contact offset and clamp contact tangents |
| Everything eases to a stop on the belt | Use linear cruise; keep easing at deliberate starts/stops |
| Follow camera hides routing | Let the parcel lead and widen at the branch |
| Every object bounces identically | Limit overshoot to soft/graphic assets; vary mass timing |
| Town is lively but incomprehensible | Sequence trigger, transport, processing, receipt |
| Night transition looks like a blue filter | Change practicals, source hierarchy, sky, and shadows |
| Season changes in one frame | Animate material/accumulation masks over 3–6 s |
| Ambient loops synchronize | Seed phase offsets and use different 3–7 s loop lengths |

Watch full-speed playback to judge timing and overlap; contact sheets show only sampled poses.
Frame-by-frame inspection is necessary around transfers, contacts, constraint handoffs, and hidden cuts.
Source for interpolation mechanics: [Blender F-Curve properties](https://docs.blender.org/manual/en/5.2/editors/graph_editor/fcurves/properties.html).
