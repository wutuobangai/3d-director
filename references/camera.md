# Camera direction for stylized system explainers

Use this reference to make a camera explain a process in a miniature town.
Target: Blender 5.x; the API constructions below were exercised in 5.2.3 LTS.
Revision: 2026-10-27. Numerical recipes are authored starting points, not optical laws.
Use meters, Z up, 24 fps, and a 36 mm horizontal sensor unless a shot specifies otherwise.
Assume a 24 m town, 2–4 m buildings, 0.5 m parcels, and 1.5 m vehicles.
Scale travel distances with the set; do not scale lens focal length with the set.

## 1. Decide what the shot explains

- Write one sentence: "A parcel reaches the sorter and is sent to the blue depot."
- Choose one dominant camera action: push, follow, orbit, crane, or reveal.
- Subject motion may continue; do not add an unrelated camera flourish to every event.
- Keep a parcel moving left to right across adjacent shots until its route changes.
- Use a new angle when the viewer learns a new relationship, location, or result.
- Start a visible action in the first 0.5–1.0 s; avoid a long empty desktop introduction.
- Allow a 0.4–0.8 s reading hold after an important arrival or status change.
- A static composition is useful when the system inside it changes visibly.
- If nothing changes for more than 1.5 s, shorten the hold or stage an informative event.

## 2. Lens and framing recipes

