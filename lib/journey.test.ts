import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  arrived,
  cover,
  ease,
  FILM,
  frameFor,
  frameIn,
  keepIn,
  lastOf,
  LENGTH,
  markAt,
  momentAt,
  ownFrames,
  paceAt,
  placeAt,
  PLACES,
  positionOfFrame,
  restFrame,
  SCENES,
  SEGMENTS,
  SHARED,
  startOf,
  STEP,
  settle,
  shapeFor,
  STOPS,
  stopAt,
  wordsAt,
  type StopId,
  type Track,
  type WordsId,
} from "./journey";

const at = (screens: number) => momentAt(screens * 800, 800);

describe("scroll to moment", () => {
  it("runs from the start to the end of every segment, with no gap between them", () => {
    let start = 0;
    for (const [i, segment] of SEGMENTS.entries()) {
      expect(at(start + 1e-6)).toMatchObject({ kind: segment.kind, place: segment.place });
      expect(at(start + 1e-6).progress).toBeCloseTo(0, 4);
      expect(at(start + segment.screens - 1e-6)).toMatchObject({ kind: segment.kind, place: segment.place });
      expect(at(start + segment.screens - 1e-6).progress).toBeCloseTo(1, 4);
      expect(at(start + segment.screens / 2).progress).toBeCloseTo(0.5, 6);
      start = Math.round((start + segment.screens) * 1e6) / 1e6;
      if (i < SEGMENTS.length - 1) expect(at(start).kind).toBe(SEGMENTS[i + 1].kind);
    }
    expect(start).toBeCloseTo(LENGTH, 6);
  });

  it("gives the same answer whichever way you arrive", () => {
    const down = Array.from({ length: 200 }, (_, i) => at((i / 199) * LENGTH));
    const up = Array.from({ length: 200 }, (_, i) => at(((199 - i) / 199) * LENGTH)).reverse();
    expect(up).toEqual(down);
  });

  it("stops at the ends, and starts at the first frame when it is given nonsense", () => {
    expect(at(-3)).toEqual({ kind: "film", place: 0, progress: 0 });
    expect(at(99)).toEqual({ kind: "film", place: 7, progress: 1 });
    for (const [scroll, viewport] of [[Number.NaN, 800], [400, 0], [400, Number.NaN], [Number.POSITIVE_INFINITY, 0]]) {
      expect(momentAt(scroll, viewport)).toEqual({ kind: "film", place: 0, progress: 0 });
    }
    expect(frameIn(0, Number.NaN, "wide")).toBe(0);
  });
});

const SHAPES = ["wide", "tall"] as const;
const LAST = SCENES.length - 1;
const everyFilm = SCENES.flatMap((_, place) => SHAPES.map((shape) => ({ place, shape })));

