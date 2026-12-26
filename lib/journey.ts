/**
 * The walk, as data and arithmetic. Scrolling is the only input: every function
 * here turns a scroll position into what should be on screen, so scrolling back
 * up always shows exactly what scrolling down did.
 */

export type Shape = "wide" | "tall";
export type Point = { x: number; y: number };
export type Size = { width: number; height: number };

/** Frames in one step. Both of the explorer's feet are down on every multiple of this. */
export const STEP = 12;
/** The speed the films were made for, used when the walk finishes a step by itself. */
export const FRAMES_PER_SECOND = 24;
/**
 * The last two steps in one place and the first two in the next are the same two
 * steps: same feet, same spot on screen. The world changes during them, around an
 * explorer who never stops.
 */
export const SHARED = 24;

/**
 * The two cuts of each film. `keep` says which part survives when the window
 * crops the picture (0 is the left or top edge, 1 the right or bottom), and
 * `explorer` is where the figure's hood and boots are, for tests.
 */
export const FILM: Record<Shape, Size & { keep: Point; explorer: Point[] }> = {
  wide: { width: 1600, height: 900, keep: { x: 0.47, y: 0.85 }, explorer: [{ x: 0.47, y: 0.52 }, { x: 0.48, y: 0.955 }] },
  tall: { width: 720, height: 1280, keep: { x: 0.36, y: 0.7 }, explorer: [{ x: 0.32, y: 0.51 }, { x: 0.33, y: 0.775 }] },
};

/** The last frame of a place's film. The forest's tall cut is five steps long, every other film eight. */
export const lastOf = (place: number, shape: Shape) => (place === 0 && shape === "tall" ? 60 : 96);

/** Everything a visitor can open, wherever it is in the pictures. */
export type PanelId =
  | "terminal"
  | "nokia-work"
  | "nokia"
  | "notebook"
  | "verisk-work"
  | "verisk"
  | "moodys-work"
  | "observability"
  | "signal-lab"
  | "search"
  | "google-role"
  | "model-lab"
  | "toolkit"
  | "certifications";

/** Something in a picture that opens. `on` is its name in the picture's track.json. */
export type Mark = {
  on: string;
  label: string;
  opens: PanelId;
  /** The place's own computer: what Nikhil did there. Its label stands out from the others. */
  main?: true;
  /** Put the label under the dot, where a neighbour's label would be in the way. */
  below?: Shape[];
  /** Moves the dot off the thing's lettering, in shares of the picture. */
  beside?: Record<Shape, [across: number, down: number]>;
};

/** Somewhere the explorer walks. */
export type Scene = {
  id: string;
  /** The folder its film is in. */
  film: string;
  title: string;
  /** What the picture shows, for people who cannot see it. */
  scene: string;
  base: string;
  accent: string;
  marks: Mark[];
};
/** A scene that is a part of Nikhil's career. */
export type Place = Omit<Scene, "film"> & { where: string; line: string };

const BOTH: Shape[] = ["wide", "tall"];

