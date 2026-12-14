"""3D shots for "Why airplane windows have a tiny hole" — Zack D Films style.
Dark cinematic background, neon cyan/magenta glow, glossy surfaces, dramatic rim light.
Frame numbers below are LOCAL to the shot (1 = first frame of that shot).
"""
import math
import random

from mathutils import Vector

from kit import beam, camera, empty, key, mat, plane, point, prism, sphere, box, world, sun_light

# Zack D Films palette
BG_DARK   = (0.008, 0.012, 0.03)     # near-black navy
CYAN      = (0.0, 0.9, 1.0)
MAGENTA   = (1.0, 0.15, 0.6)
ORANGE    = (1.0, 0.45, 0.1)
WHITE     = (1, 1, 1)
GLASS     = (0.75, 0.85, 1.0)
METAL     = (0.35, 0.4, 0.48)


def _rim_lights():
    """Cyan key from left, magenta rim from right — classic ZDF dual-tone."""
    point((-6, -2, 4), 900, CYAN, radius=2.5)
    point((6, 2, -3), 700, MAGENTA, radius=2.5)
    point((0, 6, 5), 400, WHITE, radius=3)


def _window_frame(loc=(0, 0, 0), scale=1.0, frame_mat=None):
    """Rounded-rect airplane window frame made of a torus-like ring + inner opening."""
    if frame_mat is None:
        frame_mat = mat("Frame", METAL, rough=0.25, metal=0.9)
    # Outer frame ring (use a flattened cylinder ring look via two cylinders)
    bpy_cyl = None
    import bpy
    # outer cylinder
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.2 * scale, depth=0.35 * scale, location=loc)
    outer = bpy.context.object
    outer.data.materials.append(frame_mat)
    for p in outer.data.polygons:
        p.use_smooth = True
    # punch inner hole visually with a dark disc behind glass
    return outer


def _glass_pane(loc, radius, thickness, material):
    import bpy
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=thickness, location=loc)
    o = bpy.context.object
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _bleed_hole(loc, r=0.12):
    """The tiny hole — glowing dark cylinder with cyan rim."""
    import bpy
    hole_mat = mat("Hole", (0.02, 0.03, 0.06), rough=0.1, emit=0.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=0.5, location=loc)
    h = bpy.context.object
    h.data.materials.append(hole_mat)
    # glowing ring around hole
    ring_mat = mat("HoleGlow", CYAN, emit=8)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.6, minor_radius=r * 0.35, major_segments=24, minor_segments=8, location=loc)
    ring = bpy.context.object
    ring.data.materials.append(ring_mat)
    return h, ring


def window_seal():
    """Cross-section of the double-pane window. The tiny bleed hole glows at the bottom edge.
    f1-40: panes appear, f40-80: hole glows, f80-100: label beam."""
    world(BG_DARK)
    _rim_lights()

    frame_mat = mat("Frame", METAL, rough=0.22, metal=0.95)
    glass_mat = mat("Glass", GLASS, rough=0.03, trans=1.0, alpha=0.25, coat=1.0)
    inner_mat = mat("InnerPane", (0.9, 0.95, 1.0), rough=0.02, trans=1.0, alpha=0.35)

    # Window frame (rounded cylinder seen from front, camera along -Y)
    import bpy
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.4, depth=0.3, location=(0, 0, 0), rotation=(math.pi/2, 0, 0))
    frame = bpy.context.object
    frame.data.materials.append(frame_mat)
    for p in frame.data.polygons:
        p.use_smooth = True

    # Outer pane (facing outside, -Y)
    _glass_pane((0, -0.35, 0), 2.1, 0.12, glass_mat)
    # Inner pane (facing cabin, +Y)
    _glass_pane((0, 0.35, 0), 2.1, 0.12, inner_mat)

    # The tiny bleed hole at the BOTTOM of the inner pane
    hole, ring = _bleed_hole((0, 0.35, -1.85), r=0.14)
    # animate glow
    key(ring.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", 1, 0.0) if False else None

    # Light beam sweeping to reveal the hole
    beam((0, 4, -1.85), (0, 0.4, -1.85), mat("Scan", CYAN, emit=10), radius=0.06, f0=40, f1=80)

    camera([(1, (5.5, -9, 3.2)), (100, (2.8, -5.2, 1.6))], target=(0, 0, -0.4), lens=38)


def window_pressure():
    """Pressure differential: cyan particles push IN from cabin side, outside is dark void.
    The bleed hole equalizes — magenta jet escapes through it.
    f1-50: cabin pressure builds (cyan arrows), f50-90: magenta jet through hole."""
    world(BG_DARK)
    _rim_lights()

    import bpy
    # Cabin wall (left, warm) vs outside void (right, cold)
    wall_mat = mat("CabinWall", (0.12, 0.10, 0.09), rough=0.6)
    box((0.25, 0, 0), (0.25, 6, 6), wall_mat)  # fuselage wall slab
    # Window in the wall (center)
    frame_mat = mat("Frame2", METAL, rough=0.25, metal=0.9)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.0, depth=0.25, location=(0, 0, 0), rotation=(math.pi/2, 0, 0))
    fr = bpy.context.object; fr.data.materials.append(frame_mat)
    for p in fr.data.polygons: p.use_smooth = True

    glass_mat = mat("Glass2", GLASS, rough=0.03, trans=1.0, alpha=0.2)
    _glass_pane((0, 0.0, 0), 1.75, 0.1, glass_mat)

    # Cabin side = +X (cyan pressure), Outside = -X (dark)
    # Cyan particles pushing toward window from cabin side
    n2 = mat("CyanP", CYAN, emit=6)
    for i in range(40):
        x = random.uniform(1.2, 5)
        y = random.uniform(-2, 2)
        z = random.uniform(-2, 2)
        s = sphere(0.06, (x, y, z), n2, seg=12)
        key(s, "location", 1, (x, y, z))
        key(s, "location", 55, (-0.3, y * 0.3, z * 0.3))

    # Magenta jet escaping through the bleed hole (bottom of pane) f50-100
    hole, ring = _bleed_hole((0, 0, -1.55), r=0.12)
    jet_mat = mat("Jet", MAGENTA, emit=12)
    beam((0, 0, -1.55), (-4.5, 0, -1.55), jet_mat, radius=0.07, f0=50, f1=95)

    # Pressure label beams
    beam((-5, 3, 1.5), (-0.5, 2.2, 0.8), mat("CyanBeam", CYAN, emit=7), radius=0.05, f0=5, f1=30)

    camera([(1, (7, -8, 3)), (100, (3.5, -4.5, 1.4))], target=(0, 0, -0.3), lens=36)


