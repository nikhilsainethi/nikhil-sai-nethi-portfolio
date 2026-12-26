# Explorer journey, part 1: forest and first passage. Implementation plan

> **For agentic workers:** use superpowers:executing-plans to work through this task by task. Steps use checkboxes.

**Goal:** a page Nikhil can open and scroll: the first screen, the forest film with a walking explorer, the liquid reveal, and the first picture of the Nokia place.

**Architecture:** Blender renders the forest as numbered frames plus a small file of tracked screen positions. The page maps the browser's own scroll position to a frame or to passage progress with pure functions, a loader keeps the right frames ready, and one fixed WebGL canvas draws them. The page's text is ordinary HTML on top.

**Tech stack:** Next.js static export, React, TypeScript, Three.js, Vitest, Blender 5.3 (Cycles). No new runtime dependency.

**Spec:** [2026-12-25-explorer-journey-design.md](2026-12-25-explorer-journey-design.md), build steps 1 and 2 only. Stop after them.

## Global constraints

- Branch `claude/explorer-journey`, from `origin/main`. Nothing is pushed, and nothing is committed unless Nikhil asks.
- The current home page does not change. The trial lives at `/walk/`, marked `noindex`.
- Wide film: 97 frames (0 to 96) at 1600×900. Tall film: 61 frames (0 to 60) at 720×1280, used when the window is taller than wide. A step is 12 frames, and both feet are down on every multiple of 12.
- Load order: first picture as an HTML image, then every 8th frame, every 4th, then the rest. At most 16 decoded frames in memory. Scrolling never waits.
- Limits: 11 MB for the wide film, 5 MB for the tall one, 2.5 MB before the first scroll, first picture within 2.5 s on simulated slow 4G, 60 frames a second on this Mac, no layout shift.
- The page never takes over the wheel. Reduced motion, paused motion and data saver get stills and a cross-fade.
- Font National Park. Forest colours `#161c14` and `#f3d587`. First signal `#06212a` and `#93fbe5`. Sentence case, no all-capitals labels. Text contrast at least 4.5 to 1.
- Copy is exactly the spec's sections 3 and 4.
- Read `node_modules/next/dist/docs/` before writing Next.js code.

## What changed while building

The tasks below are as planned. These parts were built differently:

- `cover(point, shape, view)` takes the film's shape, not its size, because each film also has a part of the picture it must not crop. `lib/journey.ts` also has `positionOfFrame`, `settle`, `fit` and `rise`.
- `Film.start(from, detail)` loads every eighth frame before the first scroll and the rest afterwards. The liquid is `createLiquid().drops(progress, view, pointer, milliseconds)`.
- `steady.py` averages each frame with its neighbours along the motion. More samples alone did not stop the leaves from flickering.
- The tall film starts 36 frames into the walk, so it ends on the same foot as the first Nokia picture.
- The text changes between two planted steps, so there is always something to read when the explorer stops.
- On tall screens the name sits above the explorer, because Safari's bars leave too little room below.
- The header has no Map button yet. With two places there is nothing to map.

## Review focus

1. **A fast flick from top to bottom before frames arrive** should show the nearest frame that has loaded, never a blank or black canvas. (Task 5)
2. **Rotating a phone or resizing across square** should swap films at the same point in the walk, not restart. (Tasks 4 and 5)
3. **Reloading halfway down the page** should start on the right frame, with the first picture not flashing over it. (Task 6)
4. **A frame that fails to download** should be skipped and retried once, without stopping the film. (Task 5)
5. **Losing the graphics context, or having no WebGL 2,** should leave the still pictures and all text in place. (Task 6)

## Tasks

### Task 1: Save the scenes

**Files:** create `tools/blender/journey/` with `kit.py`, `forest.py`, `nokia.py`, `california.py`, `boston.py`, `smoky.py`, `city.py`, `explorer.py`, `transitions.py`, `scans.py`, `scans.txt`, `shot.sh`, `README.md`, and `storyboard/comp.py`. Modify `.gitignore` to add `/tools/blender/journey/.work/`.