describe("frames", () => {
  it.each(everyFilm)("cover the whole film of place $place, $shape, and never go back", ({ place, shape }) => {
    const begins = place === 0 ? 0 : startOf("passage", place - 1);
    const ends = place === LAST ? LENGTH : startOf("film", place + 1);
    expect(frameIn(place, begins, shape)).toBeCloseTo(0, 6);
    expect(frameIn(place, ends, shape)).toBeCloseTo(lastOf(place, shape), 6);
    expect(frameIn(place, begins - 0.4, shape)).toBe(0);
    expect(frameIn(place, ends + 0.4, shape)).toBe(lastOf(place, shape));
    let before = -1;
    for (let i = 0; i <= 200; i += 1) {
      const frame = frameIn(place, begins + ((ends - begins) * i) / 200, shape);
      expect(frame).toBeGreaterThan(before);
      before = frame;
    }
  });

  it.each(everyFilm)("are where the page says they are, for place $place, $shape", ({ place, shape }) => {
    for (let frame = 0; frame <= lastOf(place, shape); frame += 6) {
      expect(frameIn(place, positionOfFrame(place, frame, shape), shape)).toBeCloseTo(frame, 5);
    }
  });

  it("never let the explorer stand still while the page scrolls, all the way to the end of the roof", () => {
    for (const shape of SHAPES) {
      for (let position = 0; position < LENGTH - 0.02; position += 0.01) {
        const place = momentAt(position, 1).place;
        const walked = frameIn(place, position + 0.01, shape) - frameIn(place, position, shape);
        const next = place < LAST ? frameIn(place + 1, position + 0.01, shape) - frameIn(place + 1, position, shape) : 0;
        expect(Math.max(walked, next), `${shape} at ${position}`).toBeGreaterThan(0.1);
      }
    }
  });

  it("keep the same foot forward in both places while one changes into the other", () => {
    for (const shape of SHAPES) {
      for (let place = 0; place < LAST; place += 1) {
        const from = startOf("passage", place);
        for (const part of [0, 0.25, 0.5, 0.9, 1]) {
          const position = from + (startOf("film", place + 1) - from) * part;
          const leaving = frameIn(place, position, shape);
          const arriving = frameIn(place + 1, position, shape);
          expect(leaving - arriving, `${shape} ${place} at ${part}`).toBeCloseTo(lastOf(place, shape) - SHARED, 5);
          expect((lastOf(place, shape) - SHARED) % (2 * STEP)).toBe(shape === "tall" && place === 0 ? 12 : 0); // the forest's tall film starts on the other foot
        }
      }
    }
  });

  it("go at the speed they were filmed at when the walk finishes a step by itself", () => {
    for (const shape of SHAPES) {
      for (const [i, { kind, place, screens }] of SEGMENTS.entries()) {
        const start = SEGMENTS.slice(0, i).reduce((sum, segment) => sum + segment.screens, 0) + screens * 0.1;
        const later = start + paceAt(start, shape) / 4;
        expect(frameIn(place, later, shape) - frameIn(place, start, shape), `${kind} ${place} ${shape}`).toBeCloseTo(6, 4);
      }
    }
  });

  it("rest on the next step in the direction of travel, never more than 11 frames away", () => {
    for (const last of [60, 96]) {
      for (let frame = 0; frame <= last; frame += 1) {
        const on = restFrame(frame, 1, last);
        const back = restFrame(frame, -1, last);
        for (const rest of [on, back]) {
          expect(rest % 12).toBe(0);
          expect(Math.abs(rest - frame)).toBeLessThanOrEqual(11);
          expect(rest).toBeLessThanOrEqual(last);
        }
        expect(on).toBeGreaterThanOrEqual(frame);
        expect(back).toBeLessThanOrEqual(frame);
      }
    }
    expect(restFrame(24.0004, 1, 96)).toBe(24); // already standing
  });
});

describe("following the scroll", () => {
  it("never overshoots, and does not depend on the frame rate", () => {
    let value = 0;
    for (let i = 0; i < 400; i += 1) {
      const next = ease(value, 1, 16);
      expect(next).toBeGreaterThanOrEqual(value);
      expect(next).toBeLessThanOrEqual(1);
      value = next;
    }
    expect(value).toBeCloseTo(1, 6);
    expect(ease(ease(0.2, 1, 16), 1, 16)).toBeCloseTo(ease(0.2, 1, 32), 10);
    expect(ease(0.5, 1, 5000)).toBeCloseTo(1, 6);
  });

  it("walks to a rest at an even pace and stops there", () => {
    expect(settle(0, 1, 100, 2)).toBeCloseTo(0.2, 10);
    expect(settle(1, 0, 100, 2)).toBeCloseTo(0.8, 10);
    expect(settle(0.95, 1, 100, 2)).toBe(1);
  });
});

