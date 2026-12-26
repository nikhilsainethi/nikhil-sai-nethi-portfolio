/**
 * The camera the films were made with, as in tools/blender/journey/film.py. It lets a passage
 * know where in the scene each point of a picture is. Lengths are in metres from the
 * explorer's feet: x to the right, y the way they walk, z up.
 */
import { FILM, STEP, type Shape } from "@/lib/journey";

export type Vector = [x: number, y: number, z: number];

const SENSOR = 36;
const EYE: Vector = [-0.5, -7.5, 1.38];
const LOOK: Vector = [0.62, 4.0, 1.93];
/** The lens, and how far to the right and up it looks: along the walk, and from the core to the roof. */
const LENS = {
  wide: { walk: { lens: 35, right: 0, up: 0.32 }, open: { lens: 23, right: 0, up: 1.55 } },
  tall: { walk: { lens: 38, right: 0.75, up: 0.32 }, open: { lens: 28, right: 0.75, up: 0.34 } },
};
export type View = keyof (typeof LENS)["wide"];

const STEP_LENGTH = 0.64;
const HEADING = (3.3 * Math.PI) / 180; // the way the explorer faces where two scenes meet

/** How far the explorer has walked after some frames of a passage. */
export function walked(frames: number): [x: number, y: number] {
  const far = (frames / STEP) * STEP_LENGTH;
  return [Math.sin(HEADING) * far, Math.cos(HEADING) * far];
}

const dot = (a: Vector, b: Vector) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a: Vector): Vector => {
  const length = Math.hypot(...a);
  return [a[0] / length, a[1] / length, a[2] / length];
};
const cross = (a: Vector, b: Vector): Vector => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** Where the camera is, which way it faces, and how large a metre is in the picture one metre away, in shares of its sides. */
export function cameraFor(shape: Shape, view: View) {
  const { lens, right: aside, up: rise } = LENS[shape][view];
  const forward = unit([LOOK[0] + aside - EYE[0], LOOK[1] - EYE[1], LOOK[2] + rise - EYE[2]]);
  const right = unit(cross(forward, [0, 0, 1]));
  const { width, height } = FILM[shape];
  const longest = (lens / SENSOR) * Math.max(width, height);
  return { eye: EYE, forward, right, up: cross(right, forward), focal: [longest / width, longest / height] as [number, number] };
}

/** Where a point of the scene is in the picture, in shares from the top left. */
export function pictureOf({ eye, forward, right, up, focal }: ReturnType<typeof cameraFor>, at: Vector) {
  const from: Vector = [at[0] - eye[0], at[1] - eye[1], at[2] - eye[2]];
  const depth = dot(from, forward);
  return { x: 0.5 + (focal[0] * dot(from, right)) / depth, y: 0.5 - (focal[1] * dot(from, up)) / depth };
}
