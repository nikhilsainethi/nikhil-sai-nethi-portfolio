/**
 * The first signal to California. The daylight on the explorer's phone lifts out of their
 * hand. The phone turns over to show a boarding pass on its back, turns again, and grows
 * until the explorer has walked into the place on its screen.
 */
import { ExtrudeGeometry, Matrix3, Shape, Vector3 } from "three";
import { boardingPass } from "./paper";
import { during, soft, solidVertex, stage, type MakePassage } from "./stage";

const HALF: [number, number] = [0.25, 0.5]; // a phone one screen tall
const THICK = 0.035;

function phoneShape() {
  const [w, h] = HALF;
  const r = 0.055;
  const shape = new Shape();
  shape.moveTo(-w + r, -h);
  shape.lineTo(w - r, -h).absarc(w - r, -h + r, r, -Math.PI / 2, 0, false);
  shape.lineTo(w, h - r).absarc(w - r, h - r, r, 0, Math.PI / 2, false);
  shape.lineTo(-w + r, h).absarc(-w + r, h - r, r, Math.PI / 2, Math.PI, false);
  shape.lineTo(-w, -h + r).absarc(-w + r, -h + r, r, Math.PI, Math.PI * 1.5, false);
  return shape;
}

/** Where the phone is at a point of the passage: middle, height, and how far it has turned. */
export function phoneAt(progress: number, { aspect, hand }: { aspect: number; hand: { x: number; y: number } }) {
  const rise = soft(during(progress, 0, 0.46));
  const grow = during(progress, 0.6, 0.98) ** 2.2;
  const wide = aspect > 1;
  const middle = { x: aspect * (wide ? 0.63 : 0.56), y: wide ? 0.4 : 0.33 };
  // Lying down it has to be as wide as the window, and standing up as tall, with its rounded corners outside.
  const full = 2.6 * (wide ? Math.max(aspect, 2) : Math.max(1, aspect * 2));
  const x = hand.x + (middle.x - hand.x) * rise;
  const y = hand.y + (middle.y - hand.y) * rise;
  return {
    x: x + (aspect / 2 - x) * soft(grow),
    y: y + (0.5 - y) * soft(grow),
    height: (0.05 + (wide ? 0.5 : 0.36) * rise) * (1 - grow) + full * grow,
    flip: Math.PI * (soft(during(progress, 0.08, 0.38)) + soft(during(progress, 0.5, 0.78))),
    roll: (-Math.PI / 2) * (soft(during(progress, 0.1, 0.38)) + (wide ? 0 : soft(during(progress, 0.5, 0.78)))),
  };
}

const vertex = /* glsl */ `
in vec3 position;
in vec3 normal;
uniform mat3 turn;
uniform vec3 at;
uniform float size;
out vec3 facing;
out vec3 local;
${solidVertex}
void main() {
  local = position;
  facing = turn * normal;
  vec3 out_ = turn * position * size;
  out_.z *= .55; // so a big phone never pokes through the window
  gl_Position = seen(vec3(at.xy, at.z) + out_);
}`;

const night = /* glsl */ `
in vec2 screen;
out vec4 colour;
uniform vec3 at;
uniform float size;
void main() {
  vec2 p = vec2(screen.x * aspect, screen.y);
  float near = length((p - at.xy) * vec2(1., .9)) / (.16 + size * .75);
  float day = smoothstep(.04, .5, progress);
  vec3 c = here(screen);
  c += day * vec3(1., .66, .30) * (.10 * exp(-near * near * 1.8) + (.16 * dot(c, vec3(.33)) + .012) * exp(-near * near * .55)); // daylight falling out of it
  colour = vec4(c + breathe(p), 1.);
}`;

