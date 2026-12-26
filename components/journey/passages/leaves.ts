/** Boston to the lookout. The calm one: autumn starts at the far end of the pier and comes nearer, and its leaves blow past the explorer. */
import { InstancedBufferAttribute, InstancedBufferGeometry, PlaneGeometry } from "three";
import { mapleLeaf } from "./paper";
import { solidVertex, stage, type MakePassage } from "./stage";

const LEAVES = 260;
/** How far out of the picture the explorer walks. Leaves nearer than this pass in front. */
const EXPLORER = -0.6;

const ground = /* glsl */ `
in vec2 screen;
out vec4 colour;
void main() {
  vec2 p = vec2(screen.x * aspect, screen.y);
  float level = ahead.y;
  float below = max(0., screen.y - level) / (1. - level), above = max(0., level - screen.y) / level;
  float near = below > 0. ? below : above * .82;      // 0 where the path ends, 1 at your feet and overhead
  float far = 1. / (near + .16);
  vec2 lie = vec2((p.x - ahead.x * aspect) * far * 1.7, log(near + .16) * 6. + (below > 0. ? 0. : 40.)); // shrinks with distance, like the ground does
  float patches = noise(lie * .8) * .5 + noise(lie * 2.3 + 7.) * .32 + noise(lie * 6.1 + 3.) * .18;
  float side = abs(p.x - ahead.x * aspect) / max(aspect, 1.);
  float turns = near * .62 + patches * .34 + side * .12;
  float front = progress * 1.34 - .14 - turns;
  float autumn = smoothstep(-.012, .035, front);
  float edge = smoothstep(-.10, 0., front) * smoothstep(.13, .015, front);
  vec3 before = here(screen), after = there(screen);
  float going = smoothstep(.0, .3, progress) * smoothstep(1., .7, progress);
  before = mix(before, before * vec3(1.18, .94, .70), smoothstep(-.42, 0., front) * going); // the light turns first
  vec3 c = mix(before, after, autumn);
  c += edge * going * vec3(1., .46, .10) * (.10 + .38 * patches);
  colour = vec4(c + breathe(p), 1.);
}`;

const vertex = /* glsl */ `
in vec3 position;
in vec4 seed;
in vec4 more;
uniform float progress, time;
uniform vec2 ahead;
uniform vec3 touch;
out vec2 on;
out vec3 facing;
out float depth;
out float tint;
out float shown;
${solidVertex}
void main() {
  float begins = seed.x * .58, u = clamp((progress - begins) / .42, 0., 1.);
  on = position.xy + .5;
  tint = more.x;
  shown = smoothstep(0., .12, u) * smoothstep(1., .9, u);
  // From the end of the path, spreading as it comes, past you on either side.
  float t = u + sin(time * .5 + seed.y * 20.) * .006;
  float z = mix(-9., 1.45, pow(t, .62));
  float angle = seed.y * 6.28318 + t * (1.2 + more.y * 2.2);
  float wide = (.10 + 1.15 * sqrt(seed.z)) * (.35 + .65 * t);
  vec2 lead = vec2(ahead.x * aspect, ahead.y);
  vec2 middle = vec2(aspect * .5, .5);
  float back = (1.6 - z) / 1.6;
  vec3 at = vec3(middle + (lead - middle) * back * (1. - .35 * t) + vec2(cos(angle) * wide * 1.25, sin(angle) * wide * .8 - .12 + .10 * sin(t * 9. + seed.w * 6.)), z);
  at.xy += .03 * vec2(sin(time * 1.1 + seed.w * 30.), cos(time * .9 + seed.x * 30.));
  vec2 onScreen = middle + (at.xy - middle) / back;
  vec2 push = onScreen - touch.xy;
  at.xy += normalize(push + 1e-4) * touch.z * .22 * back * exp(-dot(push, push) / .04);
  vec3 axis = normalize(vec3(seed.y - .5, seed.z - .5, more.z - .5) + 1e-3);
  mat3 turn = turned(axis, more.w * 6.28 + t * (7. + 9. * seed.w) + time * .7 * (more.y - .5));
  facing = turn * vec3(0., 0., 1.);
  float size = (.055 + .055 * more.y) * step(.001, shown);
  depth = z;
  gl_Position = seen(at + turn * vec3(position.xy * size, 0.));
}`;

const leaf = /* glsl */ `
in vec2 on;
in vec3 facing;
in float depth;
in float tint;
in float shown;
out vec4 colour;
uniform sampler2D shape;
uniform float front;
void main() {
  if ((depth > ${EXPLORER.toFixed(2)}) != (front > .5)) discard;
  vec4 leaf = texture(shape, on);
  float cover = smoothstep(.35, .65, leaf.a) * shown;
  if (cover < .02) discard;
  vec3 c = tint < .4 ? mix(vec3(.82, .30, .07), vec3(.95, .50, .10), tint * 2.5) : tint < .75 ? vec3(.93, .64, .16) : vec3(.62, .13, .07);
  float light = .45 + .55 * abs(dot(normalize(facing), normalize(vec3(.35, -.5, .8))));
  c *= (.55 + .45 * leaf.r) * light;
  c = mix(c, vec3(.80, .62, .58), smoothstep(-2., -9., depth) * .55); // the morning haze between you and it
  colour = vec4(c, cover);
}`;

export const leaves: MakePassage = (common) => {
  const plane = new PlaneGeometry(1, 1);
  const shape = { value: mapleLeaf() };
  const seeds = new Float32Array(LEAVES * 8);
  let value = 1977;
  for (let i = 0; i < seeds.length; i += 1) {
    value = (value * 16807) % 2147483647;
    seeds[i] = value / 2147483647;
  }
  const geometry = () => {
    const made = new InstancedBufferGeometry();
    made.index = plane.index;
    made.setAttribute("position", plane.getAttribute("position"));
    made.setAttribute("seed", new InstancedBufferAttribute(seeds.slice(0, LEAVES * 4), 4));
    made.setAttribute("more", new InstancedBufferAttribute(seeds.slice(LEAVES * 4), 4));
    made.instanceCount = LEAVES;
    return made;
  };
  const { scene, dispose } = stage(common, [
    { fragment: ground, order: 0 },
    { fragment: leaf, vertex, geometry: geometry(), order: 3, uniforms: { shape, front: { value: 0 } } },
    { fragment: leaf, vertex, geometry: geometry(), order: 7, uniforms: { shape, front: { value: 1 } } },
  ]);
  return {
    scene,
    dispose() {
      dispose();
      shape.value.dispose();
    },
    update({ progress }) {
      const warm = Math.sin(Math.PI * Math.min(1, Math.max(0, progress))) ** 2;
      common.rim.value.set(1, 0.62, 0.32).multiplyScalar(0.7 * warm);
      common.swap.value.set(0.38, 0.72);
    },
  };
};