describe("fitting a film to the window", () => {
  it("picks the tall film only when the window is taller than wide", () => {
    expect(shapeFor(1440, 900)).toBe("wide");
    expect(shapeFor(390, 844)).toBe("tall");
    expect(shapeFor(800, 800)).toBe("wide");
  });

  it("changes nothing when the window has the film's shape", () => {
    expect(cover({ x: 0.25, y: 0.75 }, "wide", { width: 1600, height: 900 })).toEqual({ x: 400, y: 675 });
  });

  it("crops without stretching, and moves cropped points outside", () => {
    const view = { width: 900, height: 900 };
    const left = cover({ x: 0, y: 0.5 }, "wide", view);
    const right = cover({ x: 1, y: 0.5 }, "wide", view);
    expect(right.x - left.x).toBeCloseTo(1600, 6);
    expect(left.x).toBeLessThan(0);
    expect(right.x).toBeGreaterThan(view.width);
    expect(left.y).toBeCloseTo(450, 6);
  });

  it("keeps the explorer in the window at any ordinary shape", () => {
    for (const [width, height] of [[1440, 900], [2560, 1080], [1024, 768], [820, 819], [390, 844], [768, 1024], [360, 800]]) {
      const shape = shapeFor(width, height);
      for (const point of FILM[shape].explorer) {
        const { x, y } = cover(point, shape, { width, height });
        expect(x, `${width}x${height}`).toBeGreaterThan(0);
        expect(x, `${width}x${height}`).toBeLessThan(width);
        expect(y, `${width}x${height}`).toBeGreaterThan(0);
        expect(y, `${width}x${height}`).toBeLessThan(height);
      }
    }
  });
});