export const PLACES: Place[] = [
  {
    id: "forest",
    title: "The old forest",
    where: "VIT, Vellore, 2016 to 2021",
    line: "B.Tech. A paper map, a lantern, and one terminal still glowing in the ruins.",
    scene:
      "An overgrown forest at dawn. An explorer in a hooded coat and red scarf, seen from behind, carries a lantern along a stone path towards a ruined gate. An old terminal glows green among the leaves.",
    base: "#161c14",
    accent: "#f3d587",
    marks: [{ on: "terminal", label: "Read the terminal", opens: "terminal", main: true }],
  },
  {
    id: "first-signal",
    title: "First signal",
    where: "Nokia, Bangalore, 2020 to 2021",
    line: "Front Haul Gateway platform: Python wrappers for 300+ Broadcom C APIs.",
    scene:
      "A hilltop at night above a city. The same explorer holds up a phone. Ahead, a radio tower sends out glowing rings, and the city lights up beneath them. A field computer glows on a stack of equipment cases beside the path.",
    base: "#06212a",
    accent: "#93fbe5",
    marks: [
      { on: "console", label: "My work at Nokia", opens: "nokia-work", main: true },
      { on: "tower", label: "Read the case study", opens: "nokia" },
    ],
  },
  {
    id: "across-the-ocean",
    title: "Across the ocean",
    where: "Cal State East Bay, 2022 to 2023",
    line: "MS in Computer Science, Hayward, California.",
    scene:
      "Golden grass above a wide, hazy bay in the late afternoon. An airliner crosses the sky. The explorer walks a gravel path towards a campus, past a suitcase and a notebook lying open on a bench.",
    base: "#33230c",
    accent: "#ffd684",
    marks: [{ on: "notebook", label: "Open the notebook", opens: "notebook", main: true }],
  },
  {
    id: "cargo",
    title: "Cargo to the cloud",
    where: "Verisk, Boston, September to December 2023",
    line: "Software co-op: helped move a legacy application to AWS.",
    scene:
      "A wooden pier in Boston at dusk. Cranes lift crates from the harbor up to shipping containers that rest in the clouds. The explorer walks past brick warehouses and a touch screen on a post, towards the lit skyline.",
    base: "#18203a",
    accent: "#a5ece2",
    marks: [
      { on: "console", label: "My work at Verisk", opens: "verisk-work", main: true },
      { on: "crates", label: "Read the case study", opens: "verisk", beside: { wide: [0, 0], tall: [0, -0.035] } },
    ],
  },
  {
    id: "lookout",
    title: "The lookout",
    where: "Moody’s, Charlotte, 2024 to 2026",
    line: "On call for services on EKS, plus RAG search that cut query latency by about 45%.",
    scene:
      "Autumn in the Smoky Mountains at sunrise. Leaves fall around the explorer on a path to a fire lookout tower. A thin line of smoke rises from a far valley. A trail sign points to runbooks and to answers, and a laptop sits open on a tree stump.",
    base: "#2b130e",
    accent: "#ffbe74",
    marks: [
      { on: "console", label: "My work at Moody’s", opens: "moodys-work", main: true },
      { on: "tower", label: "On-call case study", opens: "observability" },
      { on: "smoke", label: "Try the signal lab", opens: "signal-lab", beside: { wide: [0, 0], tall: [0, -0.14] } },
      { on: "sign", label: "Search case study", opens: "search", beside: { wide: [0, -0.075], tall: [0, -0.05] } },
    ],
  },
  {
    id: "machine-city",
    title: "Machine city",
    where: "Google, since September 2026",
    line: "Software Engineer, AI Infrastructure. On the Unified Hardware Modeling team, for data center infrastructure.",
    scene:
      "A crowded city street at night in the rain, under neon shop signs. Among people with umbrellas, the explorer walks towards the bright open doors of a data center at the end of the street. A tall lit display stands beside the path.",
    base: "#0c0e2b",
    accent: "#84f7ec",
    marks: [
      { on: "console", label: "My role at Google", opens: "google-role", main: true, below: ["tall"] },
      { on: "hardware", label: "Try the model lab", opens: "model-lab", beside: { wide: [0.04, 0], tall: [-0.06, 0] } },
      { on: "toolkit", label: "See the toolkit", opens: "toolkit", below: BOTH, beside: { wide: [0, 0.105], tall: [0.06, 0.058] } },
      { on: "certifications", label: "See certifications", opens: "certifications", below: ["wide"], beside: { wide: [0, 0.075], tall: [-0.06, -0.058] } },
    ],
  },
];

