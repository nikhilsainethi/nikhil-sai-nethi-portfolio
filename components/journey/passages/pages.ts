/**
 * California to Boston. The wind that lifts the explorer's scarf gets into the notebook, and
 * then into the whole place: it comes away in sheets, notes on the back of the first ones and
 * shipping labels on the last, and the pier is there underneath.
 */
import { InstancedBufferAttribute, InstancedBufferGeometry, PlaneGeometry, Vector2 } from "three";
import { pages as printed } from "./paper";
import { solidVertex, stage, type MakePassage } from "./stage";

const MOST = 96;
const SHEET = 0.78; // width of a page for its height

/** How many sheets cover a window. */
export function sheetsFor(aspect: number): { across: number; down: number } {
  const down = aspect > 1 ? 6 : 8;
  return { across: Math.min(Math.floor(MOST / down), Math.max(3, Math.round((aspect * down) / SHEET))), down };
}

const behind = /* glsl */ `
in vec2 screen;
out vec4 colour;
void main() {
  vec2 p = vec2(screen.x * aspect, screen.y);
  colour = vec4(there(screen) * mix(.62, 1., smoothstep(.25, .95, progress)) + breathe(p), 1.); // in the shade of the sheets above it
}`;

const vertex = /* glsl */ `
in vec3 position;
in vec4 seed;
in float index;
uniform vec2 sheets;
uniform float progress, time;
uniform vec2 origin;
uniform vec3 touch;
out vec2 on;
out vec2 from;
out vec3 facing;
out float lift;
out float kind;
${solidVertex}
void main() {
  vec2 cell = vec2(mod(index, sheets.x), floor(index / sheets.x));
  if (cell.y >= sheets.y) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec2 size = vec2(aspect, 1.) / sheets;
  vec2 middle = (cell + .5) * size;
  vec2 start = vec2(origin.x * aspect, origin.y);
  float far = length(middle - start) / length(vec2(max(start.x, aspect - start.x), max(start.y, 1. - start.y)));
  float begins = .02 + far * .68 + seed.x * .06;
  float u = clamp((progress - begins) / .36, 0., 1.);
  lift = u;
  on = position.xy + .5;
  from = (cell + on) / sheets;
  kind = far + (seed.w - .5) * .3;

  // The edge the wind gets under comes up first, then the sheet lets go and tumbles away.
  float loose = smoothstep(.0, .35, u), go = u * u;
  vec2 local = position.xy * size * 1.002;
  float bend = (local.x + size.x * .5) / size.x; // 0 at the edge that holds
  float curl = sin(min(1., u * 2.2) * 3.14159) * .9 + .35 * go * sin(time * 5. + seed.y * 20.);
  vec3 sheet = vec3(local, 0.);
  sheet.z += bend * bend * size.x * curl * .8;
  sheet.x -= bend * bend * size.x * abs(curl) * .18;
  vec3 n = normalize(vec3(-2. * bend * curl * .8, 0., 1.));
  vec3 axis = normalize(vec3(.35 * (seed.y - .5), 1., .5 * (seed.z - .5)));
  mat3 turn = turned(axis, -(go * (3.6 + 3.2 * seed.y) + loose * .45)) * turned(vec3(0., 0., 1.), go * (seed.z - .5) * 2.4);
  sheet = turn * sheet;
  facing = turn * n;
  vec3 at = vec3(middle, 0.);
  at.x -= go * (middle.x + .15 + .5 * seed.z) + loose * .02; // out to the left, where the wind goes
  at.y -= go * (.10 + .42 * seed.w) - .05 * sin(u * 6.28 + seed.x * 6.) * u;
  at.z += pow(u, 1.5) * (.45 + .45 * seed.x);
  vec2 push = at.xy - touch.xy;
  at.xy += normalize(push + 1e-4) * touch.z * .16 * loose * exp(-dot(push, push) / .05); // out of the pointer's way
  gl_Position = seen(at + sheet);
}`;

const sheet = /* glsl */ `
in vec2 on;
in vec2 from;
in vec3 facing;
in float lift;
in float kind;
out vec4 colour;
uniform sampler2D printed;
void main() {
  vec3 n = normalize(facing);
  bool front = n.z > 0.;
  vec3 c;
  if (front) {
    c = hereAt(without(from, smoothstep(0., .08, lift)));
  } else {
    vec2 page = vec2(kind > .5 ? .5 : 0., kind > .42 ? .5 : 0.);
    if (kind <= .42) page.x = kind > .21 ? .5 : 0.;
    c = texture(printed, page + vec2(1. - on.x, on.y) * .5).rgb;
  }
  float light = .58 + .52 * max(0., dot(front ? n : -n, normalize(vec3(.55, -.45, .75))));
  float lifted = smoothstep(0., .12, lift);
  c *= mix(1., light, lifted * (front ? .75 : 1.));
  vec2 q = min(on, 1. - on);
  c = mix(c, vec3(.96, .92, .82) * light, (1. - smoothstep(.0, .022, min(q.x * .78, q.y))) * lifted * (front ? .8 : 0.)); // its paper edge
  vec2 soft_ = fwidth(on) * 1.2;
  float cover = mix(1., smoothstep(0., soft_.x, q.x) * smoothstep(0., soft_.y, q.y), lifted);
  cover *= smoothstep(1., .95, progress);
  if (cover < .01) discard;
  colour = vec4(c + breathe(vec2(from.x * aspect, from.y)) * (1. - lifted), cover);
}`;

export const pages: MakePassage = (common) => {
  const plane = new PlaneGeometry(1, 1, 8, 2);
  const geometry = new InstancedBufferGeometry();
  geometry.index = plane.index;
  geometry.setAttribute("position", plane.getAttribute("position"));
  const seeds = new Float32Array(MOST * 4);
  let value = 71;
  for (let i = 0; i < seeds.length; i += 1) {
    value = (value * 16807) % 2147483647;
    seeds[i] = value / 2147483647;
  }
  geometry.setAttribute("seed", new InstancedBufferAttribute(seeds, 4));
  geometry.setAttribute("index", new InstancedBufferAttribute(Float32Array.from({ length: MOST }, (_, i) => i), 1));
  geometry.instanceCount = MOST;
  const own = { printed: { value: printed() }, sheets: { value: new Vector2(1, 1) } };
  const { scene, dispose } = stage(common, [
    { fragment: behind, order: 0 },
    { fragment: sheet, vertex, geometry, order: 2, solid: true, uniforms: own },
  ]);
  return {
    scene,
    dispose() {
      dispose();
      own.printed.value.dispose();
    },
    update() {
      const { across, down } = sheetsFor(common.aspect.value);
      own.sheets.value.set(across, down);
      common.rim.value.set(0, 0, 0);
      common.swap.value.set(0.3, 0.75);
    },
  };
};
