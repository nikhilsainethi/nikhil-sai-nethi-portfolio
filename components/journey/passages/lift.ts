/**
 * The core to the roof. The floor is a lift: the rings of servers slide down past the explorer,
 * then their top edge comes down too, and there is the sky. The beam of light stands in the
 * same spot in both films, so it is the one thing that never moves.
 *
 * The hall is a cylinder with a floor every TIER metres (tools/blender/journey/core.py). So
 * what a point of its wall will look like in a moment is what is further up the wall now.
 */
import { Vector2, Vector3 } from "three";
import { cameraFor, walked } from "./camera";
import { during, soft, stage, type MakePassage } from "./stage";

/** From core.py and datacenter.py. */
export const HALL = { radius: 18.4, tier: 3, beam: [4.4, 12] as [number, number] };
/** How far up the roof is. */
export const TOP = 72;
const ARRIVED = 0.92;

/** How far the lift has gone up, in metres. */
export const heightAt = (progress: number) => TOP * soft(during(progress, 0, ARRIVED));

const fragment = /* glsl */ `
in vec2 screen;
out vec4 colour;
uniform vec3 eye, forward, right, up;
uniform vec2 focal, beam;
uniform float height, speed;
const float RADIUS = ${HALL.radius.toFixed(2)}, TIER = ${HALL.tier.toFixed(2)}, TOP = ${TOP.toFixed(2)};
const int SAMPLES = 16;

vec2 pictureOf(vec3 at) {
  vec3 from = at - eye;
  float depth = dot(from, forward);
  return vec2(.5 + focal.x * dot(from, right) / depth, .5 - focal.y * dot(from, up) / depth);
}
vec2 aside(vec2 uv) { return without((uv - crop.zw) / crop.xy, 1.); }

// The wall as it was before the lift moved. Its floors are alike, so there is always one of them in the picture.
// The nearer that floor is to coming round again, the more of the samples take the one below it, as lot decides.
vec3 wallAt(vec2 foot, float z, float shift, float lot) {
  float part = mod(shift, TIER);
  vec2 above = pictureOf(vec3(foot, z + part));
  bool under = z + part - TIER > .06 && (above.y < .002 || smoothstep(.3, 1., part / TIER) > lot);
  return hereAt(aside(under ? pictureOf(vec3(foot, z + part - TIER)) : above));
}

void main() {
  vec2 p = vec2(screen.x * aspect, screen.y), uv = screen * crop.xy + crop.zw;
  vec3 ray = forward + right * (uv.x - .5) / focal.x + up * (.5 - uv.y) / focal.y;
  float jitter = fract(52.9829 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711, .00584)))); // even between neighbours: random would sparkle
  float rushing = smoothstep(0., 5., speed);
  vec3 sky = thereAt(without(screen, smoothstep(1., .9, progress)));

  // Where this ray meets the wall.
  vec2 off = eye.xy - beam;
  float a = dot(ray.xy, ray.xy), b = dot(off, ray.xy), c0 = dot(off, off) - RADIUS * RADIUS;
  float far = (-b + sqrt(b * b - a * c0)) / a;
  float z = eye.z + far * ray.z;
  vec2 foot = eye.xy + far * ray.xy;

  vec3 c;
  if (z > 0.) {
    vec3 sum = vec3(0.);
    for (int i = 0; i < SAMPLES; i++) {
      float shift = height - speed * (float(i) + jitter) / float(SAMPLES);
      float at = z + shift; // how high up the hall this is
      vec3 one = at > TOP ? sky : wallAt(foot, z, shift, fract(jitter + float(i) * .618)) * (1. + rushing * .7);
      one += vec3(.55, .93, 1.) * smoothstep(.34, .10, abs(at - TOP)) * step(1e-4, progress); // the rim
      sum += one;
    }
    c = sum / float(SAMPLES);
  } else {
    vec3 down = eye + ray * (-eye.z / ray.z);
    float out_ = distance(down.xy, beam), turn = atan(down.y - beam.y, down.x - beam.x);
    vec3 polished = hereAt(uv);
    polished *= 1. + rushing * .55 * (noise(vec2(turn * 26., height * .5)) - .35); // the lights run past in it too
    // The roof spreads from the beam, behind a ring of light.
    float ring = 27. * pow(smoothstep(.44, .96, progress), 1.4);
    c = mix(thereAt(uv), polished, smoothstep(ring - .5, ring + .05, out_));
    float near = abs(out_ - ring);
    c += (vec3(.60, .95, 1.) * smoothstep(.16, .04, near) + vec3(.10, .42, .55) * exp(-near * 1.1)) * smoothstep(.44, .52, progress) * smoothstep(.96, .8, progress);
  }
  float close = length(p - touch.xy);
  c += touch.z * vec3(.10, .28, .34) * exp(-close * close * 16.) * rushing;
  colour = vec4(c + breathe(p), 1.);
}`;

export const lift: MakePassage = (common) => {
  const own = {
    eye: { value: new Vector3() },
    forward: { value: new Vector3() },
    right: { value: new Vector3() },
    up: { value: new Vector3() },
    focal: { value: new Vector2() },
    beam: { value: new Vector2() },
    height: { value: 0 },
    speed: { value: 0 },
  };
  const { scene, dispose } = stage(common, [{ fragment, order: 0, uniforms: own }]);
  return {
    scene,
    dispose,
    update({ progress, step }) {
      const camera = cameraFor(common.aspect.value < 1 ? "tall" : "wide", "open");
      own.eye.value.set(...camera.eye);
      own.forward.value.set(...camera.forward);
      own.right.value.set(...camera.right);
      own.up.value.set(...camera.up);
      own.focal.value.set(...camera.focal);
      const [x, y] = walked(step);
      own.beam.value.set(HALL.beam[0] - x, HALL.beam[1] - y);
      own.height.value = heightAt(progress);
      own.speed.value = heightAt(progress) - heightAt(Math.max(0, progress - 0.035));
      const rushing = Math.sin(Math.PI * during(progress, 0.05, 0.95)) ** 2;
      common.rim.value.set(0.5, 0.85, 1).multiplyScalar(1.1 * rushing);
      common.swap.value.set(0.5, 0.86);
    },
  };
};