/** Behind the city's doors: where the walk ends with who Nikhil is and how to get in touch. */
const ENDING: Scene[] = [
  {
    id: "about",
    film: "core",
    title: "The core",
    scene:
      "Inside the data center. An aisle of servers opens into a round hall, where rings of servers rise around the explorer and a beam of light stands in the middle.",
    base: "#07161d",
    accent: "#84f7ec",
    marks: [],
  },
  {
    id: "contact",
    film: "roof",
    title: "The roof",
    scene:
      "The wet roof of the data center at first light. The explorer walks towards a beam of light that rises into a violet sky, with the towers of the city all around.",
    base: "#150f2b",
    accent: "#84f7ec",
    marks: [],
  },
];

/** Every film of the walk, in order. A `place` anywhere in the walk is a position in this list. */
export const SCENES: Scene[] = [...PLACES.map((place) => ({ ...place, film: place.id })), ...ENDING];
const LAST = SCENES.length - 1;

/** What happens as the page scrolls, in order. Lengths are in screens. */
export type Segment = {
  /** `film` is a scene on its own, and `passage` changes it for the next one. The explorer walks through all of them. */
  kind: "film" | "passage";
  place: number;
  screens: number;
};

export const SEGMENTS: Segment[] = [
  { kind: "film", place: 0, screens: 2.4 }, // half a screen of it belongs to the first screen's text
  { kind: "passage", place: 0, screens: 1.1 },
  { kind: "film", place: 1, screens: 1.5 },
  { kind: "passage", place: 1, screens: 0.9 },
  { kind: "film", place: 2, screens: 1.5 },
  { kind: "passage", place: 2, screens: 0.9 },
  { kind: "film", place: 3, screens: 1.5 },
  { kind: "passage", place: 3, screens: 0.9 },
  { kind: "film", place: 4, screens: 1.5 },
  { kind: "passage", place: 4, screens: 0.9 },
  { kind: "film", place: 5, screens: 1.6 },
  { kind: "passage", place: 5, screens: 1.2 }, // through the doors
  { kind: "film", place: 6, screens: 1.8 },
  { kind: "passage", place: 6, screens: 1.4 }, // up the lift
  { kind: "film", place: 7, screens: 1.9 }, // the last one goes to the end of its film
];

const exact = (value: number) => Math.round(value * 1e9) / 1e9; // adding up tenths leaves crumbs
/** Where each segment begins, in screens from the top. */
const STARTS = SEGMENTS.map((_, i) => exact(SEGMENTS.slice(0, i).reduce((total, segment) => total + segment.screens, 0)));

export const LENGTH = exact(STARTS[STARTS.length - 1] + SEGMENTS[SEGMENTS.length - 1].screens);

export function startOf(kind: Segment["kind"], place: number): number {
  const i = SEGMENTS.findIndex((segment) => segment.kind === kind && segment.place === place);
  if (i < 0) throw new Error(`No ${kind} at place ${place}`);
  return STARTS[i];
}

/** Where the walk stops for an address: this many frames into the part of its film that a scene has to itself. */
const arriveAt = (place: number, frames: number) => {
  const film = SEGMENTS.find((segment) => segment.kind === "film" && segment.place === place)!;
  const [from, to] = ownFrames(place, "wide");
  return exact(startOf("film", place) + (film.screens * frames) / (to - from));
};

/** Every address on the page, and where it is. */
export const STOPS = {
  start: 0,
  forest: 0.8,
  "first-signal": arriveAt(1, STEP),
  "across-the-ocean": arriveAt(2, STEP),
  cargo: arriveAt(3, STEP),
  lookout: arriveAt(4, STEP),
  "machine-city": arriveAt(5, STEP),
  about: arriveAt(6, 3 * STEP), // out of the aisle, with the whole hall in view
  contact: LENGTH,
};
export type StopId = keyof typeof STOPS;

export type Moment = { kind: Segment["kind"]; place: number; progress: number };

const clamp = (value: number, low: number, high: number) => Math.min(high, Math.max(low, value));

export function momentAt(scrollY: number, viewport: number): Moment {
  let position = scrollY / viewport;
  if (!Number.isFinite(position)) position = 0;
  position = clamp(position, 0, LENGTH);
  let i = STARTS.length - 1;
  while (i > 0 && position < STARTS[i]) i -= 1;
  const { kind, place, screens } = SEGMENTS[i];
  return { kind, place, progress: clamp(exact((position - STARTS[i]) / screens), 0, 1) };
}

