"""3D shots for "Why airplane windows have a tiny hole".
Each function builds one shot; frame counts live in short.json.
Frame numbers below are LOCAL to the shot (1 = first frame of that shot).
"""
import math
import random

from mathutils import Vector

from kit import beam, camera, empty, key, mat, plane, point, prism, sphere, world


def window_seal():
    """Inner pane of the airplane window with pressure seal.
    f1-f25: glass surface, f25-f40: seal ring, f40-f60: pressure diff."""
    world((0.02, 0.03, 0.05))
    glass = mat("Glass", (0.9, 0.95, 1.0), rough=0.03, trans=1.0, alpha=0.9)
    # Main window pane
    sphere(1.8, (0, 0, 0), glass, seg=32)
    # Seal ring around edge
    seal_mat = mat("Seal", (0.3, 0.3, 0.3), rough=0.5, emit=0.1)
    sphere(1.9, (0, 0, 0), seal_mat, seg=32)
    # Tiny hole detail
    hole_mat = mat("Hole", (0.1, 0.1, 0.1), rough=0.1)
    sphere(0.15, (0, 0.95, 0), hole_mat, seg=16)
    # Pressure gradient visual
    point((0, -1.2, 0), 200, (0.5, 0.5, 1), radius=0.3)
    camera([(1, (3, -8, 2)), (80, (1.5, -5, 1))], target=(0, 0, 0), lens=35)


def window_pressure():
    """Pressure difference demonstration between cabin and outside.
    f1-f30: exterior view, f30-f60: cabin view, f60-f80: hole effect"""
    world((0.01, 0.02, 0.04))
    # Exterior dark blue
    sphere(3, (0, 2, 0), mat("Sky", (0.1, 0.2, 0.5), emit=0.5), seg=32)
    # Cloud details
    point((0, 2.5, 0), 100, (1, 1, 1), radius=0.5)
    # Inner cabin light
    cabin_mat = mat("Cabin", (0.95, 0.85, 0.7), emit=0.3)
    sphere(2.2, (0, -1, 0), cabin_mat, seg=32)
    # Pressure arrows
    point((0, 1.5, 0), 300, (1, 0.8, 0.3), radius=0.4)
    # Tiny hole with suction effect
    hole_mat = mat("Hole2", (0.2, 0.2, 0.2), rough=0.1)
    sphere(0.2, (0, 0.9, 0), hole_mat, seg=16)
    camera([(1, (5, -10, 3)), (80, (2, -6, 1))], target=(0, 0, 0), lens=45)


def window_condensation():
    """Condensation/fog demonstration on window panes.
    f1-f40: outer pane fogging, f40-f70: clearing, f70-f100: dry"""
    world((0.03, 0.04, 0.06))
    # Frosted outer pane
    frost_mat = mat("Frost", (0.6, 0.6, 0.7), rough=1.0, alpha=0.4)
    sphere(2.2, (0, 0, 0), frost_mat, seg=32)
    # Condensation droplets
    droplet_mat = mat("Drop", (0.8, 0.9, 1.0), rough=0.3)
    for _ in range(30):
        x = random.uniform(-2, 2)
        y = random.uniform(-1.5, 1.5)
        z = random.uniform(0.5, 2)
        sphere(0.1, (x, y, z), droplet_mat, seg=12)
    # Middle clear pane
    clear_mat = mat("Clear", (1.0, 1.0, 1.0), rough=0.01, trans=0.9)
    sphere(2.1, (0, 0, 0), clear_mat, seg=32)
    # Tiny hole keeps air moving
    hole_mat = mat("Hole3", (0.1, 0.1, 0.2), rough=0.1, emit=0.05)
    sphere(0.2, (0, 1.1, 0), hole_mat, seg=16)
    # Air flow arrows
    point((0, -1, 0), 200, (0.8, 0.8, 1), radius=0.3)
    camera([(1, (4, -9, 2)), (100, (2, -5, 1))], target=(0, 0, 0), lens=35)


def window_viewport():
    """Final viewport showing the complete window with hole.
    f1-f50: zoomed out, f50-f80: zoomed in on hole, f80-f100: title card"""
    world((0.02, 0.02, 0.03))
    # Full window assembly
    window_mat = mat("Window", (0.85, 0.9, 0.95), rough=0.02, trans=1.0)
    # Outer frame
    sphere(2.3, (0, 0, 0), window_mat, seg=32)
    # Inner pane
    inner_mat = mat("Inner", (0.95, 0.98, 1.0), rough=0.01, trans=1.0)
    sphere(2.1, (0, 0, 0), inner_mat, seg=32)
    # The tiny hole - central focus
    hole_center_mat = mat("HoleCenter", (0.05, 0.05, 0.1), rough=0.01)
    sphere(0.25, (0, 0, 0), hole_center_mat, seg=32)
    # Ring around hole
    ring_mat = mat("Ring", (0.2, 0.3, 0.4), rough=0.3, emit=0.02)
    sphere(0.35, (0, 0, 0), ring_mat, seg=32)
    # Surrounding glass with slight tint
    glass_tint = mat("GlassTint", (0.7, 0.75, 0.85), rough=0.05, trans=0.95)
    sphere(2.4, (0, 0, 0), glass_tint, seg=32)
    # Light refraction effect
    point((0, 0, 3), 500, (1, 1, 1), radius=1.0)
    # Camera zooms from full window to hole
    camera([
        (1, (6, -12, 4)),
        (50, (3, -6, 2)),
        (80, (1.5, -3, 1)),
        (100, (1, -2, 0.5)),
    ], target=(0, 0, 0), lens=50)


# shot name (as used in short.json) -> builder
SHOTS = {
    "seal": window_seal,
    "pressure": window_pressure,
    "condensation": window_condensation,
    "viewport": window_viewport,
}