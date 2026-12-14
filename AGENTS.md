# AGENTS.md

This repo makes 3D explainer shorts (vertical videos) with Blender + Remotion.

**To make a short, follow `.claude/skills/make-3d-short/SKILL.md` step by step.**
It's the full workflow: script → shots → scenes → preview stills → captions → render.
`shorts/sky-blue/` is a complete working example.

## Layout
- `shorts/<slug>/short.json`: shot list + captions (frames @ 30fps)
- `shorts/<slug>/scenes.py`: one Blender builder function per shot (`SHOTS` dict)
- `blender/kit.py`: scene helpers · `blender/render.py`: renders one shot
- `src/`: Remotion comp (`Explainer3D.tsx`) and the registry of shorts (`shorts.ts`)
- `scripts/cli.mjs`: the `npm run make/shots/still/video/new/doctor` commands
- `public/shots/` and `out/` are generated; never commit them

## Checks
- `npm run typecheck` after editing TypeScript
- `npm run still <slug> <shot> <frame>` and look at the image after editing a scene