**Produces:** `kit.ROOT` (work folder, from `JOURNEY_WORK` or `.work/` beside the scripts), `kit.LIB = ROOT/scans`. Every scene runs as `blender -b --factory-startup -P <scene>.py -- <percent> <samples> <out.jpg>`.

- [ ] Copy the scripts, replacing every temporary path with `kit.ROOT` or the script's own folder.
- [ ] Copy the scans into `.work/scans`. `scans.txt` lists each scan's id and resolution, and `scans.py get` downloads and checks them by md5.
- [ ] Check: `grep -rn /private/tmp tools/blender/journey` prints nothing, `scans.py check` reports every file present, and a small forest render from the new folder matches the storyboard.

### Task 2: An explorer who walks

**Files:** create `tools/blender/journey/gait.py` (pure Python and numpy, no `bpy`), `walk.py` (Blender), `test_gait.py`.

**Produces:** `gait.pose(frame: float, hold: str) -> dict[str, tuple[Vector, ...]]` with joint positions for one 24-frame cycle, where `hold` is `lantern`, `phone` or `plain`. `gait.STEP = 0.64` metres. `.work/explorer/<hold>/` holds the meshes and one position cache per moving part for frames 0 to 96. `kit.walker(hold, coat) -> object` loads them, and the caller moves the returned parent.

- [ ] Tests for `gait` (run with `python3 -m unittest`): frame 24 equals frame 0; a foot that is down moves back by exactly `STEP / 12` a frame, within 1 mm, so it does not slide; at frames 0 and 12 both feet touch the ground; no foot goes below the ground; thigh and shin keep their length within 1 mm.
- [ ] Write `gait.py` until they pass.
- [ ] Write `walk.py`: drape the clothes on a standing figure, follow the joints, and simulate the coat below the waist and the scarf's tails, with a run-in before frame 0. The pack is rigid on the back, boots bend at the toe, the lantern swings.
- [ ] Check by eye from the film camera, frames 0, 3, 6 up to 24 side by side, then a loop: no coat through the legs, no sliding, frame 0 reads as standing with both feet down.

### Task 3: The forest film

**Files:** create `tools/blender/journey/film.py`, `build-film.sh`. Modify `forest.py` and `nokia.py`. Output `public/journey/forest/wide/000.webp` to `096.webp`, `tall/000.webp` to `060.webp`, `track.json`, `still-wide.webp`, `still-tall.webp`, and `public/journey/first-signal/still-wide.webp`, `still-tall.webp`.

**Produces:** `track.json` as `{"wide": {"terminal": [[x, y, visible], …]}, "tall": {…}}`, with x and y from 0 to 1 from the top left, one entry a frame.

- [ ] Move explorer and camera together along the path, 5.12 metres, with the storyboard picture near frame 48. Extend the planting to cover the new start. The dawn light grows and the terminal flickers on by frame 30.
- [ ] Render the Nokia first picture with the same camera offset, so the explorer covers the same part of the screen as in the last forest frame.
- [ ] Shimmer test before the full render: 8 frames in a row, compared after lining them up. Raise samples or smooth over time until leaves do not flicker in a loop.
- [ ] Render both films, compress, and check sizes against the limits.

### Task 4: Scroll to picture

**Files:** create `lib/journey.ts`, `lib/journey.test.ts`.

**Produces:**

```ts
export type Shape = "wide" | "tall";
export const FILM: Record<Shape, { last: number; width: number; height: number }>;
export type Segment = { kind: "film" | "passage" | "still"; place: number; screens: number };
export const SEGMENTS: Segment[]; // forest film 2.5, passage 1.2, first signal still 1
export type Moment =
  | { kind: "film" | "still"; place: number; progress: number }
  | { kind: "passage"; place: number; progress: number };
export function momentAt(scrollY: number, viewport: number): Moment;
export function frameAt(progress: number, shape: Shape): number;
export function restFrame(frame: number, direction: 1 | -1, shape: Shape): number;
export function ease(current: number, target: number, dt: number): number;
export function shapeFor(width: number, height: number): Shape;
export function cover(point: { x: number; y: number }, film: { width: number; height: number }, view: { width: number; height: number }): { x: number; y: number };
```

