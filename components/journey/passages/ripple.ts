/** The forest to the first signal, drawn. Where the drops are is worked out in liquid.ts. */
import { Vector3 } from "three";
import { DROPS, JOIN } from "./liquid";
import { stage, type MakePassage } from "./stage";

const fragment = /* glsl */ `
in vec2 screen;
out vec4 colour;
uniform vec3 drops[${DROPS}];

// Distance to the joined drops, and the direction away from them.
float field(vec2 p, out vec2 away) {
  float sum = 1e-20;
  away = vec2(0.);
  for (int i = 0; i < ${DROPS}; i++) {
    vec2 d = p - drops[i].xy;
    float l = length(d) + 1e-5;
    float w = exp(-${JOIN.toFixed(1)} * (l - drops[i].z));
    sum += w;
    away += w * d / sqrt(l * l + .0016); // level at the middle of a drop, so small ones are round
  }
  away /= sum;
  return -log(sum) / ${JOIN.toFixed(1)};
}

void main() {
  vec2 toPicture = vec2(1. / aspect, 1.);
  vec2 p = vec2(screen.x * aspect, screen.y);
  float inPlay = smoothstep(0., .06, progress) * smoothstep(1., .88, progress);
  vec2 away;
  float d = field(p, away);
  d += inPlay * .0055 * (sin(p.x * 11. + time * 1.5) + sin(p.y * 13. - time * 1.8 + 2.) + sin((p.x + p.y) * 8. + time * 1.1));
  float press = touch.z * exp(-pow(length(p - touch.xy) / .13, 2.));
  d += press * .11 * smoothstep(-.34, -.02, d); // the pointer dents the edge, never the middle

  // rings spreading from the tower, ahead of the first drop
  vec2 out_ = p - origin;
  float r = length(out_);
  float rings = inPlay * smoothstep(.75, .35, progress) * smoothstep(progress * 4.5, progress * 2., r) * exp(-r * 2.2);
  float wave = sin(r * 62. - time * 5.);
  vec2 bend = out_ / (r + 1e-4) * wave * rings * .011;
  // the surface pulls the forest in just outside its edge
  float outside = exp(-max(d, 0.) * 34.) * inPlay;
  bend += away * outside * .016;
  vec3 before = here(screen + bend * toPicture) + breathe(p);
  before += vec3(.75, 1., .92) * max(0., wave) * rings * .13;
  float shade = d + dot(away, vec2(-.35, -.8)) * .022;
  before *= 1. - .42 * smoothstep(.06, -.01, shade) * inPlay;

  float depth = clamp(-d / .085, 0., 1.);
  float slope = 1. - depth;
  vec2 lens = away * slope * slope * .038; // gentle enough that the picture bends but never folds over
  vec3 after = vec3(
    there(screen - lens * 1.07 * toPicture).r,
    there(screen - lens * toPicture).g,
    there(screen - lens * .93 * toPicture).b);
  float band = smoothstep(0., .22, depth) * smoothstep(.75, .28, depth);
  float lit = max(0., dot(away, normalize(vec2(-.45, -.9))));
  float under = max(0., dot(away, normalize(vec2(.45, .9))));
  after += (vec3(.86, 1., .97) * pow(lit, 3.) * band * .75 + vec3(.35, .9, .8) * pow(under, 2.) * band * .28 + vec3(.5, 1., .92) * pow(slope, 5.) * .22) * inPlay;

  colour = vec4(mix(before, after, smoothstep(pixel, -pixel, d)), 1.);
}`;

export const ripple: MakePassage = (common) => {
  const drops = { value: Array.from({ length: DROPS }, () => new Vector3(0, 0, -1)) };
  const { scene, dispose } = stage(common, [{ fragment, order: 0, uniforms: { drops } }], null);
  return {
    scene,
    dispose,
    update: (frame) => frame.drops.forEach((drop, i) => drops.value[i].set(drop.x, drop.y, drop.r)),
  };
};
