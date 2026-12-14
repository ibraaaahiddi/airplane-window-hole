"""
3D shots for "Why is the sky blue?".
Each function builds one shot; frame counts live in short.json.
Frame numbers below are LOCAL to the shot (1 = first frame of that shot).
"""
import math
import random

from mathutils import Vector

from kit import beam, camera, empty, key, mat, plane, point, prism, sphere, stars, sun_light, world


def sun():
    """Sun fires a white beam at Earth. Beam grows f20-60."""
    world((0.004, 0.006, 0.02))
    stars()
    sphere(2.2, (0, 14, 3), mat("Sun", (1.0, 0.85, 0.5), emit=25))
    sun_light(rot=(math.radians(-60), 0, math.radians(180)), energy=4, color=(1, 0.92, 0.8))
    sphere(2.4, (0, -1, -2.6), mat("Earth", (0.02, 0.15, 0.6), rough=0.35, coat=1.0))
    sphere(2.55, (0, -1, -2.6), mat("Atmo", (0.3, 0.6, 1.0), emit=1.5, alpha=0.18))
    land = mat("Land", (0.12, 0.45, 0.15), rough=0.8)
    for _ in range(9):  # continent blobs
        d = Vector((random.uniform(-1, 1), random.uniform(-0.2, 1), random.uniform(0, 1))).normalized()
        b = sphere(random.uniform(0.6, 1.0), Vector((0, -1, -2.6)) + d * 2.3, land, seg=24)
        b.scale = (1, 1, 0.35)
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = d.to_track_quat("Z", "Y")
    beam((0, 12, 2.6), (0, -0.4, -0.3), mat("Beam", (1, 1, 1), emit=18), radius=0.07, f0=20, f1=60)
    camera([(1, (6.5, -9, 2.5)), (100, (4.2, -6.8, 1.6))], target=(0, 3, 0), lens=28)


def prism_split():
    """White light enters a prism (f1-35) and fans out into a rainbow (f38-100)."""
    world((0.01, 0.008, 0.03))
    prism(1.6, 2.2, (0, 0, 0), mat("Glass", (0.85, 0.92, 1.0), rough=0.05, trans=1.0, alpha=0.35, emit=0.15))
    beam((-9, 0, -0.9), (-0.7, 0, -0.1), mat("White", (1, 1, 1), emit=12), radius=0.09, f0=1, f1=35)
    cols = [(1, 0.05, 0.05), (1, 0.4, 0), (1, 0.9, 0), (0.1, 1, 0.2), (0, 0.6, 1), (0.15, 0.1, 1), (0.6, 0, 1)]
    for i, c in enumerate(cols):
        ang = math.radians(-26 + i * 6.5)
        end = (0.7 + 10 * math.cos(ang), 0, 1.35 - 10 * math.sin(ang))
        beam((0.6, 0, 0.1), end, mat(f"C{i}", c, emit=5), radius=0.07, f0=38 + i * 3, f1=80 + i * 3)
    point((0, -3, 3), 300, (0.8, 0.85, 1))
    camera([(1, (-2.5, -10, 1.5)), (130, (1.5, -8.2, 0.6))], target=(0.8, 0, 0.3), lens=24)


def molecules():
    """Air molecules. Red ball passes straight through (f10-90), blue zigzags (f100-172),
    then blue scatters everywhere (f180-245)."""
    world((0.01, 0.03, 0.08))
    n2 = mat("N2", (0.75, 0.85, 1.0), rough=0.25, coat=1.0)
    o2 = mat("O2", (0.95, 0.4, 0.35), rough=0.25, coat=1.0)
    for _ in range(46):
        c = Vector((random.uniform(-6, 6), random.uniform(-3, 8), random.uniform(-5, 5)))
        piv = empty(c)
        m = n2 if random.random() < 0.78 else o2
        for s in (-1, 1):
            sphere(0.32, (s * 0.24, 0, 0), m, seg=32).parent = piv
        rot = [random.uniform(0, 6.3) for _ in range(3)]
        key(piv, "rotation_euler", 1, rot)
        key(piv, "rotation_euler", 250, [r + random.uniform(1.5, 3) for r in rot])

    red = sphere(0.22, (-9, 0, 0.5), mat("Red", (1, 0.05, 0.02), emit=6), seg=24)
    key(red, "location", 10, (-9, 0, 0.5))
    key(red, "location", 90, (9, 2, 0.5))

    blue = sphere(0.22, (-9, 0, -0.6), mat("Blue", (0.02, 0.2, 1), emit=6), seg=24)
    path = [(-9, 0, -0.6), (-4, 0.5, -0.4), (-2.5, 1, 1.8), (-0.8, 0, -1.2), (0.5, 1.5, 1.0), (1.8, 0, -0.3), (0, 0, 0)]
    for i, p in enumerate(path):
        key(blue, "location", 100 + i * 12, p)

    sc_m = mat("Scatter", (0.02, 0.25, 1), emit=5)
    for _ in range(26):
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        b = sphere(0.12, (0, 0, 0), sc_m, seg=16)
        key(b, "scale", 178, (0.001,) * 3)
        key(b, "scale", 180, (1, 1, 1))
        key(b, "location", 180, (0, 0, 0))
        key(b, "location", 245, d * random.uniform(7, 11))
    point((-4, -6, 6), 1500, (0.7, 0.8, 1), radius=2)
    point((5, -3, -3), 600, (0.4, 0.6, 1), radius=2)
    camera([(1, (0, -13, 2)), (150, (-1, -8.5, 1)), (250, (2, -10, 2.5))], target=(0, 0, 0), lens=30)


def sunset():
    """Orange sun on a glossy sea; blue specks drift out of the light path."""
    world((0.35, 0.09, 0.05), strength=0.7)
    plane(400, (0, 0, 0), mat("Sea", (0.03, 0.02, 0.05), rough=0.3, metal=0.5))
    sphere(5, (0, 70, 3.2), mat("SunO", (1.0, 0.3, 0.03), emit=7))
    point((0, 60, 4), 40000, (1, 0.45, 0.15), radius=4)
    bm = mat("BlueOut", (0.02, 0.25, 1), emit=5)
    for _ in range(40):
        y = random.uniform(5, 55)
        b = sphere(0.07, (random.uniform(-0.3, 0.3), y, 1.5 + y * 0.03), bm, seg=12)
        f0 = random.randint(1, 80)
        b.keyframe_insert("location", frame=f0)
        key(b, "location", f0 + 45, (random.uniform(-6, 6), y + random.uniform(-3, 3), 1.5 + random.uniform(1, 6)))
    camera([(1, (0, -6, 0.6)), (130, (0, -3, 1.4))], target=(0, 70, 3.5), lens=40)


# shot name (as used in short.json) -> builder
SHOTS = {
    "sun": sun,
    "prism": prism_split,
    "molecules": molecules,
    "sunset": sunset,
}
