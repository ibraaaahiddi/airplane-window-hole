---
name: make-3d-short
description: Make a 3D explainer short (vertical 1080x1920 video for TikTok, YouTube Shorts, Reels) on any topic in this repo, using Blender for 3D scenes and Remotion for captions. Use when the user asks for a short, explainer, video or "make a short about X".
---

# Make a 3D explainer short

You turn a topic into a finished `out/<slug>.mp4`: 3D scenes rendered by Blender,
big outlined captions on top by Remotion. Everything for one short lives in
`shorts/<slug>/`:

- `short.json`: title, accent color, the shot list (name + frame count), captions
- `scenes.py`: one Python function per shot that builds the 3D scene with `blender/kit.py`

`shorts/sky-blue/` is a complete, working example. Read it before you start.

## Workflow

### 0. Check the machine (first time only)
`npm run doctor`. If Blender is missing, tell the user to install it from blender.org
(4.2+); don't try to install it yourself. If `node_modules` is missing, run `npm install`.

### 1. Write the script
Aim for **20–30 seconds**, 5–8 beats:
- **Hook in the first 2 seconds**: a question or a surprising claim.
- One idea per beat; build to a payoff ("so *orange* wins").
- End with a short call to action ("follow for more ___").
- **Be accurate.** It's an explainer: if you aren't sure a fact is right, simplify it
  until it is, or leave it out. Never invent stats.

Show the user the beats (one line each) before building scenes, unless they told
you to just go.

### 2. Plan shots
Each shot is one **visual metaphor** for 1–3 beats (light = glowing beams, particles =
spheres, process = things moving along paths). For each shot, decide its length
(90–250 frames at 30fps) and the frames where key things happen. Write those
frames in the shot's docstring.

### 3. Scaffold and build
```
npm run new <slug>          # lowercase-with-dashes, e.g. why-cats-purr
```
Then edit `shorts/<slug>/short.json` (shots) and `shorts/<slug>/scenes.py`
(one function per shot, registered in the `SHOTS` dict, names matching short.json).

Use the helpers in `blender/kit.py`: `world`, `mat`, `sphere`, `box`, `plane`, `prism`,
`beam`, `stars`, `empty`, `key`, `pop_in`, `spin`, `camera`, `point`, `sun_light`.
Plain `bpy` is fine for anything else.

**Rules that keep it looking good and rendering fast:**
- Small glowing colored things use `emit` around **4–8**; big ones that fill the frame **2–3**. Higher washes out to white under AgX
  and the color disappears. White suns/beams can go 12–25.
- The frame is **vertical**. Keep the main action in the **upper 60%**, because captions sit
  around the middle-to-lower area.
- Camera: `camera([(frame, (x, y, z)), ...], target=...)`. A slow push-in or orbit beats
  a static shot. Negative Y looking toward +Y is the usual setup.
- Keep object counts in the low hundreds; small spheres `seg=16–24`. Most users are
  on laptop GPUs (~1 s/frame).
- Use `random` freely: it's re-seeded per shot so renders are repeatable and resumable.

### 4. Preview stills and LOOK at them
```
npm run still <slug> <shot> <frame>     # -> out/stills/<slug>-<shot>-<frame>.jpg (half res, ~15 s)
```
Do at least one still per shot at the moment that matters most, then **open the
image and actually check it**: is the subject in frame, are colors readable, is
anything blown out or too dark, does it show the idea? Fix and re-preview until it's
good. This step is what separates a good short from a mid one.

### 5. Time the captions
Captions in `short.json` use **global** frames: a shot starts at the sum of
`frames + hold` of all shots before it, and `at` = shot start + the local frame.
Each caption lasts until the next one. Aim for 1.5–3 s per caption and keep captions
short (they show 3 words at a time). Wrap words in `*stars*` to highlight them.
`hold` on the last shot freezes its final frame (good for the CTA).

### 6. Render
```
npm run make <slug>
```
It renders all shots (resumable: it skips finished frames), then exports
`out/<slug>.mp4`. Expect about **1 s per frame** on a laptop, so a 25 s short is
~10–15 min. Run it in the background and tell the user the estimate. If it's
interrupted, running the same command again continues where it stopped.

**Important:** after you change a shot's scene code, delete that shot's old
frames (`public/shots/<slug>/<shot>/`) before re-rendering. Otherwise the
existing frames are kept.

### 7. Check the final video
Grab 3–4 frames from the finished comp and look at them:
```
npx remotion still <slug> out/stills/final-<frame>.jpg --frame=<frame> --scale=0.4
```
Check that captions line up with the action and nothing overlaps badly. Then
give the user the path to `out/<slug>.mp4`.

## Commands
| command | does |
|---|---|
| `npm run new <slug>` | scaffold a short from `shorts/_template` and register it |
| `npm run still <slug> <shot> [frame]` | quick half-res preview frame |
| `npm run shots <slug> [shot...]` | render 3D shots only |
| `npm run video <slug> [-- --gif]` | captions + export mp4 (and optional GIF) |
| `npm run make <slug>` | shots + video |
| `npm run dev` | Remotion Studio on http://localhost:3001 |
| `npm run doctor` | check Node / Remotion / Blender |
