// Every short in shorts/<slug>/ gets registered here. `npm run new <slug>` adds the line for you.
import type {Short} from './Explainer3D';
import skyBlue from '../shorts/sky-blue/short.json';
import airplaneWindowHole from '../shorts/airplane-window-hole/short.json';

export const SHORTS: Record<string, Short> = {
  'sky-blue': skyBlue,
  'airplane-window-hole': airplaneWindowHole,
};