const phone = /* glsl */ `
in vec3 facing;
in vec3 local;
out vec4 colour;
uniform sampler2D pass;
uniform vec2 window_;
void main() {
  vec2 screen = vec2(gl_FragCoord.x / window_.x, 1. - gl_FragCoord.y / window_.y);
  vec3 n = normalize(facing);
  float light = .42 + .5 * max(0., dot(n, normalize(vec3(-.4, -.7, .8)))) ;
  float solid = 1. - figure(screen).r; // the phone is behind the explorer, until its screen has taken them in
  vec3 c = vec3(.050, .062, .075) * (.6 + light) + vec3(.55, .95, .9) * pow(max(0., 1. - abs(n.z)), 3.) * .22;
  vec2 q = abs(local.xy);
  vec2 corner = q - (vec2(${HALF[0]}, ${HALF[1]}) - .062);
  float edge = length(max(corner, 0.)) + min(max(corner.x, corner.y), 0.) - .044;
  float glass = smoothstep(.003, -.003, edge);
  if (local.z > ${(THICK * 0.49).toFixed(4)}) {
    // a window onto the next place, exactly where that place will be
    vec3 day = there(screen) + breathe(vec2(screen.x * aspect, screen.y));
    float shine = smoothstep(.10, .0, abs(local.x + local.y * .5 + .08)) * .05 * abs(sin(progress * 9.));
    c = mix(c, day * mix(1.12, 1., smoothstep(.5, .9, progress)) + shine, glass);
    solid = max(solid, glass);
  } else if (local.z < ${(-THICK * 0.49).toFixed(4)}) {
    vec2 uv = vec2(.5 - local.y / ${(HALF[1] * 2 * 0.94).toFixed(3)}, .5 - local.x / ${(HALF[0] * 2 * 0.88).toFixed(3)});
    vec3 card = texture(pass, uv).rgb * (.55 + light * .62);
    c = mix(c, card, glass);
  }
  colour = vec4(c, solid);
}`;

export const flip: MakePassage = (common) => {
  const body = new ExtrudeGeometry(phoneShape(), { depth: THICK, bevelEnabled: false, curveSegments: 10 });
  body.translate(0, 0, -THICK / 2);
  const own = {
    turn: { value: new Matrix3() },
    at: { value: new Vector3() },
    size: { value: 0.05 },
    pass: { value: boardingPass() },
    window_: common.window_,
  };
  const { scene, dispose } = stage(common, [
    { fragment: night, order: 0, uniforms: own },
    { fragment: phone, vertex, geometry: body, order: 2, solid: true, uniforms: own },
  ], 1);
  return {
    scene,
    dispose() {
      dispose();
      own.pass.value.dispose();
    },
    update({ progress, origin, touch }) {
      const aspect = common.aspect.value;
      const { x, y, height, flip: turned, roll } = phoneAt(progress, { aspect, hand: { x: origin.x * aspect, y: origin.y } });
      own.at.value.set(x, y, 0);
      own.size.value = height;
      // It leans towards the pointer, and straightens before you walk through it.
      const lean = touch.strength * (1 - soft(during(progress, 0.62, 0.86))) * soft(during(progress, 0.02, 0.2));
      const tiltX = lean * Math.max(-1, Math.min(1, touch.y - y)) * -0.6;
      const tiltY = lean * Math.max(-1, Math.min(1, touch.x - x)) * 0.6;
      const [cr, sr] = [Math.cos(roll), Math.sin(roll)];
      const [cy, sy] = [Math.cos(turned + tiltY), Math.sin(turned + tiltY)];
      const [cx, sx] = [Math.cos(tiltX), Math.sin(tiltX)];
      // roll in its own plane, then turn over, then tilt
      own.turn.value.set(
        cy * cr, -cy * sr, sy,
        cx * sr + sx * sy * cr, cx * cr - sx * sy * sr, -sx * cy,
        sx * sr - cx * sy * cr, sx * cr + cx * sy * sr, cx * cy,
      );
      common.rim.value.set(1, 0.78, 0.45).multiplyScalar(0.45 * soft(during(progress, 0.05, 0.4)) * (1 - soft(during(progress, 0.75, 0.95))));
      common.swap.value.set(2, 3); // never: the figure changes where the screen covers it
    },
  };
};
