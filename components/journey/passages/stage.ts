/**
 * What every passage stands on: the two films, the explorer cut out of them, and
 * the shader code to read both. A passage draws the world changing; the explorer
 * is laid over it, walking, so nothing that happens ever hides or breaks the figure.
 *
 * Lengths are in screen heights from the top left, as in the liquid: x runs to the
 * window's aspect ratio, y runs down, and z comes out of the screen towards you.
 */
import {
  GLSL3,
  Mesh,
  PlaneGeometry,
  RawShaderMaterial,
  Scene,
  Vector2,
  Vector3,
  Vector4,
  type BufferGeometry,
  type IUniform,
  type Texture,
} from "three";
import type { Point, Shape } from "@/lib/journey";
import type { Drop } from "./liquid";

/** The view is wider from the core to the roof, so the explorer is smaller there. */
export type Cut = Shape | `${Shape}-open`;
/** The part of a film the cut-outs cover, and an ellipse around the figure, both in shares of the picture. */
export const FIGURE: Record<Cut, { box: [number, number, number, number]; body: [number, number, number, number] }> = {
  wide: { box: [568 / 1600, 488 / 900, 296 / 1600, 392 / 900], body: [0.449, 0.77, 0.09, 0.228] },
  tall: { box: [76 / 720, 672 / 1280, 248 / 720, 344 / 1280], body: [0.283, 0.662, 0.175, 0.14] },
  "wide-open": { box: [640 / 1600, 576 / 900, 200 / 1600, 288 / 900], body: [0.46, 0.798, 0.066, 0.155] },
  "tall-open": { box: [140 / 720, 656 / 1280, 192 / 720, 272 / 1280], body: [0.325, 0.619, 0.126, 0.107] },
};

/** One moment of a passage. */
export type PassageFrame = {
  progress: number;
  /** The shared frame, 0 to 24. */
  step: number;
  /** The pointer, and how strongly it presses. */
  touch: Point & { strength: number };
  /** Where it begins: the tower, the phone, the notebook. A share of the window. */
  origin: Point;
  /** Where the path disappears. A share of the window. */
  ahead: Point;
  drops: Drop[];
};

export type Common = ReturnType<typeof commonUniforms>;
export function commonUniforms(textures: [Texture, Texture, Texture, Texture], figure: Texture) {
  return {
    here0: { value: textures[0] },
    here1: { value: textures[1] },
    there0: { value: textures[2] },
    there1: { value: textures[3] },
    hereBlend: { value: 0 },
    thereBlend: { value: 0 },
    figureMap: { value: figure },
    hasFigure: { value: 0 },
    figureBox: { value: new Vector4(0, 0, 1, 1) },
    body: { value: new Vector4(0.5, 0.75, 0.1, 0.25) },
    crop: { value: new Vector4(1, 1, 0, 0) }, // scale and offset from the window to the picture
    aspect: { value: 1 },
    /** The canvas in its own pixels. */
    window_: { value: new Vector2(1, 1) },
    pixel: { value: 0.001 },
    time: { value: 0 },
    mist: { value: new Vector3() },
    dust: { value: 0 },
    rain: { value: 0 },
    progress: { value: 0 },
    stride: { value: 0 },
    touch: { value: new Vector3() },
    origin: { value: new Vector2() },
    ahead: { value: new Vector2(0.5, 0.6) },
    /** Light from behind the explorer. */
    rim: { value: new Vector3() },
    /** When the figure changes from the place it leaves to the one it reaches. */
    swap: { value: new Vector2(0.3, 0.7) },
  };
}

export const flatVertex = /* glsl */ `
in vec3 position;
out vec2 screen;
void main() {
  screen = vec2(position.x * .5 + .5, .5 - position.y * .5); // from the top left, like the page
  gl_Position = vec4(position.xy, 0., 1.);
}`;

