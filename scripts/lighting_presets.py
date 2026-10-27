"""Blender 5.x time-of-day lighting, world and color-management presets.

Call apply_preset(scene, 'golden', hdri=optional_path). Generated lights
are stored in a dedicated collection. Existing scene lights are untouched.
Created 2026-10-27 by Codex.
"""

import math
from pathlib import Path

import bpy
from mathutils import Vector

from camera_rigs import aim_at


# 2026-10-27 Codex: neutral/cool sky, warm key, readable moonlight.
PRESETS = {
    'morning': dict(sky=(0.44, 0.66, 0.88), strength=0.5, sun=2.0,
                    color=(1.0, 0.86, 0.68), elevation=32, azimuth=-35,
                    fill=(0.65, 0.80, 1.0), exposure=0.1),
    # Low warm key and a restrained cool fill, independent of the palette.
    'golden': dict(sky=(0.24, 0.38, 0.62), strength=0.18, sun=2.8,
                   color=(1.0, 0.42, 0.12), elevation=9, azimuth=-130,
                   fill=(0.40, 0.59, 1.0), exposure=0.15),
    'night': dict(sky=(0.024, 0.041, 0.095), strength=0.28, sun=0.48,
                  color=(0.40, 0.58, 1.0), elevation=35, azimuth=145,
                  fill=(0.40, 0.56, 0.95), exposure=0.65),
    'snow': dict(sky=(0.55, 0.65, 0.79), strength=0.45, sun=1.25,
                 color=(0.85, 0.92, 1.0), elevation=40, azimuth=120,
                 fill=(0.74, 0.86, 1.0), exposure=-0.1),
}


def area_light(name, location, energy, size, color=(1, 1, 1),
               target=(0, 0, 0), collection=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK'
    data.size = size
    data.color = color
    data.normalize = True
    data.use_temperature = False
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    obj.location = location
    aim_at(obj, target)
    return obj


def configure_render(scene, width=960, height=540, fps=24, samples=32):
    """Use Eevee and PNG sequences; Blender 5.x video encoding is external."""
    if min(width, height, fps, samples) <= 0:
        raise ValueError('Render dimensions, fps and samples must be positive')
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_fast_gi = True
    scene.eevee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'
    scene.eevee.fast_gi_distance = 0.6
    scene.eevee.fast_gi_quality = 0.5
    scene.eevee.fast_gi_ray_count = 2
    scene.eevee.fast_gi_step_count = 8
    scene.eevee.shadow_ray_count = 2
    scene.eevee.shadow_step_count = 6
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 15
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.use_overwrite = False
    scene.display_settings.display_device = 'sRGB'
    scene.render.image_settings.color_management = 'FOLLOW_SCENE'
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1.0
    scene.render.use_placeholder = False


def apply_preset(scene, preset='morning', hdri=None, scale=1.0):
    """Apply a fresh preset; scale adjusts area lights for scene dimensions.

    Morning accepts a neutral HDRI. Golden/night/snow use their authored
    sky so an arbitrary daylight map cannot contaminate the preset color.
    """
    if preset not in PRESETS:
        raise ValueError('Unknown lighting preset: ' + preset)
    p = PRESETS[preset]
    collection = bpy.data.collections.new('Director lighting ' + preset)
    scene.collection.children.link(collection)
    world = bpy.data.worlds.new('Director world ' + preset)
    world.use_nodes = True
    scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    background = nodes.get('Background')
    background.inputs['Color'].default_value = (*p['sky'], 1)
    background.inputs['Strength'].default_value = p['strength']
    if hdri and Path(hdri).is_file() and preset == 'morning':
        env = nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(str(hdri), check_existing=True)
        links.new(env.outputs['Color'], background.inputs['Color'])
    data = bpy.data.lights.new('Director sun ' + preset, 'SUN')
    data.energy = p['sun']
    data.angle = math.radians(12 if preset == 'snow' else 2 if preset == 'golden' else 5)
    data.color = p['color']
    sun = bpy.data.objects.new(data.name, data)
    collection.objects.link(sun)
    elevation, azimuth = math.radians(p['elevation']), math.radians(p['azimuth'])
    direction = Vector((math.cos(elevation) * math.cos(azimuth),
                        math.cos(elevation) * math.sin(azimuth), math.sin(elevation)))
    sun.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    data.normalize = True
    data.use_temperature = False
    area_light('Director sky fill', (-12 * scale, -8 * scale, 25 * scale),
               (800 if preset == 'golden' else 1600 if preset == 'night' else 2600) * scale ** 2,
               24 * scale, p['fill'], collection=collection)
    scene.view_settings.view_transform = 'AgX'
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = p['exposure']
    scene.view_settings.gamma = 1.0
    if preset == 'golden':
        area_light('Cool dusk bounce', (4 * scale, -14 * scale, 16 * scale),
                   900 * scale ** 2, 18 * scale, (0.45, 0.62, 1.0),
                   target=(2 * scale, -7 * scale, 0), collection=collection)
    if preset == 'night':
        area_light('Moon facade fill', (18 * scale, -24 * scale, 14 * scale),
                   1500 * scale ** 2, 20 * scale, (0.40, 0.58, 1.0), collection=collection)
        area_light('Moon rim', (14 * scale, 8 * scale, 17 * scale),
                   2200 * scale ** 2, 16 * scale, (0.40, 0.61, 1.0), collection=collection)
        tree = bpy.data.node_groups.new('Practical lamp halos', 'CompositorNodeTree')
        scene.compositing_node_group = tree
        tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        layers = tree.nodes.new('CompositorNodeRLayers')
        layers.scene = scene
        glow = tree.nodes.new('CompositorNodeGlare')
        glow.inputs['Type'].default_value = 'Fog Glow'
        glow.inputs['Quality'].default_value = 'High'
        glow.inputs['Threshold'].default_value = 1.2
        glow.inputs['Strength'].default_value = 0.18
        glow.inputs['Size'].default_value = 0.08
        out = tree.nodes.new('NodeGroupOutput')
        tree.links.new(layers.outputs['Image'], glow.inputs['Image'])
        tree.links.new(glow.outputs['Image'], out.inputs['Image'])
    return collection