describe("the places", () => {
  it("have text, colours and an address each", () => {
    for (const { where, line } of PLACES) for (const text of [where, line]) expect(text.length).toBeGreaterThan(5);
    for (const scene of SCENES) {
      expect(scene.id).toMatch(/^[a-z-]+$/);
      for (const text of [scene.title, scene.scene]) expect(text.length).toBeGreaterThan(5);
      expect(scene.base).toMatch(/^#[0-9a-f]{6}$/);
      expect(scene.accent).toMatch(/^#[0-9a-f]{6}$/);
      expect(Object.keys(STOPS)).toContain(scene.id);
    }
    expect(SCENES.map((scene) => scene.film)).toEqual([...PLACES.map((place) => place.id), "core", "roof"]);
    expect(PLACES.map((place) => place.id)).toEqual(["forest", "first-signal", "across-the-ocean", "cargo", "lookout", "machine-city"]);
  });

  it("open fourteen different things between them, and each has one computer that stands out", () => {
    const opens = PLACES.flatMap((place) => place.marks.map((mark) => mark.opens));
    expect(opens).toHaveLength(14);
    expect(new Set(opens).size).toBe(14);
    for (const place of PLACES) expect(place.marks.filter((mark) => mark.main), place.id).toHaveLength(1);
  });
});

const positions = Array.from({ length: 2001 }, (_, i) => (i / 2000) * LENGTH);

describe("the text on screen", () => {
  it("shows one piece at a time, and every piece is fully shown somewhere", () => {
    const most: Partial<Record<WordsId, number>> = {};
    for (const position of positions) {
      const words = Object.entries(wordsAt(position, false)) as [WordsId, number][];
      expect(words.filter(([, shown]) => shown > 0.5).length, `at ${position}`).toBeLessThanOrEqual(1);
      expect(words.reduce((sum, [, shown]) => sum + shown, 0), `at ${position}`).toBeLessThanOrEqual(1.001);
      for (const [id, shown] of words) most[id] = Math.max(most[id] ?? 0, shown);
    }
    expect(Object.values(most)).toHaveLength(9);
    for (const [id, shown] of Object.entries(most)) expect(shown, id).toBe(1);
  });

  it("always shows exactly one piece when the pictures do not move", () => {
    for (const position of positions) {
      expect(Object.values(wordsAt(position, true)).sort()).toEqual([0, 0, 0, 0, 0, 0, 0, 0, 1]);
    }
  });

  it("is there when you arrive at an address", () => {
    for (const [id, position] of Object.entries(STOPS) as [StopId, number][]) {
      const words = id === "start" ? "intro" : id;
      expect(wordsAt(position, false)[words], id).toBe(1);
      expect(wordsAt(position, true)[words], id).toBe(1);
      expect(stopAt(position), id).toBe(id === "start" ? "forest" : id);
    }
  });
});

describe("the pictures", () => {
  it("arrive in order, each covering the last before the next begins", () => {
    for (const position of positions) {
      const shown = SCENES.map((_, place) => arrived(place, position));
      for (let place = 1; place < shown.length; place += 1) {
        if (shown[place] > 0) expect(shown[place - 1], `place ${place} at ${position}`).toBe(1);
      }
      expect(shown[placeAt(position)]).toBeGreaterThanOrEqual(0.5);
    }
  });

  it("stop in the core once the whole hall is in view, and on the roof at the end of the film", () => {
    for (const shape of SHAPES) {
      expect(frameIn(6, STOPS.about, shape)).toBeCloseTo(60, 5);
      expect(frameIn(7, STOPS.contact, shape)).toBe(96);
    }
  });
});

describe("the marks", () => {
  const windows = [
    { width: 1920, height: 1080 },
    { width: 1440, height: 900 },
    { width: 1024, height: 768 },
    { width: 768, height: 1024 },
    { width: 844, height: 390 },
    { width: 402, height: 714 },
    { width: 360, height: 640 },
  ];
  const tracks = PLACES.map((place) => JSON.parse(readFileSync(`public/journey/${place.id}/track.json`, "utf8")) as Track);

  const spotsAt = (i: number, frame: number, view: (typeof windows)[number]) => {
    const shape = shapeFor(view.width, view.height);
    return PLACES[i].marks.flatMap((mark) => {
      const found = markAt(tracks[i], mark, frame, shape, view);
      return found.seen ? [{ mark, ...keepIn(found, view, mark.below?.includes(shape) ?? false) }] : [];
    });
  };

  it("know where their thing is in every frame", () => {
    for (const [i, place] of PLACES.entries()) {
      for (const shape of ["wide", "tall"] as const) {
        for (const mark of place.marks) expect(tracks[i][shape][mark.on], `${place.id}/${mark.on} ${shape}`).toHaveLength(lastOf(i, shape) + 1);
      }
    }
  });

  it.each(windows)("can all be reached, without touching each other, wherever the explorer stands, at $width x $height", (view) => {
    const shape = shapeFor(view.width, view.height);
    for (const [i, place] of PLACES.entries()) {
      for (const mark of place.marks) {
        const frame = frameFor(tracks[i], i, mark, shape);
        const words = wordsAt(positionOfFrame(i, frame, shape), false);
        expect(frame % STEP).toBe(0);
        expect(words[place.id as WordsId], `${place.id}: ${mark.label} can be pressed`).toBe(1);
        expect(markAt(tracks[i], mark, frame, shape, view).seen, `${place.id}: ${mark.label}`).toBe(true);
      }
      const main = place.marks.find((mark) => mark.main)!;
      const [from, to] = ownFrames(i, shape);
      for (const frame of [0, ...Array.from({ length: (to - from) / STEP + 1 }, (_, step) => from + step * STEP)]) {
        const spots = spotsAt(i, frame, view);
        // The computer is there from the first picture, so it can be opened with motion off too.
        if (i > 0 && frame === 0) expect(spots.some((spot) => spot.mark === main), place.id).toBe(true);
        for (const [j, spot] of spots.entries()) {
          expect(spot.x).toBeGreaterThanOrEqual(32);
          expect(spot.x).toBeLessThanOrEqual(view.width - 32);
          expect(spot.y).toBeGreaterThanOrEqual(92);
          expect(spot.y).toBeLessThanOrEqual(view.height - 32);
          for (const other of spots.slice(j + 1)) {
            const apart = Math.hypot(spot.x - other.x, spot.y - other.y);
            expect(apart, `${place.id} ${spot.mark.on} and ${other.mark.on}, frame ${frame}`).toBeGreaterThanOrEqual(44);
          }
        }
      }
    }
  });

  it("stay on their things when the whole picture fits", () => {
    const point = { x: 700, y: 400 };
    expect(keepIn(point, { width: 1440, height: 900 }, false)).toEqual(point);
  });
});
