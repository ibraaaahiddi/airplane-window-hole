import React from 'react';
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

/**
 * 3D explainer: Blender renders (public/shots/<slug>/<shot>/0001.jpg...) + big outlined captions.
 * Everything is driven by shorts/<slug>/short.json.
 */
export type Shot = {name: string; frames: number; hold?: number};
/** `at` = frame (30fps) on the whole video's timeline. Lasts until the next caption. */
export type Caption = {at: number; text: string};
export type Short = {title: string; accent?: string; shots: Shot[]; captions: Caption[]};

export const FPS = 30;
export const totalFrames = (s: Short) =>
  s.shots.reduce((t, sh) => t + sh.frames + (sh.hold ?? 0), 0);

const FONT = '"Arial Black", "Segoe UI Black", Impact, sans-serif';

// ---------- 3D shot (image sequence) with a slow push-in ----------
const ShotView: React.FC<{slug: string; shot: Shot; length: number}> = ({slug, shot, length}) => {
  const frame = useCurrentFrame();
  const n = Math.min(frame + 1, shot.frames);
  const zoom = interpolate(frame, [0, length], [1.0, 1.08]);
  const fadeIn = interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: fadeIn}}>
      <Img
        src={staticFile(`shots/${slug}/${shot.name}/${String(n).padStart(4, '0')}.png`)}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})`}}
      />
    </AbsoluteFill>
  );
};

// ---------- caption: 2-3 word chunks that slam in ----------
const CaptionView: React.FC<{text: string; length: number; accent: string}> = ({text, length, accent}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = text.split(' ');
  const chunks: string[][] = [];
  for (let i = 0; i < words.length; i += 3) chunks.push(words.slice(i, i + 3));
  const per = length / chunks.length;
  const idx = Math.min(chunks.length - 1, Math.floor(frame / per));
  const local = frame - idx * per;
  const pop = spring({frame: local, fps, config: {damping: 10, stiffness: 220, mass: 0.6}});
  const tilt = idx % 2 === 0 ? -2 : 2;

  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', top: 380}}>
      <div
        style={{
          transform: `scale(${0.6 + pop * 0.4}) rotate(${tilt * (1 - pop)}deg)`,
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '0 26px',
          maxWidth: 900,
          fontFamily: FONT,
          fontSize: 104,
          lineHeight: 1.05,
          textTransform: 'uppercase',
          textAlign: 'center',
        }}
      >
        {chunks[idx].map((raw, i) => {
          const hl = raw.includes('*');
          return (
            <span
              key={i}
              style={{
                color: hl ? accent : 'white',
                WebkitTextStroke: '14px black',
                paintOrder: 'stroke fill',
                textShadow: '0 10px 0 rgba(0,0,0,0.6)',
              }}
            >
              {raw.replace(/\*/g, '')}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Explainer3D: React.FC<{slug: string; short: Short}> = ({slug, short: script}) => {
  const frame = useCurrentFrame();
  const total = totalFrames(script);
  const accent = script.accent ?? '#ffd400';

  let start = 0;
  const shots = script.shots.map((sh) => {
    const length = sh.frames + (sh.hold ?? 0);
    const el = (
      <Sequence key={sh.name + start} from={start} durationInFrames={length}>
        <ShotView slug={slug} shot={sh} length={length} />
      </Sequence>
    );
    start += length;
    return el;
  });

  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {shots}
      {/* vignette for that cinematic look */}
      <AbsoluteFill
        style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)'}}
      />
      {script.captions.map((c, i) => {
        const end = script.captions[i + 1]?.at ?? total;
        return (
          <Sequence key={i} from={c.at} durationInFrames={Math.max(1, end - c.at)}>
            <CaptionView text={c.text} length={end - c.at} accent={accent} />
          </Sequence>
        );
      })}
      {/* progress bar */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          height: 12,
          width: `${(frame / total) * 100}%`,
          background: accent,
        }}
      />
    </AbsoluteFill>
  );
};
