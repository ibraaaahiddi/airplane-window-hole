"""
kit.py: tiny helper toolkit for building explainer scenes in Blender.

Every scene builder in shorts/<slug>/scenes.py uses these. They're written to
look good under EEVEE + AgX + bloom and to render fast on laptop GPUs.

Rules of thumb (learned the hard way):
  * emission ~4-8 for small colored glowing stuff (balls, beams). Big glowing objects that fill
    a lot of the frame need ~2-3. Higher blows out to white and you lose the color.
  * white beams/suns can go 12-25.
  * keep object counts in the low hundreds; use seg=16-24 for small spheres.
"""
import math
import os
import random

import bpy
from mathutils import Vector

FPS = 30
WIDTH, HEIGHT = 720, 1280  # rendered at 720p, upscaled to 1080x1920 by Remotion


# ------------------------------------------------------------------ scene setup
def reset(frames, percent=100, seed=7):
    """Empty scene, EEVEE, AgX look, 9:16 vertical. Seeds random so renders are repeatable."""
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            pass
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = WIDTH, HEIGHT, percent
    r.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 92
    # --- local override: KIT_ENGINE=CYCLES for machines without a GL 4.3 GPU
    _eng = os.environ.get("KIT_ENGINE")
    if _eng:
        sc.render.engine = _eng
    if os.environ.get("KIT_PNG"):
        r.image_settings.file_format = "PNG"
        r.image_settings.color_mode = "RGB"
    if _eng == "CYCLES":
        c = sc.cycles
        c.device = "CPU"
        c.samples = int(os.environ.get("KIT_SAMPLES", "32"))
        c.use_denoising = os.environ.get("KIT_DENOISE", "0") == "1"
        c.max_bounces = int(os.environ.get("KIT_BOUNCES", "6"))
        c.transmission_bounces = int(os.environ.get("KIT_TBOUNCES", "8"))
        c.transparent_max_bounces = 8
        c.caustics_reflective = False
        c.caustics_refractive = False
        c.use_adaptive_sampling = True
        c.adaptive_threshold = float(os.environ.get("KIT_ADAPT", "0.05"))
    r.use_motion_blur = os.environ.get("KIT_MBLUR", "0") == "1"
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    return sc


def world(color, strength=1.0):
    """Flat background color (also lights the scene a bit)."""
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    _nodes_on(w)
    nt = w.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None) or nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength


def bloom(threshold=0.8, size=0.6, strength=0.9):
    """Glow on bright pixels via compositor Glare. Works on Blender 4.x and 5.x."""
    sc = bpy.context.scene
    try:
        if hasattr(sc, "compositing_node_group"):  # Blender 5.x
            nt = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
            sc.compositing_node_group = nt
            rl = nt.nodes.new("CompositorNodeRLayers")
            gl = nt.nodes.new("CompositorNodeGlare")
            out = nt.nodes.new("NodeGroupOutput")
            nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        else:  # Blender 4.x
            sc.use_nodes = True
            nt = sc.node_tree
            nt.nodes.clear()
            rl = nt.nodes.new("CompositorNodeRLayers")
            gl = nt.nodes.new("CompositorNodeGlare")
            out = nt.nodes.new("CompositorNodeComposite")
        for key, val in (("Type", "Bloom"), ("Quality", "High"),
                         ("Threshold", threshold), ("Size", size), ("Strength", strength)):
            if key in gl.inputs:
                try:
                    gl.inputs[key].default_value = val
                except Exception:
                    pass
        if hasattr(gl, "glare_type"):
            try:
                gl.glare_type = "BLOOM"
            except Exception:
                gl.glare_type = "FOG_GLOW"
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], out.inputs[0])
    except Exception as e:  # never fail a render over glow
        print("kit.bloom skipped:", e)


# ------------------------------------------------------------------ materials
def _nodes_on(idblock):
    try:
        idblock.use_nodes = True  # deprecated in 5.x, required in 4.x
    except Exception:
        pass


def mat(name, color, emit=0.0, rough=0.4, metal=0.0, alpha=1.0, trans=0.0, coat=0.0):
    """Principled material. color = (r, g, b) in 0..1."""
    m = bpy.data.materials.new(name)
    _nodes_on(m)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    return m


# ------------------------------------------------------------------ objects
def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sphere(r, loc, material, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg // 2))
    o = smooth(bpy.context.object)
    o.data.materials.append(material)
    return o


def box(size, loc, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments = bevel, 4
    return o


def plane(size, loc, material):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o = bpy.context.object
    o.data.materials.append(material)
    return o


def prism(radius, depth, loc, material, rotation=(math.pi / 2, 0, 0)):
    """Triangular prism, triangle facing the camera by default (camera looks along +Y)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=radius, depth=depth, location=loc, rotation=rotation)
    o = bpy.context.object
    o.data.materials.append(material)
    return o


def beam(start, end, material, radius=0.08, f0=1, f1=30):
    """Glowing rod that grows from start to end between frames f0..f1."""
    start, end = Vector(start), Vector(end)
    d = end - start
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=1, vertices=24, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:  # base at z=0, tip at z=1
        v.co.z += 0.5
    smooth(o)
    o.data.materials.append(material)
    o.location = start
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.scale = (1, 1, 0.001)
    o.keyframe_insert("scale", frame=f0)
    o.scale = (1, 1, d.length)
    o.keyframe_insert("scale", frame=f1)
    return o


def empty(loc=(0, 0, 0)):
    bpy.ops.object.empty_add(location=loc)
    return bpy.context.object


def stars(n=140, dist=40, emit=6):
    """Random star dots on a big shell, mostly in front of the camera."""
    m = mat("Star", (1, 1, 1), emit=emit)
    for _ in range(n):
        v = Vector((random.uniform(-1, 1), random.uniform(0.2, 1), random.uniform(-1, 1))).normalized() * dist
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.04, 0.12), subdivisions=1, location=v)
        bpy.context.object.data.materials.append(m)


# ------------------------------------------------------------------ animation
def key(obj, prop, frame, value):
    """key(ball, 'location', 30, (0, 0, 1)): set + keyframe in one go."""
    setattr(obj, prop, value)
    obj.keyframe_insert(prop, frame=frame)


def pop_in(obj, frame, frames=4):
    """Scale from 0 to its current scale starting at `frame`."""
    full = tuple(obj.scale)
    key(obj, "scale", frame, (0.001,) * 3)
    key(obj, "scale", frame + frames, full)


def spin(obj, f0, f1, turns=(0, 0, 1)):
    start = tuple(obj.rotation_euler)
    key(obj, "rotation_euler", f0, start)
    key(obj, "rotation_euler", f1, tuple(s + t * 2 * math.pi for s, t in zip(start, turns)))


# ------------------------------------------------------------------ lights + camera
def camera(keys, target=(0, 0, 0), lens=35):
    """keys: [(frame, (x, y, z)), ...]. Camera always looks at `target`."""
    tgt = empty(target)
    bpy.ops.object.camera_add(location=keys[0][1])
    cam = bpy.context.object
    cam.data.lens = lens
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    for f, loc in keys:
        key(cam, "location", f, loc)
    bpy.context.scene.camera = cam
    return cam, tgt


def sun_light(rot=(0.8, 0.2, 0.5), energy=3.0, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="SUN", rotation=rot)
    l = bpy.context.object
    l.data.energy, l.data.color = energy, color
    return l


def point(loc, energy, color=(1, 1, 1), radius=0.5):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object
    l.data.energy, l.data.color, l.data.shadow_soft_size = energy, color, radius
    return l
