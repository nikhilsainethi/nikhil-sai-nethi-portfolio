/** The lookout to the machine city: the morning stretches into streaks, a tunnel closes around the path, and the streaks settle into city lights. */
import { stage, type MakePassage } from "./stage";

const fragment = /* glsl */ `
in vec2 screen;
out vec4 colour;

vec3 stretched(vec2 lead, float pull, bool arriving) {
  vec2 v = screen - lead;
  float angle = atan(v.y, v.x * aspect);
  float grain = noise(vec2(angle * 26., 3.)) * .6 + noise(vec2(angle * 74., 9.)) * .4; // some rays run further than others
  float reach = pull * (.45 + .5 * grain);
  float jitter = hash(gl_FragCoord.xy * .37);
  vec3 sum = vec3(0.);
  float total = 0.;
  for (int i = 0; i < 12; i++) {
    float t = (float(i) + jitter) / 12.;
    vec2 at = without(lead + v * (1. - reach * t), smoothstep(.02, .30, pull));
    vec3 c = arriving ? thereAt(at) : hereAt(at);
    float w = 1. + pull * 5. * dot(c, vec3(.3, .5, .2)) * grain; // bright things leave the longest streaks
    sum += c * w;
    total += w;
  }
  return sum / total;
}

void main() {
  vec2 p = vec2(screen.x * aspect, screen.y);
  vec2 lead = ahead + touch.z * (vec2(touch.x / aspect, touch.y) - ahead) * .16 * smoothstep(.1, .4, progress) * smoothstep(1., .7, progress);
  float pull = pow(smoothstep(0., .55, progress), 1.6), settle = pow(smoothstep(1., .45, progress), 1.6);
  float arrived = smoothstep(.40, .62, progress);
  vec3 picture = vec3(0.);
  if (arrived < 1.) picture += (1. - arrived) * stretched(lead, pull, false);
  if (arrived > 0.) picture += arrived * stretched(lead, settle, true);

  float tunnel = smoothstep(.16, .42, progress) * smoothstep(.88, .60, progress);
  vec2 v = p - lead * vec2(aspect, 1.);
  float r = length(v) + 1e-4, turn = atan(v.y, v.x) / 6.28318 + .5;
  vec3 streaks = vec3(0.);
  for (float layer = 0.; layer < 4.; layer++) {
    float lanes = 46. + layer * 38.;
    float lane = floor(turn * lanes), across = fract(turn * lanes) - .5;
    float seed = hash(vec2(lane, layer * 7.1 + 2.)), other = hash(vec2(lane + 31., layer * 3.7));
    float depth = .16 / r;
    float along = fract(depth * (.35 + .5 * other) + progress * (2.2 + seed * 2.4) + time * .12 + seed * 9.);
    float streak = smoothstep(0., .55, along) * smoothstep(1., .93, along) * smoothstep(.5, .06, abs(across));
    vec3 warm = mix(vec3(1., .52, .18), vec3(1., .78, .42), other);
    vec3 cold = mix(vec3(.20, .62, 1.), vec3(1., .26, .72), step(.55, other));
    streaks += mix(warm, cold, smoothstep(.36, .62, progress + (seed - .5) * .16)) * streak * step(.35, seed) * (.85 - layer * .13);
  }
  streaks *= smoothstep(.03, .30, r);
  vec3 heart = mix(vec3(1., .74, .42), vec3(.45, .72, 1.), smoothstep(.36, .62, progress));
  vec3 space = picture * .34 + streaks * .95 + heart * (.42 * exp(-r * 5.5));
  colour = vec4(mix(picture, space, tunnel) + breathe(p) * (1. - tunnel), 1.);
}`;

export const hyperspace: MakePassage = (common) => {
  const { scene, dispose } = stage(common, [{ fragment, order: 0 }]);
  return {
    scene,
    dispose,
    update({ progress }) {
      const light = Math.sin(Math.PI * Math.min(1, Math.max(0, (progress - 0.12) / 0.76))) ** 2;
      const cold = Math.min(1, Math.max(0, (progress - 0.36) / 0.26));
      common.rim.value.set(1 - 0.55 * cold, 0.7, 0.4 + 0.6 * cold).multiplyScalar(1.5 * light);
      common.swap.value.set(0.36, 0.64);
    },
  };
};
