"""Render one sky-blue still locally and report wall time. Diagnostic only."""
import importlib.util
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "blender"))

import kit  # noqa: E402
import bpy  # noqa: E402

SHORT = os.environ.get("SHORT", "sky-blue")
SHOT = os.environ.get("SHOT", "prism")
ENGINE = os.environ.get("ENGINE", "CYCLES")
SAMPLES = int(os.environ.get("SAMPLES", "16"))
PERCENT = int(os.environ.get("PERCENT", "150"))
FRAME = int(os.environ.get("FRAME", "40"))

with open(os.path.join(ROOT, "shorts", SHORT, "short.json"), encoding="utf-8") as f:
    spec_json = json.load(f)
shot = next(s for s in spec_json["shots"] if s["name"] == SHOT)

mod_spec = importlib.util.spec_from_file_location(
    "scenes", os.path.join(ROOT, "shorts", SHORT, "scenes.py")
)
scenes = importlib.util.module_from_spec(mod_spec)
mod_spec.loader.exec_module(scenes)

t_build = time.time()
sc = kit.reset(shot["frames"], PERCENT)
scenes.SHOTS[SHOT]()
kit.bloom()
build_s = time.time() - t_build

sc.render.engine = ENGINE
if ENGINE == "CYCLES":
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = os.environ.get("DENOISE", "1") == "1"
    sc.cycles.max_bounces = int(os.environ.get("BOUNCES", "12"))
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = int(os.environ.get("TBOUNCES", "12"))
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = float(os.environ.get("ADAPT", "0.02"))
else:
    ee = sc.eevee
    ee.taa_render_samples = SAMPLES
    # this iGPU has 1 GB shared and fails to allocate default shadow pages
    ee.shadow_pool_size = os.environ.get("SHADOW_POOL", "128")
    ee.use_shadows = os.environ.get("SHADOWS", "0") == "1"
    ee.use_raytracing = os.environ.get("RAYTRACING", "0") == "1"
    ee.use_volumetric_shadows = False
    ee.shadow_ray_count = 1
    ee.shadow_step_count = 4

sc.render.image_settings.file_format = "PNG"
sc.render.use_motion_blur = False
sc.frame_set(FRAME)

out = os.path.join(ROOT, "out", "stills", f"probe-{ENGINE}-{SAMPLES}-{PERCENT}.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
sc.render.filepath = out

t0 = time.time()
bpy.ops.render.render(write_still=True)
render_s = time.time() - t0

print(
    "PROBE",
    json.dumps(
        {
            "engine": ENGINE,
            "samples": SAMPLES,
            "percent": PERCENT,
            "res": [sc.render.resolution_x * PERCENT // 100,
                    sc.render.resolution_y * PERCENT // 100],
            "build_s": round(build_s, 1),
            "render_s": round(render_s, 1),
            "out": out,
        }
    ),
)
