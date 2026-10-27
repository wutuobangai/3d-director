"""Build and render a portable stylized town in Blender 5.x.

Example (arguments must follow Blender's -- separator):
  blender -b --python-exit-code 1 -P town_scene.py -- \
    --asset-dir ./assets --palette pastel --preset golden \
    --camera orbit --resolution 960x540 --frames 48 --fps 24 \
    --output-dir ./renders/golden

Missing kits/HDRIs use original primitive geometry and a procedural sky.
PNG frames, a packed .blend and timing.json are written to a fresh output.
Use render.sh to also encode MP4 and create a 4x3 contact sheet.
Created 2026-10-27 by Codex.
"""

import argparse
import json
import math
from pathlib import Path
import random
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Vector

from camera_rigs import (create_camera, empty, focus_follow, follow_target,
                         orbit_camera, path_camera, path_motion, ease_keyframes)
from lighting_presets import PRESETS, apply_preset, area_light, configure_render


# 2026-10-27 Codex: semantic palettes, atlas recolor, winter and closer staging.
def hex_linear(value):
    value = value.lstrip('#')
    rgb = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)


PALETTES = {
    'pastel': dict(walls=['E9E2CF', 'D8E5E9', 'E7BBA6', 'E1D6AB'],
                   roofs=['BD7157', '496A76', 'D79B53', '668EAD'], trim='F3EAD5', door='58A6A0'),
    'coastal': dict(walls=['E5EDF0', 'E8DAC3', 'C9E1DE', 'F1C4B1'],
                    roofs=['4F7891', 'EE815F', '9AB7C4', 'C29A60'], trim='F6F1E4', door='346C89'),
    'autumn': dict(walls=['CED9D8', 'DEC7AA', 'D6B1A1', 'B8CFD8'],
                   roofs=['293E5C', 'A86349', '568EA8', 'BC914C'], trim='E9E2CF', door='D97780'),
    'candy': dict(walls=['F0D8DD', 'C6E7E8', 'F2E6BC', 'DBCFED'],
                  roofs=['CF6387', '4B9EAE', 'CDA144', '8B73AC'], trim='FFF1DE', door='58A6A0'),
}


def house_colors(palette, variant):
    p = PALETTES[palette]
    return {role: hex_linear(p[role][variant % 4] if role in ('walls', 'roofs') else p[role])
            for role in ('walls', 'roofs', 'trim', 'door')}


