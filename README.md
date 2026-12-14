<div align="center">

# explainer3d

**Type a topic, get a 3D explainer short.**
Vertical videos for TikTok, YouTube Shorts and Reels, made with Blender + Remotion
and driven by Claude Code or Codex. Free, local, no API keys.

<img src="docs/demo.gif" width="270" alt="Demo: a 3D short explaining why the sky is blue" />

<sub>☝️ "Why is the sky blue?", made entirely with this repo</sub>

</div>

---

## What it does

```
"make a short about why the sky is blue"
        │
        ▼
 ✍️  script        Claude/Codex writes a 25s explainer with a hook and a payoff
 🧊  3D scenes     …writes Blender Python for each shot and previews it
 🎞️  render        Blender renders every shot (EEVEE, resumable)
 💬  captions      Remotion adds big outlined, word-popping captions
 ✅  out/sky-blue.mp4   1080×1920, ready to post
```

Most "faceless video" tools glue stock footage to a robot voice. This one builds
**real 3D scenes** for each idea, like light splitting through a prism or molecules
scattering blue light, and it all runs on your own machine.

## Quick start

You need **Node 18+** and **[Blender](https://www.blender.org/download/) 4.2+**.

```bash
git clone https://github.com/nullkiro/explainer3d.git
cd explainer3d
npm install
npm run doctor        # checks Node, Remotion and Blender
```

### With Claude Code or Codex (the easy way)

Open the folder in Claude Code or Codex and say:

> make a short about why cats purr

The repo ships a Claude Code skill (`.claude/skills/make-3d-short/`) and an
`AGENTS.md` for Codex, so the agent knows the whole workflow: writing the script,
building scenes, checking preview frames, timing captions, and rendering.

### By hand

```bash
npm run make sky-blue    # render the example → out/sky-blue.mp4
npm run new why-cats-purr
# edit shorts/why-cats-purr/short.json  (shots + captions)
# edit shorts/why-cats-purr/scenes.py   (3D scenes)
npm run still why-cats-purr intro 40   # preview one frame
npm run make why-cats-purr
```

## How a short is defined

Each short is one folder:

**`shorts/<slug>/short.json`**: shot list and captions (frames at 30fps)
```json
{
  "title": "Why is the sky blue?",
  "shots": [
    { "name": "sun", "frames": 100 },
    { "name": "prism", "frames": 130 }
  ],
  "captions": [
    { "at": 0,   "text": "why is the sky *blue*?" },
    { "at": 100, "text": "sunlight looks white" }
  ]
}
```
`*stars*` highlight a word. Each caption lasts until the next one.

**`shorts/<slug>/scenes.py`**: one function per shot, built with `blender/kit.py`
```python
from kit import beam, camera, mat, prism, world

def prism_split():
    world((0.01, 0.008, 0.03))
    prism(1.6, 2.2, (0, 0, 0), mat("Glass", (0.85, 0.92, 1.0), trans=1.0, alpha=0.35))
    beam((-9, 0, -0.9), (-0.7, 0, -0.1), mat("White", (1, 1, 1), emit=12), f0=1, f1=35)
    camera([(1, (-2.5, -10, 1.5)), (130, (1.5, -8.2, 0.6))], target=(0.8, 0, 0.3))

SHOTS = {"prism": prism_split}
```

## Commands

| command | does |
|---|---|
| `npm run make <slug>` | render all 3D shots, then the final mp4 |
| `npm run shots <slug> [shot...]` | render 3D shots only (**resumable**: stop anytime, rerun to continue) |
| `npm run still <slug> <shot> [frame]` | quick half-res preview of one frame |
| `npm run video <slug> [-- --gif]` | add captions and export `out/<slug>.mp4` (and a GIF) |
| `npm run new <slug>` | start a new short from the template |
| `npm run dev` | open Remotion Studio to scrub through it |
| `npm run doctor` | check your setup |

## Performance

Shots render at 720×1280 with EEVEE and are upscaled to 1080×1920. On a laptop
with integrated graphics (Intel Iris Xe) that's about **1 second per frame**, so a
25-second short takes ~10–15 minutes. A real GPU is much faster. Set
`BLENDER_PATH` if Blender isn't found automatically.

## Roadmap

- [ ] Voiceover with a free local TTS
- [ ] Background music + sound effects
- [ ] More scene helpers (text in 3D, arrows, simple characters)
- [ ] More caption styles

PRs welcome. A new example short in `shorts/` is a great first contribution.

## License

MIT
