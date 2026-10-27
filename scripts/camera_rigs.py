"""Reusable Blender 5.x camera rigs. Angles are radians; frames are inclusive.

Use inside Blender: import camera_rigs as rigs. No operators require a UI.
Created 2026-10-27 by Codex.
"""

import math

import bpy
from mathutils import Vector


def empty(name, location=(0, 0, 0), scene=None):
    scene = scene or bpy.context.scene
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.location = location
    return obj


def aim_at(obj, point):
    """Orient a camera/light toward a world-space point."""
    direction = Vector(point) - obj.location
    if direction.length_squared:
        obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return obj


def create_camera(name='Camera', location=(30, -40, 25), target=(0, 0, 1),
                  lens=35, scene=None):
    scene = scene or bpy.context.scene
    obj = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scene.collection.objects.link(obj)
    obj.location = location
    # 2026-10-27 Codex: stable horizontal framing for screen match cuts.
    obj.data.lens = lens
    obj.data.sensor_fit = 'HORIZONTAL'
    obj.data.clip_start = 0.01
    obj.data.clip_end = 10000
    aim_at(obj, target)
    scene.camera = obj
    return obj


def track_target(camera, target):
    """Continuously aim at an object (including its evaluated animation)."""
    constraint = camera.constraints.new('TRACK_TO')
    constraint.name = 'Director target tracking'
    constraint.target = target
    constraint.track_axis = 'TRACK_NEGATIVE_Z'
    constraint.up_axis = 'UP_Y'
    return constraint


def ease_keyframes(obj, interpolation='BEZIER', data_path=None):
    """Set interpolation in both layered Blender 5.x and legacy actions.

    AUTO_CLAMPED handles prevent location overshoot. Use LINEAR for loops
    and densely baked motion; BEZIER provides ease-in/ease-out at endpoints.
    """
    animation = obj.animation_data
    if not animation or not animation.action:
        return
    action = animation.action
    if hasattr(action, 'layers') and action.layers:
        curves = [curve for layer in action.layers for strip in layer.strips
                  for bag in strip.channelbags
                  if bag.slot_handle == animation.action_slot_handle
                  for curve in bag.fcurves]
    else:
        curves = list(getattr(action, 'fcurves', []))
    for curve in curves:
        if data_path is not None and curve.data_path != data_path:
            continue
        for key in curve.keyframe_points:
            key.interpolation = interpolation
            if interpolation == 'BEZIER':
                key.handle_left_type = 'AUTO_CLAMPED'
                key.handle_right_type = 'AUTO_CLAMPED'


def path_motion(obj, points, start=1, end=120, easing=True):
    """Animate through ordered world-space points at equally spaced times.

    Intermediate points form a smooth Bezier route when easing=True.
    Use enough waypoints to describe curved routes without corner cutting.
    Returns the animated object; also works for lights and empty targets.
    """
    if len(points) < 2 or end <= start:
        raise ValueError('A path needs two points and end > start')
    for index, point in enumerate(points):
        frame = start + (end - start) * index / (len(points) - 1)
        obj.location = point
        obj.keyframe_insert(data_path='location', frame=frame)
    ease_keyframes(obj, 'BEZIER' if easing else 'LINEAR', 'location')
    return obj


def path_camera(camera, points, target, start=1, end=120, easing=True):
    """Move a camera along a route while continuously tracking a target."""
    path_motion(camera, points, start, end, easing)
    track_target(camera, target)
    return camera


def orbit_camera(camera, target, radius=30, height=18, start=1, end=120,
                 start_angle=-math.pi / 2, angle=2 * math.pi, easing=False):
    """Bake an exact circular orbit; end+1 closes a full-turn seamless loop.

    Target translation is evaluated per frame, so moving subjects work too.
    """
    if radius <= 0 or end <= start:
        raise ValueError('Orbit needs positive radius and end > start')
    scene = bpy.context.scene
    original = scene.frame_current
    for frame in range(start, end + 2):
        scene.frame_set(frame)
        t = (frame - start) / (end - start + 1)
        if easing:
            t = t * t * (3 - 2 * t)
        a = start_angle + angle * t
        center = target.matrix_world.translation
        camera.location = center + Vector((radius * math.cos(a),
                                            radius * math.sin(a), height))
        camera.keyframe_insert('location', frame=frame)
    ease_keyframes(camera, 'LINEAR', 'location')
    track_target(camera, target)
    scene.frame_set(original)
    return camera


def follow_target(camera, target, offset=(8, -12, 7), start=1, end=120):
    """Bake a world-space offset follow, retaining parented target motion."""
    if end < start:
        raise ValueError('Follow needs end >= start')
    scene = bpy.context.scene
    original = scene.frame_current
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        camera.location = target.matrix_world.translation + Vector(offset)
        camera.keyframe_insert('location', frame=frame)
    ease_keyframes(camera, 'LINEAR', 'location')
    track_target(camera, target)
    scene.frame_set(original)
    return camera


def focus_follow(camera, target, fstop=5.6):
    """Make physical depth of field follow a moving object or focus empty."""
    if fstop <= 0:
        raise ValueError('Aperture f-stop must be positive')
    camera.data.dof.use_dof = True
    camera.data.dof.focus_object = target
    camera.data.dof.aperture_fstop = fstop
    camera.data.dof.aperture_blades = 8
    return target
