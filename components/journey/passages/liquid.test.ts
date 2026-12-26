import { describe, expect, it } from "vitest";
import { createLiquid, DROPS, field, type Drop } from "./liquid";

const VIEWS = [
  { aspect: 16 / 9, origin: { x: 0.63, y: 0.14 } },
  { aspect: 21 / 9, origin: { x: 0.63, y: 0.1 } },
  { aspect: 390 / 844, origin: { x: 0.6, y: 0.34 } },
  { aspect: 1, origin: { x: 0.6, y: 0.2 } },
];
const away = null;

function grid(aspect: number) {
  const points: { x: number; y: number }[] = [];
  for (let i = 0; i <= 24; i += 1) for (let j = 0; j <= 24; j += 1) points.push({ x: (i / 24) * aspect, y: j / 24 });
  return points;
}
const covered = (drops: Drop[], aspect: number) => grid(aspect).map(({ x, y }) => field(x, y, drops) < 0);

describe("the liquid", () => {
  it("shows nothing at the start and everything at the end, in any window", () => {
    for (const view of VIEWS) {
      const liquid = createLiquid();
      expect(covered(liquid.drops(0, view, away, 16), view.aspect).some(Boolean)).toBe(false);
      const end = liquid.drops(1, view, away, 16);
      // deep enough that no rim or ripple is left on screen
      for (const { x, y } of grid(view.aspect)) expect(field(x, y, end)).toBeLessThan(-0.09);
    }
  });

  it("only ever grows as you scroll on, so it runs backwards the same way", () => {
    for (const view of VIEWS) {
      const liquid = createLiquid();
      let before = covered(liquid.drops(0, view, away, 16), view.aspect);
      for (let p = 0.05; p <= 1.0001; p += 0.05) {
        const now = covered(liquid.drops(p, view, away, 16), view.aspect);
        before.forEach((was, i) => was && expect(now[i]).toBe(true));
        before = now;
      }
    }
  });

  it("opens at the tower, then joins up from several drops", () => {
    const [view] = VIEWS;
    const liquid = createLiquid();
    const share = (p: number) => covered(liquid.drops(p, view, away, 16), view.aspect).filter(Boolean).length / 625;
    expect(share(0.1)).toBe(0); // only the ripple
    const early = liquid.drops(0.36, view, away, 16);
    expect(field(view.origin.x * view.aspect, view.origin.y, early)).toBeLessThan(0);
    expect(early.filter((drop) => drop.r > 0).length).toBeGreaterThan(2);
    expect(share(0.5)).toBeGreaterThan(0.2);
    expect(share(0.5)).toBeLessThan(0.75);
  });

  it("is pushed by the pointer, by a limited amount, and comes back", () => {
    const [view] = VIEWS;
    const still = createLiquid().drops(0.5, view, away, 16);
    const liquid = createLiquid();
    const target = still[3];
    const pointer = { x: target.x + 0.05, y: target.y };
    let far = 0;
    for (let i = 0; i < 120; i += 1) {
      const drops = liquid.drops(0.5, view, pointer, 16);
      drops.forEach((drop, k) => {
        far = Math.max(far, Math.hypot(drop.x - still[k].x, drop.y - still[k].y));
      });
    }
    const pushed = liquid.drops(0.5, view, pointer, 16)[3];
    expect(pushed.x).toBeLessThan(target.x - 0.01);
    expect(far).toBeLessThanOrEqual(0.1);
    let back = pushed;
    for (let i = 0; i < 300; i += 1) back = liquid.drops(0.5, view, away, 16)[3];
    expect(Math.hypot(back.x - target.x, back.y - target.y)).toBeLessThan(0.001);
  });

  it("still covers everything at the end while it is being pushed", () => {
    for (const view of VIEWS) {
      const liquid = createLiquid();
      for (let i = 0; i < 60; i += 1) liquid.drops(0.9, view, { x: 0, y: 0 }, 16);
      const end = liquid.drops(1, view, { x: 0, y: 0 }, 16);
      for (const { x, y } of grid(view.aspect)) expect(field(x, y, end)).toBeLessThan(-0.09);
    }
  });

  it("stays steady after a long pause between frames", () => {
    const [view] = VIEWS;
    const liquid = createLiquid();
    for (let i = 0; i < 20; i += 1) {
      for (const drop of liquid.drops(0.5, view, { x: 0.8, y: 0.5 }, 900)) {
        expect(Number.isFinite(drop.x) && Number.isFinite(drop.y)).toBe(true);
      }
    }
  });

  it("always has the number of drops the shader expects", () => {
    expect(createLiquid().drops(0.4, VIEWS[2], away, 16)).toHaveLength(DROPS);
  });
});