/** For things in front of the picture. z = 0 is the picture itself, so what starts there starts exactly in place. */
export const solidVertex = /* glsl */ `
uniform float aspect;
const float EYE = 1.6;
vec4 seen(vec3 at) {
  float w = max(.02, (EYE - at.z) / EYE);
  vec2 middle = vec2(aspect * .5, .5);
  vec2 flat_ = middle * w + (at.xy - middle);
  return vec4(flat_.x / aspect * 2. - w, w - flat_.y * 2., clamp(-at.z * .12, -1., 1.) * w, w);
}
mat3 turned(vec3 axis, float angle) {
  float c = cos(angle), s = sin(angle), k = 1. - c;
  return mat3(
    k * axis.x * axis.x + c, k * axis.x * axis.y + s * axis.z, k * axis.x * axis.z - s * axis.y,
    k * axis.x * axis.y - s * axis.z, k * axis.y * axis.y + c, k * axis.y * axis.z + s * axis.x,
    k * axis.x * axis.z + s * axis.y, k * axis.y * axis.z - s * axis.x, k * axis.z * axis.z + c);
}`;

export const films = /* glsl */ `
precision highp float;
uniform sampler2D here0, here1, there0, there1, figureMap;
uniform float hereBlend, thereBlend, hasFigure, aspect, pixel, time, dust, rain, progress, stride;
uniform vec3 mist, touch;
uniform vec4 crop, figureBox, body;
uniform vec2 origin, ahead;

vec3 hereAt(vec2 uv) { return mix(texture(here0, uv).rgb, texture(here1, uv).rgb, hereBlend); }
vec3 thereAt(vec2 uv) { return mix(texture(there0, uv).rgb, texture(there1, uv).rgb, thereBlend); }
vec3 here(vec2 at) { return hereAt(at * crop.xy + crop.zw); }
vec3 there(vec2 at) { return thereAt(at * crop.xy + crop.zw); }

// The same point with the explorer taken out of the picture: their place is filled from either side.
vec2 without(vec2 at, float amount) {
  vec2 uv = at * crop.xy + crop.zw, d = uv - body.xy;
  float wide = body.z * sqrt(max(0., 1. - d.y * d.y / (body.w * body.w)));
  if (abs(d.x) < wide) uv.x = mix(uv.x, body.x + (d.x < 0. ? -1. : 1.) * (2. * wide - abs(d.x)), amount);
  return uv;
}

// The explorer: how solid in the place they leave, and in the one they reach.
vec2 figureCell(float n, vec2 uv) { return texture(figureMap, (vec2(mod(n, 5.), floor(n / 5.)) + uv) / 5.).rg; }
vec2 figure(vec2 at) {
  vec2 uv = (at * crop.xy + crop.zw - figureBox.xy) / figureBox.zw;
  if (min(uv.x, uv.y) < .004 || max(uv.x, uv.y) > .996) return vec2(0.);
  float low = min(floor(stride + 1e-4), 24.);
  return hasFigure * mix(figureCell(low, uv), figureCell(min(low + 1., 24.), uv), smoothstep(.25, .75, stride - low));
}

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y);
}

// Mist, lit dust and rain over the film, so a place still breathes while you stand in it.
vec3 breathe(vec2 p) {
  float drift = noise(p * vec2(1.5, 3.4) + vec2(time * .035, time * .008)) * .6 + noise(p * vec2(3.4, 7.) - vec2(time * .05, 0.)) * .4;
  vec3 light = mist * max(0., drift - .42) * smoothstep(.05, .5, p.y) * smoothstep(1.05, .6, p.y);
  for (float layer = 0.; layer < 2. && dust > 0.; layer++) {
    float size = 7. + layer * 6.;
    vec2 q = p * size + vec2(time * (.10 + layer * .05), -time * .06 + layer * 7.3);
    vec2 cell = floor(q);
    float seed = hash(cell + layer * 17.);
    if (seed < .45) continue;
    vec2 at = .5 + .32 * vec2(sin(time * .5 + seed * 40.), cos(time * .4 + seed * 23.));
    float glow = smoothstep(.035 + seed * .02, 0., length(fract(q) - at));
    light += dust * vec3(1., .86, .55) * glow * glow * (.25 + .25 * sin(time * .9 + seed * 60.)) * smoothstep(.95, .3, p.y);
  }
  for (float layer = 0.; layer < 3. && rain > 0.; layer++) {
    vec2 q = vec2((p.x + p.y * .05) * (30. + layer * 24.), p.y * (1.5 + layer * .6));
    float column = floor(q.x);
    float seed = hash(vec2(column, layer * 9.7));
    q.y -= time * (2.5 + seed) + seed * 17.;
    float drop = hash(vec2(column + layer * 5.3, mod(floor(q.y), 512.)));
    if (drop < .55) continue;
    float along = fract(q.y);
    float streak = smoothstep(.72, .97, along) * smoothstep(1., .985, along) * smoothstep(.09, 0., abs(fract(q.x) - .5));
    light += rain * vec3(.62, .80, 1.) * streak * drop * (.26 - layer * .06);
  }
  return light;
}
`;