Focal length and sensor width determine field of view; camera position determines perspective.
Moving the camera and changing the lens are different operations.
Use [Nikon's focal-length explanation](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/understanding-focal-length) for the optical distinction.

| Shot | Lens | Camera arrangement | Duration | Dominant action |
|---|---:|---|---:|---|
| Establishing town | 32–40 mm | 28–40 m from center; 30–45 degrees down | 3–5 s | 2–4 m lateral drift |
| Explain a junction | 40–55 mm | 8–14 m away; see incoming and outgoing lanes | 3–4 s | 1–2 m push |
| Follow a parcel | 35–50 mm | 2–4 m behind; 1.2–2 m above belt | 4–6 s | Match parcel travel |
| Building hero | 50–70 mm | 5–9 m away; target at facade mid-height | 3–4 s | 15–30 degree orbit |
| Mechanism detail | 65–85 mm | 1.5–3 m away; retain inlet/outlet context | 2–3 s | 0.2–0.5 m push |
| Ground-level reveal | 28–35 mm | Height 0.7–1.4 m; pass a near pillar | 3–5 s | 2–4 m lateral move |
| Overhead routing | 40–60 mm | Near vertical; leave 10% edge margin | 2–4 s | Slow pullback |
| Diagram overview | Orthographic | `ortho_scale` 26–30 m for a 24 m wide set | 2–4 s | Pan or animate scale |

- Reserve 20–24 mm for an intentional close foreground reveal; keep buildings off extreme edges.
- Avoid lenses below 20 mm for an explanatory town: edge stretching competes with the system.
- Use 85 mm only when isolation helps; compressed layers can hide route intersections.
- A shot change should alter subject size by roughly 30% or camera angle by 30 degrees.
- At fixed focal length, doubling camera distance halves projected subject size approximately.
- Horizontal field of view: `2 * atan(sensor_width / (2 * lens))`.
- At distance D, visible width near the focus plane is `D * sensor_width / lens`.
- Example: 40 mm, 36 mm sensor, D = 30 m gives approximately 27 m visible width.
- Those formulas assume a perpendicular subject plane and horizontal sensor fit.
- A 24 m town needs extra margin for tall roofs and foreground props; do not frame only its ground.

## 3. Travel, angular speed, and timing

| Move | Starting range | Timing decision |
|---|---|---|
| Town dolly | 0.4–1.2 m/s average | Cover 2–5 m in 4 s |
| Close push | 0.10–0.35 m/s average | Stop before the subject fills 70% of image height |
| Parcel follow | 0.5–1.2 m/s | Match the belt, then let the parcel gain 10–20% screen width |
| Orbit | 4–10 degrees/s | Limit total sweep to 15–40 degrees per explanation |
| Crane | 0.3–0.8 m/s vertical | Reveal the next route before the previous route leaves frame |
| UI reading drift | 0–0.15 m/s | Keep the card anchored in screen space |

- These are set-scale speeds; screen-space readability is the final constraint.
- In a reading shot, keep the hero near 2–6% of frame width/s relative to the frame.
- Brief travel can reach 10–20% width/s if there is no new text to read.
- At 24 fps, a 4 s move spans frames 1 to 97; frames 1–96 make a 4 s delivered shot.
- Use `frame = 1 + round(seconds * fps)` for event boundaries.
- Use linear interpolation for sustained mechanical movement and the middle of a long follow.
- Use easing for arrivals, starts, and deliberate stops.
- Symmetric smoothstep: `s(u) = 3*u*u - 2*u*u*u`, with `u` clamped to 0–1.
- Its peak speed is 1.5 times its average speed; reserve clearance for that faster middle section.
- Easing every waypoint to rest makes a continuous tour repeatedly hesitate.
- For continuous travel, share tangents and speed at joins; ease only the tour's ends.
- Do not add procedural shake to a precise system explainer by default.
- If a machine impact motivates shake, use 0.005–0.02 m and 0.1–0.3 degrees for 4–8 frames.

### Bundled starter camera timing

`follow-path` is a short explanatory edit: the first 25% of travel reveals the route, the middle follows the parcel, and a short receipt shot ends the film. Its length is the arrival frame plus approximately 20% of total frames, with the added hold capped at one second (25 delivered frames at 24 fps for the ten-second starter). `push-in-through-screen` prefixes a display push taking 20% of total frames, then uses the same three beats. These are deliberate cuts and a static receipt hold, not a continuous unbroken dolly. The parcel moves until receipt and then stays grounded. `timing.json` is the exact frame authority after integer rounding.
Two-second starter previews compress the route to inspect visibility; the ten-second example is retimed and requires its own pacing review. For excerpts that preserve final motion speed, use the saved 18-second scene in [workflow.md](workflow.md).

## 4. A continuous 18-second route

| Time | Dominant move | What becomes readable |
|---|---|---|
| 0–3 s | Push toward a display | The town is a model of a working system |
| 3–5 s | Continue forward through the display transition | The same junction becomes a full-screen world |
| 5–9 s | Follow one parcel | Input, transport, and destination are connected |
| 9–12 s | Curve into a shallow orbit | The sorter changes the parcel's route |
| 12–15 s | Crane up | The local action belongs to a larger network |
| 15–18 s | Pull back slowly | The system continues operating as lighting changes |

- Treat this as connected shot beats; a continuous take may change its dominant action at a beat.
- Round the follow-to-orbit join over 0.5–0.8 s; do not snap to a new target.
- Move the aim target 0.2–0.5 s before the camera needs to reveal the next destination.
- Keep the route on one side of the parcel's travel axis unless the crossing is visible.
- Let a foreground arch briefly cover a join when two spatial scales cannot coexist cleanly.
- Keep sound and parcel movement continuous through a hidden cut.
- A hidden cut is preferable to a collision, implausible acceleration, or unreadable spin.

## 5. Match cut through a screen

1. Put a render of the destination scene on a display plane, with matching aspect ratio.
2. Match the displayed viewpoint to the incoming world camera, including horizon and lens.
3. Make the screen occupy 35%, 60%, then 95–105% of frame width over 1.5–2.5 s.
4. Use the same animated scene time on the display and after the cut.
5. Cut when the bezel exits frame; retain the direction of the previous push.
6. Match subject centroid within 2% of image width and height across the cut.
7. Match the hero's apparent size within 5%; match movement direction within 10 degrees.
8. Match exposure before the cut; do not cut from a dim monitor to a bright white world.
9. For an oblique screen, rectify its corners in compositing or align the camera before the cut.
10. Do not physically drive the lens through an opaque screen plane and expect a transition.

Use a separate display render without the display itself to avoid recursive screen imagery.
Render the world once per needed frame; reuse those frames as the screen texture.
Do not copy another creator's labels, scene arrangement, or branding to obtain the effect.

## 6. Blender 5.x path rig, Track To, and focus following

This creates new named objects; run once in the intended scene.
The rig owns its path translation; animate its constraint rather than camera location as well.
The camera looks down local -Z with local Y as up.
See the official [Follow Path API](https://docs.blender.org/api/5.2/bpy.types.FollowPathConstraint.html) and [Track To API](https://docs.blender.org/api/5.2/bpy.types.TrackToConstraint.html).

```python
import bpy

scene = bpy.context.scene
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.frame_start, scene.frame_end = 1, 96

curve = bpy.data.curves.new("Director_DollyData", "CURVE")
curve.dimensions = "3D"
curve.resolution_u = 24
curve.use_path = True
curve.path_duration = 96
spline = curve.splines.new("BEZIER")
spline.bezier_points.add(2)
positions = [(0, -8, 4), (1, -6, 3), (2, -4, 2.5)]
for point, position in zip(spline.bezier_points, positions):
    point.co = position
    point.handle_left_type = "AUTO"
    point.handle_right_type = "AUTO"
path = bpy.data.objects.new("Director_Dolly", curve)
scene.collection.objects.link(path)

aim = bpy.data.objects.new("Director_Aim", None)
scene.collection.objects.link(aim)
aim.location = (0, 0, 1)

camera_data = bpy.data.cameras.new("Director_Lens")
camera = bpy.data.objects.new("Director_Camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (0, 0, 0)
camera_data.lens = 40
camera_data.sensor_width = 36
camera_data.sensor_fit = "HORIZONTAL"
camera_data.clip_start = 0.05
camera_data.clip_end = 300

follow = camera.constraints.new("FOLLOW_PATH")
follow.target = path
follow.use_fixed_location = True
follow.use_curve_follow = False
for frame, factor in [(1, 0.0), (97, 1.0)]:
    follow.offset_factor = factor
    follow.keyframe_insert(data_path="offset_factor", frame=frame)

track = camera.constraints.new("TRACK_TO")
track.target = aim
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
camera_data.dof.use_dof = True
camera_data.dof.focus_object = aim
camera_data.dof.aperture_fstop = 5.6
```

- Follow Path must precede Track To in the constraint stack, as in this construction.
- Move `aim` with the subject, or parent a separate focus empty to the subject.
- Aim at a facade's middle or parcel center, not the ground origin beneath it.
- Use f/5.6–f/8 for route explanations; try f/2.8–f/4 only for isolated mechanisms.
- For a rack focus, use a separate focus empty and move it over 8–14 frames.
- Keep the aim within the scene, away from a direction parallel to the track up axis.
- Near a vertical overhead view, use a deliberately oriented camera or a stable parent rig.
- A curve parameter is not a guarantee of perfectly constant world speed on every spline.
- For strict belt speed, use a straight path; for curved travel, resample by arc length.

## 7. Blender 5.x layered Actions and explicit easing

Blender 5.x does not expose the old `action.fcurves` collection.
Read the active slot's channel bags; avoid changing another object's slot in a shared Action.
The [Action channel-bag API](https://docs.blender.org/api/5.2/bpy.types.ActionChannelbag.html) describes this storage.

```python
def curves_for_id(id_block):
    ad = id_block.animation_data
    if ad is None or ad.action is None or ad.action_slot is None:
        return
    for layer in ad.action.layers:
        for strip in layer.strips:
            if strip.type != "KEYFRAME":
                continue
            bag = strip.channelbag(ad.action_slot)
            if bag is not None:
                yield from bag.fcurves

# Apply to this rig's two-key progress channel only.
for fc in curves_for_id(camera):
    if fc.data_path != follow.path_from_id("offset_factor"):
        continue
    first, last = fc.keyframe_points
    f0, v0 = first.co
    f1, v1 = last.co
    third = (f1 - f0) / 3.0
    for key in (first, last):
        key.interpolation = "BEZIER"
        key.handle_left_type = "FREE"
        key.handle_right_type = "FREE"
    first.handle_right = (f0 + third, v0)
    last.handle_left = (f1 - third, v1)
    fc.update()
```

These handles produce smoothstep rather than relying on default endpoint tangents.
For a multi-key camera channel, start with Bézier and `AUTO_CLAMPED` handles.
Then inspect speed at joins; auto clamping prevents overshoot but can introduce unwanted stops.
For constant mechanical travel, set each segment's key interpolation to `LINEAR` instead.
See [F-Curve properties](https://docs.blender.org/manual/en/5.2/editors/graph_editor/fcurves/properties.html).

## 8. Failure diagnosis and corrective moves

| Visible symptom | Likely cause | Concrete correction |
|---|---|---|
| Twelve thumbnails show the same aerial town | Only lens distance changes | Add one belt-height follow and one 65 mm detail |
| First several seconds look identical | Intro hold exceeds its information | Begin the push by 0.5 s; cut setup to 1.5–2 s |
| Buildings stretch at edges | Wide lens too near architecture | Change 24 to 35 mm and move back to preserve framing |
| Camera repeatedly slows at each point | Eased waypoint keys | Keep intermediate tangents continuous; ease only start/end |
| Camera clips a tree | Path checked only at keyframes | Reserve a 0.5 m corridor; inspect intermediate camera positions |
| Near geometry vanishes | Clip start too large | Use 0.03–0.05 m; do not hide collisions by shrinking it indefinitely |
| Aim rolls or flips | Up-axis singularity | Avoid crossing directly above target; use a stable parent orientation |
| Viewer loses the parcel | Camera overtakes it or changes sides | Hold 15–25% lead room; preserve travel direction |
| Route is unreadable behind blur | Aperture too wide | Increase f-stop to 5.6–8; keep focus on junction |
| Transition flashes or jumps | Screen/world timing or exposure mismatch | Match the exact event frame, scale, and brightness |

Judge a moving shot in playback, not from a contact sheet alone.
Thumbnails reveal framing repetition; they cannot prove acceleration, shake, or collision-free travel.
Use [render-and-delivery.md](render-and-delivery.md) for frame sheets and delivery checks.