def window_condensation():
    """Fog particles on the OUTER pane clear away as air flows through the bleed hole.
    f1-40: fog dense (white/grey particles), f40-90: cyan airflow clears them, f90-100: clear."""
    world(BG_DARK)
    _rim_lights()

    import bpy
    frame_mat = mat("Frame3", METAL, rough=0.25, metal=0.9)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.3, depth=0.28, location=(0, 0, 0), rotation=(math.pi/2, 0, 0))
    fr = bpy.context.object; fr.data.materials.append(frame_mat)
    for p in fr.data.polygons: p.use_smooth = True

    glass_mat = mat("Glass3", GLASS, rough=0.05, trans=1.0, alpha=0.3)
    _glass_pane((0, -0.2, 0), 2.0, 0.1, glass_mat)

    # Fog particles on the pane (grey, start dense, get blown away)
    fog_mat = mat("Fog", (0.7, 0.75, 0.8), rough=1.0, alpha=0.5)
    for i in range(60):
        x = random.uniform(-1.8, 1.8)
        y = random.uniform(-0.25, -0.15)
        z = random.uniform(-1.8, 1.8)
        f = sphere(0.05, (x, y, z), fog_mat, seg=10)
        key(f, "location", 1, (x, y, z))
        # blown away by airflow from hole toward edges
        key(f, "location", 90, (x * 2.2, y, z * 2.2))
        key(f, "scale", 90, (0.001, 0.001, 0.001))

    # The bleed hole at bottom with cyan airflow beam going up through the gap
    hole, ring = _bleed_hole((0, 0.0, -1.8), r=0.13)
    beam((0, 0.0, -1.8), (0, 0.0, 1.9), mat("Air", CYAN, emit=9), radius=0.05, f0=40, f1=85)

    camera([(1, (5, -8.5, 2.8)), (100, (2.6, -4.8, 1.3))], target=(0, 0, 0), lens=37)


def window_viewport():
    """Hero shot: full airplane window, camera zooms into the glowing bleed hole.
    f1-40: wide, f40-80: push in, f80-100: locked on the tiny glowing hole."""
    world(BG_DARK)
    _rim_lights()

    import bpy
    # Fuselage curve hint: big dark curved panel behind
    panel_mat = mat("Fuselage", (0.05, 0.06, 0.09), rough=0.4, metal=0.3)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=6.5, depth=0.2, location=(0, 3.2, 0), rotation=(math.pi/2, 0, 0))
    panel = bpy.context.object; panel.data.materials.append(panel_mat)
    for p in panel.data.polygons: p.use_smooth = True

    # Window frame
    frame_mat = mat("Frame4", METAL, rough=0.2, metal=0.95, coat=0.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.3, depth=0.32, location=(0, 0, 0), rotation=(math.pi/2, 0, 0))
    fr = bpy.context.object; fr.data.materials.append(frame_mat)
    for p in fr.data.polygons: p.use_smooth = True

    # Glass panes with slight tint
    glass_mat = mat("Glass4", GLASS, rough=0.02, trans=1.0, alpha=0.18, coat=1.0)
    _glass_pane((0, -0.3, 0), 2.0, 0.1, glass_mat)
    _glass_pane((0, 0.3, 0), 2.0, 0.1, glass_mat)

    # THE tiny hole — hero glowing element at bottom
    hole, ring = _bleed_hole((0, 0.3, -1.82), r=0.16)
    # outer glow sphere
    glow = sphere(0.3, (0, 0.3, -1.82), mat("HoleGlowBig", CYAN, emit=14), seg=24)

    # Outside sky visible through window: gradient plane with stars
    sky_mat = mat("Sky", (0.02, 0.08, 0.25), emit=0.6)
    plane(8, (0, -2.5, 0), sky_mat)
    star_mat = mat("Star", WHITE, emit=5)
    for i in range(50):
        x = random.uniform(-4, 4); z = random.uniform(-4, 4)
        sphere(0.02, (x, -2.4, z), star_mat, seg=8)

    # camera push-in
    camera([
        (1, (6, -10, 3.5)),
        (40, (3.2, -5.5, 1.8)),
        (80, (1.2, -2.2, 0.7)),
        (100, (0.55, -1.0, -1.4)),
    ], target=(0, 0.2, -1.82), lens=45)


SHOTS = {
    "seal": window_seal,
    "pressure": window_pressure,
    "condensation": window_condensation,
    "viewport": window_viewport,
}