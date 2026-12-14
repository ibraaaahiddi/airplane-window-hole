"""
3D shots for this short. One function per shot; names must match short.json.
Frame numbers here are LOCAL to the shot (1 = first frame of that shot).
See blender/kit.py for every helper.
"""
from kit import camera, key, mat, point, sphere, stars, world


def intro():
    """A glowing orb pops up while the camera pushes in."""
    world((0.01, 0.01, 0.03))
    stars(80)
    orb = sphere(1.2, (0, 0, 0), mat("Orb", (0.05, 0.35, 1.0), emit=2.5, coat=1.0))
    key(orb, "scale", 1, (0.001, 0.001, 0.001))
    key(orb, "scale", 15, (1, 1, 1))
    point((-3, -4, 4), 800, (1, 0.9, 0.8))
    camera([(1, (0, -12, 1.5)), (90, (0, -7, 0.8))], target=(0, 0, -1.5), lens=35)


SHOTS = {
    "intro": intro,
}
