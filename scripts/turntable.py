"""Center any GLB, fit its full rotating bounds, render one 360-degree turn.

  blender -b --python-exit-code 1 -P turntable.py -- \
    --glb ./model.glb --output-dir ./renders/model --frames 120 --fps 30

Output is a PNG sequence in Blender 5.x. render.sh also creates an MP4
and 4x3 contact sheet. Existing output is never overwritten.
Created 2026-10-27 by Codex; adapted from the team's original turntable.
"""

import argparse
import math
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Vector

from camera_rigs import create_camera, empty, ease_keyframes, focus_follow
from lighting_presets import PRESETS, apply_preset, configure_render
from town_scene import material, cylinder, positive, resolution, prepare_output, save_and_render


def render_turntable(args):
    source = Path(args.glb).expanduser().resolve()
    if not source.is_file() or source.suffix.lower() != '.glb':
        raise ValueError('--glb must point to an existing .glb file')
    started = time.monotonic()
    output = prepare_output(args.output_dir)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    scene.name = 'GLB turntable'
    imported = list(scene.objects)
    # Freeze embedded animation and exclude imported lighting/cameras.
    for obj in imported:
        obj.animation_data_clear()
        if obj.type in {'LIGHT', 'CAMERA'}:
            obj.hide_render = True
        if obj.type == 'MESH' and obj.data.shape_keys:
            obj.data.shape_keys.animation_data_clear()
    scene.frame_set(1)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    corners = []
    for instance in depsgraph.object_instances:
        obj = instance.object
        if obj.type == 'MESH' and not obj.hide_render:
            corners.extend(instance.matrix_world @ Vector(c) for c in obj.bound_box)
    if not corners:
        raise ValueError('GLB has no renderable mesh geometry')
    low = Vector(tuple(min(v[axis] for v in corners) for axis in range(3)))
    high = Vector(tuple(max(v[axis] for v in corners) for axis in range(3)))
    dimensions = high - low
    size = max(dimensions)
    if size < 1e-9:
        raise ValueError('GLB bounds have zero size')
    scale = 4.0 / size
    center = (high + low) / 2
    pivot = empty('Turntable rotation')
    normalization = empty('GLB normalization')
    normalization.parent = pivot
    # Parent top-level roots, not individual meshes: retain nested transforms,
    # skins, armatures and relative offsets across multi-object GLBs.
    for obj in imported:
        if obj.parent is None:
            matrix = obj.matrix_world.copy()
            obj.parent = normalization
            obj.matrix_world = matrix
    normalization.scale = (scale,) * 3
    normalization.location = Vector((-center.x, -center.y, -low.z)) * scale
    normalized = [(v - Vector((center.x, center.y, low.z))) * scale for v in corners]
    height = dimensions.z * scale
    radial = max(math.hypot(v.x, v.y) for v in normalized)
    # Bounding sphere encloses every Z rotation, including wide/offset models.
    sphere = max(0.1, math.hypot(radial, height / 2))
    target = empty('Product center', (0, 0, height / 2))
    configure_render(scene, *args.resolution, args.fps, args.samples)
    apply_preset(scene, args.preset, scale=0.18)
    camera = create_camera('Fitted product camera', lens=50)
    camera.data.sensor_fit = 'HORIZONTAL'
    horizontal = 2 * math.atan(camera.data.sensor_width / (2 * camera.data.lens))
    aspect = args.resolution[0] / args.resolution[1]
    vertical = 2 * math.atan(math.tan(horizontal / 2) / aspect)
    distance = sphere / math.sin(min(horizontal, vertical) / 2) * 1.12
    direction = Vector((0, -1, 0.45)).normalized()
    camera.location = target.location + direction * distance
    from camera_rigs import aim_at
    aim_at(camera, target.location)
    camera.data.clip_start = 0.001
    camera.data.clip_end = distance + sphere * 10
    focus_follow(camera, target, 11)
    floor = material('Studio floor', (0.32, 0.37, 0.43))
    cylinder('Studio plinth', (0, 0, -0.12), max(radial * 1.3, 2.7), 0.2, floor, 96)
    pivot.rotation_euler.z = 0
    pivot.keyframe_insert('rotation_euler', frame=1)
    pivot.rotation_euler.z = 2 * math.pi
    pivot.keyframe_insert('rotation_euler', frame=args.frames + 1)
    ease_keyframes(pivot, 'LINEAR')
    save_and_render(scene, output, args.frames, args.fps, started,
                    dict(kind='turntable', preset=args.preset, samples=args.samples,
                         source_bounds=list(dimensions), normalized_scale=scale,
                         camera_distance=distance, enclosing_sphere_radius=sphere))


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--glb', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--resolution', type=resolution, default=(960, 540))
    parser.add_argument('--frames', type=positive, default=120)
    parser.add_argument('--fps', type=positive, default=24)
    parser.add_argument('--samples', type=positive, default=32)
    parser.add_argument('--preset', choices=PRESETS, default='morning')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return parser.parse_args(argv)


if __name__ == '__main__':
    render_turntable(parse_args())
