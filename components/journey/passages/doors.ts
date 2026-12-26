/**
 * The machine city to the core. The bright doorway at the end of the street comes towards
 * the explorer, faster and faster, until its frame has gone past the edges of the window
 * and they are walking inside.
 */
import { Vector2, Vector4 } from "three";
import { lastOf, SHARED, type Shape } from "@/lib/journey";
import { cameraFor, pictureOf, walked } from "./camera";
import { HALL } from "./lift";
import { during, soft, stage, type MakePassage } from "./stage";

/**
 * The doorway in city.py: 10 metres wide and 8.2 high, 68 from the camera when the explorer
 * sets off for it. The point that track.json follows is 3.4 above its step.
 */
const DOORWAY = { half: 5, above: 8.2 - 3.4, below: 3.4, away: 68 };

const CORE = 6; // which scene it is

/** Where the foot of the core's far wall is in the picture as the explorer comes in, and how high two of its floors are. */
export function wallIn(shape: Shape, step: number) {
  const [aside, ahead] = HALL.beam; // from where they stand when the lift starts
  const far = ahead + Math.sqrt(HALL.radius ** 2 - aside ** 2) + walked(lastOf(CORE, shape) - SHARED - step)[1];
  const camera = cameraFor(shape, "walk");
  const foot = pictureOf(camera, [0, far, 0]).y;
  return { foot, floors: foot - pictureOf(camera, [0, far, 2 * HALL.tier]).y };
}

export type Box = { left: number; top: number; right: number; bottom: number };

/** The doorway around its tracked point, in shares of the film's picture. */
export function doorwayAround(point: { x: number; y: number }, shape: Shape): Box {
  const [across, down] = cameraFor(shape, "walk").focal.map((metre) => metre / DOORWAY.away);
  return {
    left: point.x - DOORWAY.half * across,
    right: point.x + DOORWAY.half * across,
    top: point.y - DOORWAY.above * down,
    bottom: point.y + DOORWAY.below * down,
  };
}

const ENTERED = 0.9;

/** The doorway in the window, from where it stands in the street until it is the window. */
export function doorwayAt(progress: number, start: Box): Box {
  const t = during(progress, 0, ENTERED) ** 1.35;
  const first = Math.min(0.5, Math.max(start.right - start.left, start.bottom - start.top));
  // Something you walk towards at an even speed grows like this: slowly, and then all at once.
  const size = first / (1 - t * (1 - first));
  const open = (size - first) / (1 - first);
  const towards = (from: number, to: number) => from + (to - from) * open;
  return { left: towards(start.left, 0), top: towards(start.top, 0), right: towards(start.right, 1), bottom: towards(start.bottom, 1) };
}