- [ ] Tests: progress runs 0 to 1 across each segment and is continuous where they meet, forwards and backwards; the same progress gives matching places in wide and tall films; `restFrame` always returns a multiple of 12, at most 11 frames away, in the direction of travel; `ease` never overshoots and gives the same result for one 32 ms step as two of 16 ms; `cover` keeps the middle in the middle and moves an edge point outside when the view crops it; bad input (NaN, zero height) gives the first frame.
- [ ] Implement until they pass.

### Task 5: Frames that arrive in time

**Files:** create `components/journey/frames.ts`, `components/journey/frames.test.ts`.

**Produces:**

```ts
export function loadOrder(last: number): number[]; // 0, 8, 16, …, then 4, 12, …, then the rest; last frame in the first group
export type FilmOptions = { url: (frame: number) => string; last: number; fetchBlob?: (url: string, signal: AbortSignal) => Promise<Blob>; decode?: (blob: Blob) => Promise<ImageBitmap>; parallel?: number; keep?: number };
export class Film {
  constructor(options: FilmOptions);
  start(from?: number): void;
  want(frame: number): void;                     // decode this frame and its neighbours
  nearest(frame: number): { frame: number; image: ImageBitmap } | null;
  readonly loaded: number;
  dispose(): void;
}
```

- [ ] Tests with a fake download and decoder: load order; `nearest` returns the closest decoded frame while others are missing; never more than 16 images kept, and dropped ones are closed; a failed download is retried once and then skipped; `dispose` cancels what is under way; `start(40)` loads around frame 40 first.
- [ ] Implement until they pass.

### Task 6: The canvas and the liquid reveal

**Files:** create `components/journey/JourneyCanvas.tsx`, `components/journey/renderer.ts`, `components/journey/passages/liquid.ts`, `liquid.test.ts`, `JourneyCanvas.test.tsx`.

**Produces:** `drops(progress, pointer, state, dt) -> { x, y, r }[]` (pure, in `liquid.ts`), `createRenderer(canvas) -> { film(image), passage(from, to, progress, drops, time), resize(), dispose() }`.

- [ ] Tests: at progress 0 no drop is visible, and at 1 they cover every corner of wide and tall windows; coverage never shrinks as progress grows; the pointer moves a drop by a limited amount, and it returns after the pointer leaves; with no WebGL 2 the canvas is not shown and the stills stay.
- [ ] Shader: a ripple in the forest first, then drops with a bright rim, a soft shadow and bent light at the edge. Exact forest frame at 0 and exact Nokia picture at 1. Drifting mist and dust over the film.
- [ ] After 250 ms without scrolling, play on to `restFrame` at walking pace.

### Task 7: The page

**Files:** create `app/walk/page.tsx`, `components/journey/Journey.tsx`, `Place.tsx`, `Panel.tsx`, `journey.module.css`, `Journey.test.tsx`, `components/SiteFrame.tsx`. Modify `app/layout.tsx` to use `SiteFrame`, which leaves the current header and footer off `/walk/`.

- [ ] Tests: the `h1` holds name and role; Skip the walk goes to `/experience/` and Résumé to the PDF; the terminal button opens a panel with the degree, Escape closes it and focus returns; Pause motion switches to stills; other pages still get the current header and footer.
- [ ] Build the first screen, both places' text, the header, the terminal button that follows `track.json`, and the still versions with a cross-fade.

### Task 8: Try it properly, then stop

- [ ] `npm test`, `npm run lint` and `npm run build` are clean, and the production build is what gets tried.
- [ ] Chrome, Firefox and WebKit at 1440×900 and 390×844, plus Safari in an iPhone simulator: scroll slowly down and up, flick fast, reload halfway, resize across square, pause motion, turn off WebGL.
- [ ] Measure against the limits above: sizes, first picture on slow 4G, frame rate, layout shift, contrast.
- [ ] Open it for Nikhil, and stop.
