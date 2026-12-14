"""
Render one shot of a short. You normally don't call this directly: `npm run shots <slug>` does.

  blender -b -P blender/render.py -- --short <slug> --shot <name> [--percent 100] [--still FRAME]

Reads shorts/<slug>/short.json for the frame count and shorts/<slug>/scenes.py for the builder.
Animation renders are resumable: frames that already exist are skipped.
"""
import argparse
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import kit  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--short", required=True)
ap.add_argument("--shot", required=True)
ap.add_argument("--percent", type=int, default=100)
ap.add_argument("--still", type=int, default=0, help="render just this frame to out/stills/")
args = ap.parse_args(argv)

short_dir = os.path.join(ROOT, "shorts", args.short)
with open(os.path.join(short_dir, "short.json"), encoding="utf-8") as f:
    spec = json.load(f)
shot = next((s for s in spec["shots"] if s["name"] == args.shot), None)
if shot is None:
    sys.exit(f"shot '{args.shot}' not in shorts/{args.short}/short.json")

mod_spec = importlib.util.spec_from_file_location("scenes", os.path.join(short_dir, "scenes.py"))
scenes = importlib.util.module_from_spec(mod_spec)
mod_spec.loader.exec_module(scenes)
build = scenes.SHOTS.get(args.shot)
if build is None:
    sys.exit(f"shot '{args.shot}' has no builder in shorts/{args.short}/scenes.py SHOTS")

sc = kit.reset(shot["frames"], args.percent)
build()
kit.bloom()

import bpy  # noqa: E402

if args.still:
    out = os.path.join(ROOT, "out", "stills", f"{args.short}-{args.shot}-{args.still}.jpg")
    sc.frame_set(args.still)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("STILL", out)
else:
    out_dir = os.path.join(ROOT, "public", "shots", args.short, args.shot)
    os.makedirs(out_dir, exist_ok=True)
    sc.render.filepath = out_dir + os.sep
    sc.render.use_overwrite = False  # skip frames that already exist -> resumable
    sc.render.use_placeholder = True  # lets you run 2 renders on one shot without double work
    bpy.ops.render.render(animation=True)
    print("SHOT_DONE", args.short, args.shot)