const fragment = /* glsl */ `
in vec2 screen;
out vec4 colour;
uniform vec4 doorway, street; // left, top, right, bottom: now, and in the city's picture
uniform vec2 wall; // where its foot is in the picture, and how high two of its floors are
uniform float haste;

float edgeOf(vec4 box) {
  vec2 half_ = (box.zw - box.xy) * .5, off = abs(screen - (box.xy + box.zw) * .5) - half_;
  off.x *= aspect;
  return length(max(off, 0.)) + min(max(off.x, off.y), 0.); // in screen heights, less than 0 inside
}

// The room without the explorer: its floors are alike, so the wall behind them is the wall two floors up.
vec3 roomAt(vec2 at) {
  vec2 uv = at * crop.xy + crop.zw, off = uv - body.xy;
  float wide = body.z * sqrt(max(0., 1. - off.y * off.y / (body.w * body.w)));
  vec3 c = thereAt(uv);
  float here_ = smoothstep(0., .012, wide - abs(off.x)) * smoothstep(1., .92, progress);
  if (here_ <= 0.) return c;
  vec3 ground = mix(thereAt(vec2(body.x - wide, uv.y)), thereAt(vec2(body.x + wide, uv.y)), smoothstep(-wide, wide, off.x));
  return mix(c, mix(thereAt(uv - vec2(0., wall.y)), ground, smoothstep(-.004, .004, uv.y - wall.x)), here_);
}

void main() {
  vec2 p = vec2(screen.x * aspect, screen.y);
  float edge = edgeOf(doorway);
  float jitter = hash(gl_FragCoord.xy * .37);
  vec2 middle = (doorway.xy + doorway.zw) * .5;

  // The street stays fixed to the doorway, so it rushes outwards with it.
  vec3 city = vec3(0.);
  if (edge > -.02) {
    for (int i = 0; i < 9; i++) {
      vec2 at = middle + (screen - middle) * (1. - haste * (float(i) + jitter) / 9.);
      at = street.xy + (at - doorway.xy) / (doorway.zw - doorway.xy) * (street.zw - street.xy);
      city += hereAt(without(at, 1.)) / 9.;
    }
  }

  // The room beyond, small at first, with its far end where the street was heading.
  vec2 size = doorway.zw - doorway.xy;
  float scale = max(size.x, size.y);
  vec2 heading = mix(ahead, vec2(.5), smoothstep(.4, .9, progress));
  vec2 inside = heading + (screen - doorway.xy - heading * size) / scale;
  vec3 room = roomAt(inside);
  vec2 seen = street.xy + (screen - doorway.xy) / size * (street.zw - street.xy);
  room = mix(hereAt(without(seen, 1.)), room, smoothstep(.02, .24, progress));
  room += vec3(.30, .72, .85) * .22 * smoothstep(.10, .4, progress) * smoothstep(.85, .5, progress) * smoothstep(-.16, 0., edge);

  vec3 c = mix(room, city, smoothstep(-pixel, pixel, edge));

  // Its frame of light, and two more behind it, so that there is a way in and not a hole.
  vec3 light = vec3(0.);
  vec2 lean = touch.z * (vec2(touch.x / aspect, touch.y) - middle) * .05;
  float open = smoothstep(.12, .85, scale), gone = smoothstep(.98, .84, progress);
  for (float i = 0.; i < 3.; i++) {
    float deep = 1. - i * .17 * open;
    vec2 centre = mix(middle, middle + lean * i, open);
    float d = abs(edgeOf(vec4(centre - size * .5 * deep, centre + size * .5 * deep)));
    float thick = mix(.0016, .0075, open) * deep;
    float strength = i == 0. ? 1. : smoothstep(.05, .3, progress) * (.75 - .2 * i);
    light += strength * (vec3(.80, .97, 1.) * smoothstep(thick + pixel, thick - pixel, d) + vec3(.16, .58, .72) * exp(-d / (.008 + .045 * open)) * (.25 + .55 * open));
  }
  colour = vec4(c + light * gone * smoothstep(0., .06, progress) + breathe(p), 1.);
}`;

export const doors: MakePassage = (common) => {
  const own = { doorway: { value: new Vector4() }, street: { value: new Vector4() }, wall: { value: new Vector2() }, haste: { value: 0 } };
  const { scene, dispose } = stage(common, [{ fragment, order: 0, uniforms: own }]);
  return {
    scene,
    dispose,
    update({ progress, origin, step }) {
      const { x: across, y: down, z: left, w: top } = common.crop.value;
      const shape = common.aspect.value < 1 ? "tall" : "wide";
      const box = doorwayAround({ x: origin.x * across + left, y: origin.y * down + top }, shape);
      const start = { left: (box.left - left) / across, right: (box.right - left) / across, top: (box.top - top) / down, bottom: (box.bottom - top) / down };
      const now = doorwayAt(progress, start);
      own.street.value.set(start.left, start.top, start.right, start.bottom);
      own.doorway.value.set(now.left, now.top, now.right, now.bottom);
      const { foot, floors } = wallIn(shape, step);
      own.wall.value.set(foot, floors);
      own.haste.value = 0.34 * soft(during(progress, 0.05, 0.6));
      const light = Math.sin(Math.PI * during(progress, 0.15, 1)) ** 2;
      common.rim.value.set(0.45, 0.9, 1).multiplyScalar(0.9 * light);
      common.swap.value.set(0.45, 0.8);
    },
  };
};
