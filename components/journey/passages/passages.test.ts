import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { cover, FILM, SHARED, type Shape, type Track } from "@/lib/journey";
import { cameraFor, pictureOf, walked } from "./camera";
import { doorwayAround, doorwayAt, wallIn } from "./doors";
import { HALL, heightAt, TOP } from "./lift";
import { sheetsFor } from "./pages";
import { phoneAt } from "./phone";
import { FIGURE } from "./stage";

const windows = [
  { name: "a laptop", aspect: 1440 / 900 },
  { name: "a very wide screen", aspect: 3440 / 1440 },
  { name: "a square window", aspect: 1.001 },
  { name: "a tablet held upright", aspect: 768 / 1024 },
  { name: "a phone", aspect: 390 / 844 },
];

describe("the phone", () => {
  it.each(windows)("begins in the explorer's hand and ends all around you, on $name", ({ aspect }) => {
    const hand = { x: 0.52 * aspect, y: 0.6 };
    const start = phoneAt(0, { aspect, hand });
    expect([start.x, start.y]).toEqual([hand.x, hand.y]);
    expect(start.height).toBeLessThan(0.06);
    expect(start.flip).toBe(0);

    const end = phoneAt(1, { aspect, hand });
    expect(end.flip).toBeCloseTo(2 * Math.PI, 9); // its screen faces you again
    const lying = Math.abs(Math.sin(end.roll)) > 0.5;
    expect(lying).toBe(aspect > 1);
    // the glass is what is left inside the edge, without its rounded corners
    const [long, short] = [end.height * (1 - 0.124), end.height * (0.5 - 0.124)];
    expect(lying ? long : short).toBeGreaterThan(aspect);
    expect(lying ? short : long).toBeGreaterThan(1);
  });

  it("shows the boarding pass, level and the right way round, where the walk can stop", () => {
    for (const { aspect } of windows) {
      const middle = phoneAt(0.5, { aspect, hand: { x: 0.5, y: 0.6 } });
      expect(middle.flip).toBeCloseTo(Math.PI, 6);
      expect(middle.roll).toBeCloseTo(-Math.PI / 2, 6);
      expect(middle.height).toBeLessThan(aspect * 0.98); // it fits across the window
    }
  });
});

describe("the pages", () => {
  it.each(windows)("cover $name with sheets shaped like paper", ({ aspect }) => {
    const { across, down } = sheetsFor(aspect);
    expect(across * down).toBeLessThanOrEqual(96);
    const shape = aspect / across / (1 / down);
    expect(shape).toBeGreaterThan(0.55);
    expect(shape).toBeLessThan(1.05);
  });
});

describe("the explorer's cut-out", () => {
  it("covers the same part of the film as the pictures it was made from", () => {
    const made = readFileSync("tools/blender/journey/build-matte.py", "utf8");
    const size = { wide: [1600, 900], tall: [720, 1280] } as const;
    for (const cut of ["wide", "tall", "wide-open", "tall-open"] as const) {
      const [, left, top, width, height] = new RegExp(`"${cut}": \\((\\d+), (\\d+), (\\d+), (\\d+)\\)`).exec(made)!.map(Number);
      const [w, h] = size[cut.startsWith("wide") ? "wide" : "tall"];
      const { box, body } = FIGURE[cut];
      expect(box).toEqual([left / w, top / h, width / w, height / h]);
      for (const side of [0, 1]) {
        expect(body[side], cut).toBeGreaterThan(box[side]);
        expect(body[side], cut).toBeLessThan(box[side] + box[side + 2]);
      }
    }
  });
});

const trackOf = (film: string) => JSON.parse(readFileSync(`public/journey/${film}/track.json`, "utf8")) as Track;

describe("the city's doors", () => {
  it.each(windows)("start as the doorway in the street and end as the whole window, on $name", ({ aspect }) => {
    const shape: Shape = aspect < 1 ? "tall" : "wide";
    const view = { width: aspect * 900, height: 900 };
    const [x, y] = trackOf("machine-city")[shape].doors[72];
    const door = doorwayAround({ x, y }, shape);
    const inWindow = (at: { x: number; y: number }) => {
      const point = cover(at, shape, view);
      return { x: point.x / view.width, y: point.y / view.height };
    };
    const [start, end] = [inWindow({ x: door.left, y: door.top }), inWindow({ x: door.right, y: door.bottom })];
    const street = { left: start.x, top: start.y, right: end.x, bottom: end.y };
    expect((street.right - street.left) * view.width).toBeLessThan((street.bottom - street.top) * view.height * 1.35);
    expect(doorwayAt(0, street)).toEqual(street);

    let before = street;
    for (let progress = 0.05; progress <= 1; progress += 0.05) {
      const now = doorwayAt(progress, street);
      expect(now.right - now.left).toBeGreaterThanOrEqual(before.right - before.left);
      expect(now.bottom - now.top).toBeGreaterThanOrEqual(before.bottom - before.top);
      before = now;
    }
    for (const [side, edge] of [["left", 0], ["top", 0], ["right", 1], ["bottom", 1]] as const) expect(before[side]).toBeCloseTo(edge, 9);
  });
});

describe("the room behind the doors", () => {
  it.each(["wide", "tall"] as const)("is filled in behind the explorer from a wall two floors up, still in the %s picture", (shape) => {
    for (const step of [0, SHARED]) {
      const { foot, floors } = wallIn(shape, step);
      const [, down, , height] = FIGURE[shape].body;
      expect(foot).toBeGreaterThan(down - height);
      expect(foot).toBeLessThan(down + height);
      expect(floors).toBeGreaterThan(0);
      expect(down - height - floors).toBeGreaterThan(0.1);
    }
    expect(wallIn(shape, SHARED).floors).toBeGreaterThan(wallIn(shape, 0).floors); // it comes nearer
  });
});

describe("the lift", () => {
  it.each(["wide", "tall"] as const)("knows where the beam stands in both %s films, all the way up", (shape) => {
    const camera = cameraFor(shape, "open");
    for (let step = 0; step <= SHARED; step += 1) {
      const [x, y] = walked(step);
      const beam = pictureOf(camera, [HALL.beam[0] - x, HALL.beam[1] - y, 0]);
      for (const [film, frame] of [["core", 96 - SHARED + step], ["roof", step]] as const) {
        const [across, down] = trackOf(film)[shape].beam[frame];
        expect(Math.abs(across - beam.x) * FILM[shape].width, `${film} ${frame}`).toBeLessThan(1.5); // pixels
        expect(Math.abs(down - beam.y) * FILM[shape].height, `${film} ${frame}`).toBeLessThan(1.5);
      }
    }
  });

  it("is made for the hall in the film", () => {
    const [core, shared] = ["core.py", "datacenter.py"].map((file) => readFileSync(`tools/blender/journey/${file}`, "utf8"));
    expect(core).toContain(`RADIUS, TIER, TIERS = ${HALL.radius}, ${HALL.tier.toFixed(1)}, `);
    expect(shared).toContain(`BEAM_AHEAD = Vector((${HALL.beam.map((metres) => metres.toFixed(1)).join(", ")}))`);
  });

  it("starts and stops gently, a whole number of floors up", () => {
    expect(heightAt(0)).toBe(0);
    expect(heightAt(0.02)).toBeLessThan(0.2);
    expect(heightAt(1)).toBe(TOP);
    expect(TOP % HALL.tier).toBe(0);
    for (let progress = 0; progress < 1; progress += 0.05) expect(heightAt(progress + 0.05)).toBeGreaterThanOrEqual(heightAt(progress));
  });
});