def material(name, color, roughness=0.65, emission=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    if emission:
        shader.inputs['Emission Color'].default_value = (*color, 1)
        shader.inputs['Emission Strength'].default_value = emission
    return m


def cube(name, location, dimensions, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new('Soft edges', 'BEVEL')
        mod.width, mod.segments = bevel, 2
        obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    return obj


def cylinder(name, location, radius, depth, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                       depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def crown(name, location, radius, mat, kind=0):
    if kind == 2:
        bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=radius,
                                        radius2=0.05, depth=radius * 2.8,
                                        location=location)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius,
                                             location=location)
    obj = bpy.context.object
    obj.name = name
    if kind == 1:
        obj.scale = (1.25, 1.25, 0.8)
    obj.data.materials.append(mat)
    return obj


class Assets:
    """Cache kit templates outside the scene, preserving GLB hierarchies/UVs."""

    def __init__(self, directory):
        self.directory = Path(directory).expanduser() if directory else None
        self.cache = {}
        self.used, self.missing = set(), set()

    def instance(self, kit, name, location, scale=1, rotation=0):
        key = (kit, name)
        if key not in self.cache:
            folder = self.directory / kit if self.directory else None
            files = sorted(folder.rglob(name + '.glb')) if folder and folder.is_dir() else []
            if not files:
                self.cache[key] = None
                self.missing.add('/'.join(key))
            else:
                before = set(bpy.data.objects)
                try:
                    bpy.ops.import_scene.gltf(filepath=str(files[0]))
                    imported = set(bpy.data.objects) - before
                    # Keep the complete local hierarchy; unlink templates from
                    # scene collections instead of hiding collection instances.
                    templates = list(imported)
                    for obj in templates:
                        for collection in list(obj.users_collection):
                            collection.objects.unlink(obj)
                    self.cache[key] = templates
                    self.used.add('/'.join(key))
                except Exception as exc:
                    for obj in set(bpy.data.objects) - before:
                        for collection in list(obj.users_collection):
                            collection.objects.unlink(obj)
                    print('Asset fallback:', '/'.join(key), type(exc).__name__)
                    self.cache[key] = None
                    self.missing.add('/'.join(key))
        templates = self.cache[key]
        if not templates:
            return None
        root = empty(name, location)
        root.scale = (scale,) * 3
        root.rotation_euler.z = rotation
        copies = {}
        for source in templates:
            obj = source.copy()
            bpy.context.scene.collection.objects.link(obj)
            copies[source] = obj
        for source, obj in copies.items():
            obj.parent = copies.get(source.parent, root)
        return root


def tint_asset(root, colors, snow=False, night=False, seed=0, vegetation=False):
    """Replace atlas colors by semantic face region, never multiply its green hue.

    Named materials win; Kenney's single colormap is segmented by sampled UV
    hue/value. Copy mesh slots so recoloring one instance cannot recolor others.
    """
    rng = random.Random(seed)
    for obj in root.children_recursive:
        if obj.type != 'MESH':
            continue
        source_materials = list(obj.data.materials)
        obj.data = obj.data.copy()
        uv = obj.data.uv_layers.active
        samples = {}
        for index, mat in enumerate(source_materials):
            image = next((n.image for n in mat.node_tree.nodes
                          if n.type == 'TEX_IMAGE' and n.image), None) if mat and mat.use_nodes else None
            samples[index] = (mat.name.lower() if mat else '', image,
                              list(image.pixels[:]) if image else None)
        assignments = []
        for face in obj.data.polygons:
            name, image, pixels = samples.get(face.material_index, ('', None, None))
            rgb = (0.7, 0.7, 0.7)
            if image and uv:
                u, v = uv.data[face.loop_indices[0]].uv
                w, h = image.size
                x, y = min(w - 1, max(0, int(u * w))), min(h - 1, max(0, int(v * h)))
                offset = (y * w + x) * 4
                rgb = pixels[offset:offset + 3]
            r, g, b = rgb
            value = max(rgb)
            if vegetation:
                role = 'leaves' if g > r * 1.08 and g > b * 1.06 else 'bark'
            elif any(word in name for word in ('window', 'glass')) or (b > r * 1.45 and b > g * 1.13 and b > 0.25):
                role = 'glass'
            elif 'roof' in name or (g > r * 1.18 and g > b * 1.12):
                role = 'roofs'
            elif 'door' in name or value < 0.29:
                role = 'door'
            elif any(word in name for word in ('trim', 'frame')) or value < 0.58:
                role = 'trim'
            else:
                role = 'walls'
            lit = False
            # Preserve quiet atlas value variations, without its original hue.
            shade = round(0.94 + value * 0.06, 2)
            assignments.append((role, shade, lit))
        if night and not vegetation:
            # Join glazing triangles through shared coordinates. Randomize whole
            # panes, so a window can never be half lit along a triangulation seam.
            groups = {f.index: f.index for f in obj.data.polygons if assignments[f.index][0] == 'glass'}
            def find(i):
                while groups[i] != i:
                    groups[i] = groups[groups[i]]
                    i = groups[i]
                return i
            shared = {}
            for face in obj.data.polygons:
                if face.index not in groups:
                    continue
                for v in face.vertices:
                    coordinate = tuple(round(c, 5) for c in obj.data.vertices[v].co)
                    if coordinate in shared:
                        groups[find(face.index)] = find(shared[coordinate])
                    else:
                        shared[coordinate] = face.index
            panes = sorted({find(i) for i in groups})
            rng.shuffle(panes)
            enabled = set(panes[:round(len(panes) * 0.60)])
            root['window_count'] = root.get('window_count', 0) + len(panes)
            root['lit_window_count'] = root.get('lit_window_count', 0) + len(enabled)
            for i in groups:
                role, shade, _ = assignments[i]
                assignments[i] = (role, shade, find(i) in enabled)
        obj.data.materials.clear()
        mats = {}
        for face, key in zip(obj.data.polygons, assignments):
            if key not in mats:
                role, shade, lit = key
                if role == 'glass':
                    color = (1.0, 0.48, 0.13) if lit else hex_linear('456378' if night else '79B8DD')
                elif role == 'leaves':
                    color = colors['leaves']
                elif role == 'bark':
                    color = hex_linear('956C45')
                else:
                    color = tuple(c * shade for c in colors[role])
                mat = material(f'{root.name} {role} {shade} {lit}', color,
                               0.35 if role == 'glass' else 0.78, 4.5 if lit else 0)
                if snow and role in ('roofs', 'leaves'):
                    nodes, links = mat.node_tree.nodes, mat.node_tree.links
                    geo = nodes.new('ShaderNodeNewGeometry')
                    separate = nodes.new('ShaderNodeSeparateXYZ')
                    threshold = nodes.new('ShaderNodeMath')
                    threshold.operation = 'GREATER_THAN'
                    threshold.inputs[1].default_value = 0.30 if role == 'roofs' else 0.18
                    coat = nodes.new('ShaderNodeMixRGB')
                    coat.inputs[1].default_value = (*color, 1)
                    coat.inputs[2].default_value = (*hex_linear('DCE6E8'), 1)
                    links.new(geo.outputs['Normal'], separate.inputs[0])
                    links.new(separate.outputs['Z'], threshold.inputs[0])
                    links.new(threshold.outputs[0], coat.inputs[0])
                    links.new(coat.outputs[0], nodes.get('Principled BSDF').inputs['Base Color'])
                mats[key] = len(obj.data.materials)
                obj.data.materials.append(mat)
            face.material_index = mats[key]
    if night and not vegetation:
        # EEVEE emissive panes need an actual source for warm facade/ground spill.
        data = bpy.data.lights.new('Cottage window spill', 'POINT')
        data.energy, data.color, data.shadow_soft_size = 35, (1, 0.52, 0.22), 1.0
        data.use_shadow = False
        lamp = bpy.data.objects.new(data.name, data)
        bpy.context.scene.collection.objects.link(lamp)
        lamp.parent = root
        lamp.location = (0, -0.42, 0.3)


def add_snow_cap(obj, snowmat, minimum=0.28):
    """A thin physical cap on upward faces, including the roof overhang."""
    mesh = obj.data.copy()
    cap = bpy.data.objects.new(obj.name + ' snow cap', mesh)
    bpy.context.scene.collection.objects.link(cap)
    cap.parent = obj
    mesh.materials.clear()
    mesh.materials.append(snowmat)
    # Only upward-facing triangles survive, evaluated in world orientation.
    normal_matrix = obj.matrix_world.to_3x3().inverted().transposed()
    verts, faces = [], []
    for face in obj.data.polygons:
        if (normal_matrix @ face.normal).normalized().z < minimum:
            continue
        indices = []
        for i in face.vertices:
            indices.append(len(verts))
            v = obj.data.vertices[i].co.copy()
            v.z += 0.012
            verts.append(v)
        faces.append(indices)
    mesh.clear_geometry()
    mesh.from_pydata(verts, [], faces)
    solid = cap.modifiers.new('Settled snow 3cm', 'SOLIDIFY')
    solid.thickness = 0.008
    return cap


def primitive_house(location, angle, color, snow, index, night):
    root = empty('Primitive cottage', location)
    root.rotation_euler.z = angle
    wall = material('Cottage paint ' + str(index), color['walls'])
    roof = material('Snow roof' if snow else 'Slate roof',
                    hex_linear('EDF4F4') if snow else color['roofs'])
    trim = material('Warm cream trim', color['trim'])
    lit = night and random.Random(index + 317).random() < 0.60
    glass = material('Window glow', (1, 0.48, 0.13) if lit else (0.12, 0.28, 0.4),
                     emission=4.5 if lit else 0)
    parts = [cube('Cottage walls', (0, 0, 1.2), (2.8, 2.4, 2.4), wall, 0.05)]
    verts = [(-1.55, -1.35, 2.4), (1.55, -1.35, 2.4), (0, -1.35, 3.5),
             (-1.55, 1.35, 2.4), (1.55, 1.35, 2.4), (0, 1.35, 3.5)]
    mesh = bpy.data.meshes.new('Gabled roof mesh')
    mesh.from_pydata(verts, [], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3),
                                (2, 1, 4, 5), (0, 3, 4, 1)])
    obj = bpy.data.objects.new('Gabled roof', mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(roof)
    parts.append(obj)
    for x in (-0.83, 0.83):
        parts.extend([cube('Window trim', (x, -1.22, 1.45), (0.64, 0.06, 0.8), trim),
                      cube('Window glass', (x, -1.26, 1.45), (0.49, 0.02, 0.65), glass)])
    parts.append(cube('Front door', (0, -1.23, 0.65), (0.52, 0.06, 1.3), roof))
    for obj in parts:
        obj.parent = root
    return root


def resolution(value):
    try:
        width, height = map(int, value.lower().split('x'))
        if min(width, height) < 16:
            raise ValueError
        return width, height
    except ValueError:
        raise argparse.ArgumentTypeError('Resolution must be WIDTHxHEIGHT, minimum 16x16')


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('Value must be positive')
    return number


def prepare_output(directory):
    output = Path(directory).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name in ('frames', 'scene.blend', 'timing.json', 'portal.png'):
        if (output / name).exists():
            raise ValueError('Output already contains a render; choose a fresh --output-dir')
    (output / 'frames').mkdir()
    return output


def save_and_render(scene, output, frames, fps, started, metadata, intro=None):
    scene.frame_start, scene.frame_end = 1, frames
    scene.frame_set(1)
    bpy.context.window.scene = scene
    # Embed textures/HDRIs so the .blend can move with no private asset paths.
    bpy.ops.file.pack_all()
    for image in bpy.data.images:
        if image.packed_file:
            image.filepath = '//textures/' + Path(image.filepath).name
    bpy.ops.wm.save_as_mainfile(filepath=str(output / 'scene.blend'))
    render_started = time.monotonic()
    stages = []
    if intro:
        room, count = intro
        stages.append((room, 1, count))
        stages.append((scene, count + 1, frames))
    else:
        stages.append((scene, 1, frames))
    stage_times = {}
    for active, first, last in stages:
        bpy.context.window.scene = active
        active.frame_start, active.frame_end = first, last
        active.render.filepath = str(output / 'frames' / 'frame_')
        t0 = time.monotonic()
        bpy.ops.render.render(animation=True)
        stage_times[active.name] = round(time.monotonic() - t0, 3)
    metadata.update(blender=bpy.app.version_string, frames=frames, fps=fps,
                    duration_seconds=frames / fps,
                    resolution=[scene.render.resolution_x, scene.render.resolution_y],
                    render_seconds=round(time.monotonic() - render_started, 3),
                    total_seconds=round(time.monotonic() - started, 3), stages=stage_times)
    (output / 'timing.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print('DIRECTOR_RESULT ' + json.dumps(metadata), flush=True)


def portal_intro(town, output, count, args):
    """Render the entry view onto a physical monitor, then match-cut inside."""
    town.frame_set(count + 1)
    town.render.filepath = str(output / 'portal.png')
    bpy.ops.render.render(write_still=True)
    room = bpy.data.scenes.new('Monitor push-in')
    bpy.context.window.scene = room
    configure_render(room, *args.resolution, args.fps, args.samples)
    apply_preset(room, 'morning', scale=0.25)
    # The monitor holds a display-referred render; Standard reproduces it.
    room.view_settings.view_transform = 'Standard'
    room.view_settings.look = 'None'
    room.view_settings.exposure = 0
    wood = material('Desk oak', (0.32, 0.17, 0.07))
    black = material('Graphite', (0.018, 0.024, 0.032))
    cream = material('Room cream', (0.65, 0.58, 0.43))
    half_height = 1.8
    half_width = half_height * args.resolution[0] / args.resolution[1]
    cube('Desk', (0, 0, 0.7), (15, 8, 0.3), wood, 0.1)
    cube('Wall', (0, 3, 4), (25, 0.2, 12), cream)
    cube('Monitor casing', (0, 0.16, 3.4), (2 * half_width + 0.2, 0.25, 3.8), black, 0.06)
    cube('Monitor stand', (0, 0.3, 1.4), (0.3, 0.3, 1.3), black, 0.03)
    cube('Monitor foot', (0, 0, 0.91), (2, 1.1, 0.12), black, 0.04)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 3.4),
                                     rotation=(math.pi / 2, 0, 0))
    screen = bpy.context.object
    screen.name = 'Town portal display'
    screen.scale = (half_width, half_height, 1)
    m = material('Portal image', (1, 1, 1))
    nodes, links = m.node_tree.nodes, m.node_tree.links
    emission = nodes.new('ShaderNodeEmission')
    image = nodes.new('ShaderNodeTexImage')
    image.image = bpy.data.images.load(str(output / 'portal.png'))
    links.new(image.outputs['Color'], emission.inputs['Color'])
    links.new(emission.outputs[0], nodes.get('Material Output').inputs['Surface'])
    screen.data.materials.append(m)
    cube('Keyboard', (0, -2, 0.95), (4, 1.1, 0.16), cream, 0.06)
    for row in range(3):
        for col in range(12):
            cube('Key', (-1.7 + col * 0.3, -2.3 + row * 0.28, 1.05),
                 (0.24, 0.21, 0.04), black, 0.015)
    cylinder('Mug', (-3.8, -1.4, 1.15), 0.3, 0.6, cream)
    cam = create_camera('Screen entry', (0, -7.2, 3.4), (0, 0, 3.4), 24, room)
    # Horizontal FOV determines exact screen fill; sensor_fit is explicit.
    cam.data.sensor_fit = 'HORIZONTAL'
    fill_distance = 2 * half_width * cam.data.lens / cam.data.sensor_width
    path_motion(cam, [(0, -7.2, 3.4), (0, -fill_distance, 3.4)], 1, count)
    area_light('Desk window', (-4, -4, 7), 500, 5, (1, 0.82, 0.60))
    return room, count