/** The scene that has most of the screen. */
export function placeAt(position: number): number {
  const { kind, place, progress } = momentAt(position, 1);
  return kind === "passage" && progress >= 0.5 ? place + 1 : place;
}

/** The stop a visitor would say they are at. */
export const stopAt = (position: number) => SCENES[placeAt(position)].id as StopId;

/** How much of a place's picture has arrived, from 0 to 1. Later places lie on top of earlier ones. */
export function arrived(place: number, position: number): number {
  return place === 0 ? 1 : rise(position, startOf("passage", place - 1), startOf("film", place));
}

/**
 * How visible each piece of text is, from 0 to 1. Without films the
 * change is a cut, which the page softens with a short fade.
 */
export type WordsId = Exclude<StopId, "start"> | "intro";
export function wordsAt(position: number, cut: boolean): Record<WordsId, number> {
  const words = Object.fromEntries(["intro", ...SCENES.map(({ id }) => id)].map((id) => [id, 0])) as Record<WordsId, number>;
  if (cut) {
    const stop = stopAt(position);
    words[position < 0.5 ? "intro" : stop === "start" ? "forest" : stop] = 1;
    return words;
  }
  // The change happens between two planted steps, so whenever the explorer stops there is something to read.
  words.intro = 1 - rise(position, 0.42, 0.52);
  SCENES.forEach(({ id }, place) => {
    const here = startOf("film", place);
    const enters = place === 0 ? rise(position, 0.52, 0.62) : rise(position, here - 0.18, here - 0.02);
    const leaves = place === LAST ? 0 : rise(position, startOf("passage", place) + 0.02, startOf("passage", place) + 0.2);
    words[id as WordsId] = enters * (1 - leaves);
  });
  return words;
}

/** The frames a scene has to itself, between the steps it shares with its neighbours. */
export function ownFrames(place: number, shape: Shape): [from: number, to: number] {
  return [place === 0 ? 0 : SHARED, lastOf(place, shape) - (place === LAST ? 0 : SHARED)];
}

/** Where a place's film is on the page: how far down, and which frame, wherever its speed changes. */
function stations(place: number, shape: Shape): [position: number, frame: number][] {
  const [from, to] = ownFrames(place, shape);
  const film = SEGMENTS.findIndex((segment) => segment.kind === "film" && segment.place === place);
  const before: [number, number][] = place === 0 ? [] : [[STARTS[film - 1], 0]];
  if (place === LAST) return [...before, [STARTS[film], from], [LENGTH, to]];
  return [...before, [STARTS[film], from], [STARTS[film + 1], to], [STARTS[film + 2], lastOf(place, shape)]];
}

/** Reads one column of a table against the other, holding at its ends. */
function read(table: [number, number][], value: number, column: 0 | 1): number {
  const at = clamp(Number.isFinite(value) ? value : 0, table[0][column], table[table.length - 1][column]);
  const i = Math.max(1, table.findIndex((row) => at <= row[column]));
  const [a, b] = [table[i - 1], table[i]];
  const other = column ? 0 : 1;
  return a[other] + ((at - a[column]) / (b[column] - a[column])) * (b[other] - a[other]);
}

/** Where on the page a frame of a place's film is, in screens. */
export const positionOfFrame = (place: number, frame: number, shape: Shape) => read(stations(place, shape), frame, 1);

/** The frame a place's film is on: its first until you arrive, and its last once you leave. Not rounded: the canvas blends two frames. */
export const frameIn = (place: number, position: number, shape: Shape) => read(stations(place, shape), position, 0);