const explorerFragment = /* glsl */ `
in vec2 screen;
out vec4 colour;
uniform vec3 rim;
uniform vec2 swap;
void main() {
  float turn = smoothstep(swap.x, swap.y, progress);
  vec2 cut = figure(screen);
  float solid = mix(cut.r, cut.g, turn);
  if (solid < .004) discard;
  vec2 reach = vec2(.008 / aspect, .008);
  float inside = 0.;
  for (int i = 0; i < 6; i++) {
    float a = float(i) * 1.0472;
    vec2 near = figure(screen + vec2(cos(a), sin(a)) * reach);
    inside += mix(near.r, near.g, turn) / 6.;
  }
  vec3 lit = mix(here(screen), there(screen), turn);
  colour = vec4(lit + rim * (1. - inside) * (.35 + lit) + breathe(vec2(screen.x * aspect, screen.y)), solid);
}`;

export type Passage = {
  scene: Scene;
  update: (frame: PassageFrame) => void;
  dispose: () => void;
};
export type MakePassage = (common: Common) => Passage;

type Layer = {
  fragment: string;
  vertex?: string;
  geometry?: BufferGeometry;
  uniforms?: Record<string, IUniform>;
  /** Drawn in this order. The explorer is usually at 5. */
  order: number;
  /** Solid things hide each other by distance. */
  solid?: boolean;
};

/** Everything a passage draws, in order, and one place to throw it all away. `explorer` is where the figure comes in that order. */
export function stage(common: Common, layers: Layer[], explorer: number | null = 5) {
  const scene = new Scene();
  const all: Layer[] = explorer === null ? layers : [...layers, { fragment: explorerFragment, order: explorer }];
  const made = all.map(({ fragment, vertex = flatVertex, geometry = new PlaneGeometry(2, 2), uniforms = {}, order, solid = false }) => {
    const material = new RawShaderMaterial({
      glslVersion: GLSL3,
      vertexShader: vertex,
      fragmentShader: films + fragment,
      uniforms: { ...common, ...uniforms },
      transparent: order > 0,
      depthTest: solid,
      depthWrite: solid,
      side: 2, // both faces
    });
    const mesh = new Mesh(geometry, material);
    mesh.frustumCulled = false;
    mesh.renderOrder = order;
    scene.add(mesh);
    return mesh;
  });
  return {
    scene,
    dispose: () =>
      made.forEach((mesh) => {
        mesh.geometry.dispose();
        mesh.material.dispose();
      }),
  };
}

/** From 0 to 1 between two points of a passage. */
export const during = (progress: number, from: number, to: number) => Math.min(1, Math.max(0, (progress - from) / (to - from)));
export const soft = (t: number) => t * t * (3 - 2 * t);
