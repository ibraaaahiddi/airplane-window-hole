import {Composition} from 'remotion';
import {Explainer3D, FPS, totalFrames} from './Explainer3D';
import {SHORTS} from './shorts';

export const RemotionRoot = () => (
  <>
    {Object.entries(SHORTS).map(([slug, short]) => (
      <Composition
        key={slug}
        id={slug}
        component={Explainer3D}
        durationInFrames={totalFrames(short)}
        fps={FPS}
        width={1080}
        height={1920}
        defaultProps={{slug, short}}
      />
    ))}
  </>
);