/** How fast the walk goes by itself at a point on the page, in screens per second. */
export function paceAt(position: number, shape: Shape): number {
  const { kind, place } = momentAt(position, 1);
  const [from, to] = ownFrames(place, shape);
  const { screens } = SEGMENTS.find((segment) => segment.kind === kind && segment.place === place)!;
  return (FRAMES_PER_SECOND * screens) / (kind === "film" ? to - from : SHARED);
}

/** The next frame with both feet on the ground, in the direction of travel. */
export function restFrame(frame: number, direction: 1 | -1, last: number): number {
  const steps = frame / STEP;
  const near = Math.round(steps);
  if (Math.abs(steps - near) < 0.01) return clamp(near * STEP, 0, last);
  return clamp((direction > 0 ? Math.ceil(steps) : Math.floor(steps)) * STEP, 0, last);
}

/** Follow a target smoothly. Two short steps land exactly where one long one does. */
export function ease(current: number, target: number, milliseconds: number, time = 110): number {
  return target + (current - target) * Math.exp(-milliseconds / time);
}

/** Move towards a target at a fixed speed per second. */
export function settle(current: number, target: number, milliseconds: number, speed: number): number {
  const step = (speed * milliseconds) / 1000;
  return Math.abs(target - current) <= step ? target : current + Math.sign(target - current) * step;
}

export function shapeFor(width: number, height: number): Shape {
  return height > width ? "tall" : "wide";
}

/** How a film is scaled and placed to fill a window without stretching. */
export function fit(film: Size, keep: Point, view: Size) {
  const scale = Math.max(view.width / film.width, view.height / film.height);
  const width = film.width * scale;
  const height = film.height * scale;
  return { width, height, left: (view.width - width) * keep.x, top: (view.height - height) * keep.y };
}

/** Where a point of the film (0 to 1 from the top left) lands in the window, in pixels. */
export function cover(point: Point, shape: Shape, view: Size): Point {
  const film = FILM[shape];
  const box = fit(film, film.keep, view);
  return { x: box.left + point.x * box.width, y: box.top + point.y * box.height };
}

/** Rises from 0 to 1 between two points. Used to fade text in and out. */
export function rise(value: number, from: number, to: number): number {
  const t = clamp((value - from) / (to - from), 0, 1);
  return t * t * (3 - 2 * t);
}

/** Positions of a picture's marks, one list per shape: across, down, and whether the camera sees it, for each frame. */
export type Track = Record<Shape, Record<string, number[][]>>;

/** Where a mark is in the window, and whether the camera can see its thing. */
export function markAt(track: Track, { on, beside }: Mark, frame: number, shape: Shape, view: Size): Point & { seen: boolean } {
  const points = track[shape][on];
  const off = beside?.[shape] ?? [0, 0];
  const low = Math.min(points.length - 1, Math.floor(frame));
  const high = Math.min(points.length - 1, low + 1);
  const part = Math.max(0, frame - low) * Number(high > low);
  const [x, y] = [0, 1].map((i) => points[low][i] + (points[high][i] - points[low][i]) * part);
  const at = cover({ x: x + off[0], y: y + off[1] }, shape, view);
  return { ...at, seen: points[low][2] === 1 };
}

/** Where to look for a mark: the planted step nearest the middle of the place at which the camera sees it. */
export function frameFor(track: Track, place: number, { on }: Mark, shape: Shape): number {
  const [from, to] = ownFrames(place, shape);
  const steps = Array.from({ length: (to - from) / STEP + 1 }, (_, i) => from + i * STEP);
  const seen = steps.filter((frame) => track[shape][on][frame]?.[2] === 1);
  const middle = (from + to) / 2;
  return seen.reduce((best, frame) => (Math.abs(frame - middle) < Math.abs(best - middle) ? frame : best), seen[0] ?? from);
}

/** Squarer windows cut off the sides of a picture. A mark stays in reach there, under the header and clear of the edges. */
export function keepIn(point: Point, view: Size, below: boolean): Point {
  const side = 32;
  const top = below ? 92 : 128;
  return { x: clamp(point.x, side, view.width - side), y: clamp(point.y, top, view.height - side) };
}