def build_town(args):
    started = time.monotonic()
    output = prepare_output(args.output_dir)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Stylized town ' + args.preset
    configure_render(scene, *args.resolution, args.fps, args.samples)
    rng = random.Random(args.seed)
    assets = Assets(args.asset_dir)
    snow, night = args.preset == 'snow', args.preset == 'night'
    grass = material('Snow meadow' if snow else 'Meadow',
                     hex_linear('B3C6D1') if snow else hex_linear('B6CE78'))
    sand = material('Limestone paths', (0.68, 0.65, 0.51))
    roadmat = material('Asphalt', (0.14, 0.19, 0.23))
    line = material('Road markings', (0.9, 0.88, 0.69))
    leaf = [material('Foliage ' + str(i), color) for i, color in enumerate(
        [hex_linear('527A67')] * 3 if snow else
        [hex_linear('669E62'), hex_linear('A4B864'), hex_linear('C48C4D')])]
    trunkmat = material('Tree bark', (0.28, 0.14, 0.065))
    water = material('Frozen pond' if snow else 'Turquoise pond',
                     (0.49, 0.72, 0.83) if snow else (0.06, 0.41, 0.48), 0.25)
    cube('Horizon meadow', (0, 0, -0.08), (2400, 2400, 0.12), grass)
    snowmat = material('Settled snow', hex_linear('EDF4F4'), 0.9)
    # True annulus avoids a segmented tile seam while optional Kenney tiles
    # make the radial side street. Original fallback geometry is always legal.
    vertices, faces = [], []
    for i in range(129):
        a = i * 2 * math.pi / 128
        vertices.extend([(9.3 * math.cos(a), 9.3 * math.sin(a), 0.065),
                         (12.7 * math.cos(a), 12.7 * math.sin(a), 0.065)])
        if i:
            j = i * 2
            faces.append((j - 2, j, j + 1, j - 1))
    mesh = bpy.data.meshes.new('Continuous ring road')
    mesh.from_pydata(vertices, [], faces)
    ring = bpy.data.objects.new('Ring road', mesh)
    scene.collection.objects.link(ring)
    ring.data.materials.append(roadmat)
    for i in range(64):
        a = i * 2 * math.pi / 64
        stripe = cube('Center dash', (11 * math.cos(a), 11 * math.sin(a), 0.0655),
                      (0.48, 0.09, 0.001), line)
        stripe.rotation_euler.z = a + math.pi / 2
    for i in range(6):
        y = 5 + 3.2 * i
        if assets.instance('city-kit-roads', 'road-straight', (0, y, 0.04),
                           3.2, math.pi / 2) is None:
            cube('Fallback side street', (0, y, 0.08), (3.2, 3.22, 0.05), roadmat)
    house_positions = []
    index = 0
    for radius, count in ((6.7, 8), (16.6, 18)):
        for i in range(count):
            a = i * 2 * math.pi / count + 0.13
            if abs(a - math.pi / 2) < 0.25:
                continue
            x, y = radius * math.cos(a), radius * math.sin(a)
            # Smaller southern cottages sit outside the action/camera corridor.
            foreground = radius > 10 and y < 0
            scale = 0.55 if foreground else 1.0
            if foreground:
                x, y = 23 * math.cos(a), 23 * math.sin(a)
            house_positions.append((x, y))
            pad = cube('Cottage garden', (x, y, 0.09), (4.6 * scale, 4.3 * scale, 0.13), sand, 0.08)
            pad.rotation_euler.z = a
            name = 'building-type-' + ['a', 'b', 'c', 'd', 'f', 'g'][index % 6]
            root = assets.instance('city-kit-suburban', name, (x, y, 0.18),
                                   3.6 * scale, a + math.pi / 2)
            color = house_colors(args.palette, index // 6)
            if root:
                tint_asset(root, color, snow, night, args.seed * 100 + index)
                if snow:
                    bpy.context.view_layer.update()
                    for obj in list(root.children_recursive):
                        if obj.type == 'MESH':
                            add_snow_cap(obj, snowmat, 0.30)
            else:
                root = primitive_house((x, y, 0.18), a + math.pi / 2, color, snow, index, night)
                root.scale = (scale,) * 3
            index += 1
    cylinder('Park path', (0, 0, 0.09), 4.3, 0.12, sand, 64)
    cylinder('Park lawn', (0, 0, 0.17), 3.85, 0.06, grass, 64)
    cylinder('Pond coping', (0.3, 0.6, 0.23), 2.35, 0.15, sand, 64)
    cylinder('Pond', (0.3, 0.6, 0.32), 2.12, 0.035, water, 64)
    for i in range(130):
        a, radius = rng.uniform(0, 2 * math.pi), rng.uniform(4.3, 23)
        x, y = radius * math.cos(a), radius * math.sin(a)
        if y < -3 and -14 < x < 25:
            continue  # Keep tall trees out of the projected parcel silhouette.
        if 8.8 < radius < 13.4 or (abs(x) < 2 and y > 0):
            continue
        if any((x - hx) ** 2 + (y - hy) ** 2 < 12 for hx, hy in house_positions):
            continue
        height = rng.uniform(2.5, 4.1)
        root = assets.instance('city-kit-suburban', 'tree-small' if i % 3 == 0 else 'tree-large',
                               (x, y, 0.06), height * 1.35, a)
        if root:
            tint_asset(root, {'leaves': leaf[i % 3].diffuse_color[:3]}, snow, vegetation=True)
            if snow:
                bpy.context.view_layer.update()
                for obj in list(root.children_recursive):
                    if obj.type == 'MESH':
                        add_snow_cap(obj, snowmat, 0.18)
        else:
            cylinder('Tree trunk', (x, y, height * 0.23), 0.14, height * 0.5, trunkmat, 8)
            crown('Tree crown', (x, y, height * 0.71), height * 0.35, leaf[i % 3], i % 3)
    # Three distance layers: planted street furniture, tree clusters, low hills.
    shrub = material('Garden shrubs', hex_linear('709C62') if not snow else hex_linear('C8D8DF'))
    timber = material('Bench cedar', hex_linear('BF8055'))
    flower = [material('Flowers ' + str(i), hex_linear(c)) for i, c in enumerate(('EAA34A', 'DB7C7B', 'E9E2CF'))]
    for i, (hx, hy) in enumerate(house_positions):
        a = math.atan2(hy, hx)
        # Plant along the plot edge rather than in the street or doorway.
        for k in (-1, 0, 1):
            x, y = hx + 2.1 * math.cos(a) - k * 0.62 * math.sin(a), hy + 2.1 * math.sin(a) + k * 0.62 * math.cos(a)
            crown('Garden hedge', (x, y, 0.48), 0.42, shrub, 1)
            if not snow:
                for f in range(3):
                    crown('Flower patch', (x + 0.18 * math.cos(f * 2.1), y + 0.18 * math.sin(f * 2.1), 0.82),
                          0.10, flower[(i + f) % 3])
        # Individually spaced low picket fence on the far side of each garden.
        for k in range(7):
            x = hx + 2.0 * math.cos(a) - (k - 3) * 0.56 * math.sin(a)
            y = hy + 2.0 * math.sin(a) + (k - 3) * 0.56 * math.cos(a)
            cube('Garden fence picket', (x, y, 0.53), (0.09, 0.09, 0.72), timber)
        rail = cube('Garden fence rail', (hx + 2 * math.cos(a), hy + 2 * math.sin(a), 0.65), (0.07, 3.7, 0.10), timber)
        rail.rotation_euler.z = a
    for i in range(8):
        a = math.tau * i / 8 + 0.1
        bx, by = 14 * math.cos(a), 14 * math.sin(a)
        bench = empty('Roadside bench', (bx, by, 0.12))
        bench.rotation_euler.z = a
        for name, loc, dims in [('Seat', (0, 0, 0.52), (0.55, 1.65, 0.12)),
                                ('Back', (0.22, 0, 0.83), (0.10, 1.65, 0.55)),
                                ('Leg', (0, -0.6, 0.23), (0.4, 0.10, 0.46)),
                                ('Leg', (0, 0.6, 0.23), (0.4, 0.10, 0.46))]:
            part = cube('Bench ' + name, loc, dims, timber)
            part.parent = bench
    farleaf = [material('Distant foliage ' + str(i), hex_linear(c)) for i, c in enumerate(
        ('B6C8CF', '9BB5C3', 'C7D6DC') if snow else ('7E9B88', '6B8878', '96AA87'))]
    hills = material('Hills silhouette', hex_linear('647E93' if snow else '92AA9C'))
    backdrop_rng = random.Random(args.seed + 900)
    for i in range(22):
        a = math.tau * i / 22
        r = backdrop_rng.uniform(110, 155)
        hill = crown('Rolling distant hill', (r * math.cos(a), r * math.sin(a), -2), 1, hills)
        hill.scale = (backdrop_rng.uniform(22, 34), backdrop_rng.uniform(17, 29), backdrop_rng.uniform(5, 8))
    for i in range(56):
        a = math.tau * i / 56 + backdrop_rng.uniform(-0.035, 0.035)
        # Leave the southeast dolly corridor and the entrance road open.
        if -1.20 < math.atan2(math.sin(a), math.cos(a)) < -0.50:
            continue
        r = backdrop_rng.uniform(25, 31)
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x) < 3 and y > 0:
            continue
        h = backdrop_rng.uniform(3.0, 4.7)
        cylinder('Woodland trunk', (x, y, 0.65), 0.17, 1.3, trunkmat, 7)
        tree = crown('Woodland canopy', (x, y, h * 0.65), h * 0.34, leaf[i % 3], i % 3)
        if snow:
            bpy.context.view_layer.update()
            add_snow_cap(tree, snowmat, 0.18)
    for i in range(140):
        a = backdrop_rng.uniform(0, math.tau)
        r = backdrop_rng.uniform(34, 72)
        x, y = r * math.cos(a), r * math.sin(a)
        if abs(x) < 3.5 and y > 0:
            continue
        h = backdrop_rng.uniform(2.2, 5)
        cylinder('Far tree trunk', (x, y, h * 0.30), 0.15, h * 0.6, trunkmat, 7)
        tree = crown('Distant tree crown', (x, y, h * 0.73), h * 0.32, farleaf[i % 3], i % 3)
        if snow:
            bpy.context.view_layer.update()
            add_snow_cap(tree, snowmat, 0.18)
    iron = material('Street iron', (0.07, 0.10, 0.12))
    glow = material('Lantern warm glass', (1, 0.62, 0.22), emission=6 if night else 0)
    for i in range(16):
        a = i * 2 * math.pi / 16
        if -140 < math.degrees(math.atan2(math.sin(a), math.cos(a))) < -5:
            continue  # Tall lamps remain behind the action, outside its sightline.
        x, y = 13.25 * math.cos(a), 13.25 * math.sin(a)
        cylinder('Streetlamp post', (x, y, 1.5), 0.07, 3, iron, 10)
        crown('Streetlamp lantern', (x, y, 3.05), 0.22, glow)
        if night:
            light = bpy.data.lights.new('Warm street pool', 'POINT')
            light.energy, light.color, light.shadow_soft_size = 65, (1, 0.53, 0.18), 0.65
            obj = bpy.data.objects.new(light.name, light)
            scene.collection.objects.link(obj)
            obj.location = (x, y, 2.85)
    # Reusable subject for camera follow and physical focus-follow examples.
    parcel = empty('Delivery parcel')
    box = material('Yellow parcel', (1, 0.56, 0.025))
    tape = material('Paper tape', (0.96, 0.79, 0.40))
    for obj in (cube('Parcel body', (0, 0, 0.55), (1.1, 0.85, 1), box, 0.025),
                cube('Parcel tape', (0, 0, 1.06), (0.19, 0.86, 0.015), tape),
                cube('Parcel label', (0.25, -0.08, 1.075), (0.3, 0.32, 0.01), line)):
        obj.parent = parcel
    end = max(2, args.frames)
    entry = max(2, round(args.frames * 0.20)) if args.camera == 'push-in-through-screen' else 0
    first = entry + 1
    hold_frames = min(args.fps, max(2, round(args.frames * 0.20)))
    arrival = max(first + 1, end - hold_frames)
    # Box bottom = .55 - .5 = .05; keep 1 mm above the .065 road surface.
    parcel_z = 0.065 - 0.05 + 0.001
    points = [(11 * math.cos(a), 11 * math.sin(a), parcel_z)
              for a in [math.radians(-115 + 95 * i / 16) for i in range(17)]]
    path_motion(parcel, points, first, arrival, easing=False)
    parcel.location = points[-1]
    parcel.keyframe_insert('location', frame=end)
    for i in range(17):
        parcel.rotation_euler.z = math.radians(-25 + 95 * i / 16)
        parcel.keyframe_insert('rotation_euler', frame=first + (arrival - first) * i / 16)
    ease_keyframes(parcel, 'LINEAR')
    focus = empty('Parcel focus', (0, 0, 0.6))
    focus.parent = parcel
    destination = Vector(points[-1])
    signalmat = material('Receipt signal', (0.09, 0.13, 0.12))
    cylinder('Receipt post', destination + Vector((0, 1.3, 0.65)), 0.08, 1.2, roadmat, 12)
    cylinder('Receipt lamp', destination + Vector((0, 1.3, 1.35)), 0.24, 0.25, signalmat, 12)
    shader = signalmat.node_tree.nodes.get('Principled BSDF')
    for frame, color, strength in ((1, (0.09, 0.13, 0.12, 1), 0),
                                    (arrival - 1, (0.09, 0.13, 0.12, 1), 0),
                                    (arrival, (0.08, 0.80, 0.25, 1), 1.5)):
        for socket in ('Base Color', 'Emission Color'):
            shader.inputs[socket].default_value = color
            shader.inputs[socket].keyframe_insert('default_value', frame=frame)
        shader.inputs['Emission Strength'].default_value = strength
        shader.inputs['Emission Strength'].keyframe_insert('default_value', frame=frame)
    ease_keyframes(signalmat.node_tree, 'CONSTANT')
    if night:
        worklight = area_light('Courier worklight', (0, 0, 0), 180, 3,
                               (1, 0.78, 0.48), target=(0, 0, -3))
        worklight.parent = parcel
        worklight.location = (0, -0.5, 3.5)
    center = empty('Town center', (0, 0, 2.0))
    # Do not silently choose a random downloaded HDRI: it may contain a
    # photographic skyline or an incompatible sunset. Presets own the sky.
    apply_preset(scene, args.preset)
    camera = create_camera('Town camera', lens=36)
    intro = None
    shots = []
    if args.camera == 'orbit':
        orbit_camera(camera, center, radius=32, height=9, start=1, end=end, angle=math.radians(24))
        focus_follow(camera, center, 8)
    else:
        if args.camera == 'push-in-through-screen' and args.frames < 6:
            raise ValueError('push-in-through-screen requires at least 6 frames')
        follow_start = min(arrival, first + max(1, round((arrival - first) * 0.25)))
        reveal = camera
        reveal.name = 'S01 route reveal'
        route = empty('Route overview', (3, -7, 0.6))
        path_camera(reveal, [(16, -28, 23), (15, -27, 22)], route, first,
                    max(first + 1, follow_start - 1))
        focus_follow(reveal, route, 11)
        follow = create_camera('S02 parcel follow', lens=38)
        follow_target(follow, focus, offset=(6, -9, 8), start=follow_start, end=arrival - 1)
        focus_follow(follow, focus, 9)
        result = create_camera('S03 receipt', destination + Vector((5, -8, 6)),
                               destination + Vector((0, 0.5, 0.8)), lens=40)
        focus_follow(result, focus, 9)
        for label, start, last, cam in (('S01', first, follow_start - 1, reveal),
                                        ('S02', follow_start, arrival - 1, follow),
                                        ('S03', arrival, end, result)):
            marker = scene.timeline_markers.new(label, frame=start)
            marker.camera = cam
            shots.append(dict(id=label, first=start, last=last))
        scene.camera = reveal
        if entry:
            intro = portal_intro(scene, output, entry, args)
            shots.insert(0, dict(id='S00', first=1, last=entry))
    metadata = dict(preset=args.preset, palette=args.palette, seed=args.seed,
                    camera=args.camera, asset_models_used=sorted(assets.used),
                    fallback_models=sorted(assets.missing), samples=args.samples,
                    windows=sum(o.get('window_count', 0) for o in scene.objects),
                    lit_windows=sum(o.get('lit_window_count', 0) for o in scene.objects),
                    shots=shots or [dict(id='S01', first=1, last=end)],
                    events=[arrival], road_height=0.065, parcel_bottom=parcel_z + 0.05,
                    source_color=dict(display='sRGB', transfer='srgb', view='AgX'))
    save_and_render(scene, output, args.frames, args.fps, started, metadata, intro)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--asset-dir', '--assets-dir', '--assets', dest='asset_dir')
    parser.add_argument('--palette', choices=PALETTES, default='pastel')
    parser.add_argument('--preset', '--time-preset', choices=PRESETS, default='morning')
    parser.add_argument('--seed', type=int, default=27)
    parser.add_argument('--resolution', type=resolution, default=(960, 540))
    parser.add_argument('--frames', type=positive, default=120)
    parser.add_argument('--fps', type=positive, default=24)
    parser.add_argument('--samples', type=positive, default=32)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--camera', '--camera-preset', dest='camera',
                        choices=('push-in-through-screen', 'orbit', 'follow-path'), default='push-in-through-screen')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return parser.parse_args(argv)


if __name__ == '__main__':
    build_town(parse_args())
