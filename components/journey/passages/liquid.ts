/**
 * The liquid between the forest and the first signal. A drop opens at the
 * radio tower, others join it, and together they become the next place.
 *
 * Lengths are in screen heights: y runs from 0 at the top to 1, and x from 0
 * to the window's aspect ratio.
 */
import { rise, type Point } from "@/lib/journey";

export type Drop = { x: number; y: number; r: number };
export type LiquidView = {
  aspect: number;
  /** Where the first drop opens, as a share of the window's width and height. */
  origin: Point;
};

export const DROPS = 14;
/** How readily neighbouring drops join. Shared with the shader. */
export const JOIN = 22;

const HIDDEN = -0.14; // a drop this small does not show, even next to another
const SPARE = 0.13; // how far past the corners the liquid ends up
const PUSH = 0.085; // the furthest a pointer can move a drop
const SPRING = 70;
const DAMPING = 7;

/** Where the other drops appear (shares of the window), when, and how big they get. */
const OTHERS: { x: number; y: number; from: number; size: number }[] = [
  { x: 0.8, y: 0.36, from: 0.16, size: 0.5 },
  { x: 0.44, y: 0.27, from: 0.19, size: 0.46 },
  { x: 0.91, y: 0.12, from: 0.22, size: 0.42 },
  { x: 0.63, y: 0.56, from: 0.24, size: 0.55 },
  { x: 0.28, y: 0.12, from: 0.28, size: 0.42 },
  { x: 0.94, y: 0.6, from: 0.31, size: 0.44 },
  { x: 0.42, y: 0.55, from: 0.32, size: 0.5 },
  { x: 0.8, y: 0.78, from: 0.36, size: 0.46 },
  { x: 0.13, y: 0.33, from: 0.4, size: 0.42 },
  { x: 0.55, y: 0.86, from: 0.43, size: 0.44 },
  { x: 0.22, y: 0.68, from: 0.48, size: 0.42 },
  { x: 0.07, y: 0.9, from: 0.55, size: 0.36 },
  { x: 0.97, y: 0.95, from: 0.52, size: 0.34 },
];

/** Distance to the joined-up surface: negative inside. The shader does the same sum. */
export function field(x: number, y: number, drops: Drop[]): number {
  let sum = 0;
  for (const drop of drops) sum += Math.exp(-JOIN * (Math.hypot(x - drop.x, y - drop.y) - drop.r));
  return -Math.log(sum) / JOIN;
}

function resting(progress: number, { aspect, origin }: LiquidView): Drop[] {
  const p = Math.min(1, Math.max(0, progress));
  const first = { x: origin.x * aspect, y: origin.y };
  const corner = Math.max(
    ...[0, aspect].flatMap((x) => [0, 1].map((y) => Math.hypot(x - first.x, y - first.y))),
  );
  const drops = [{ ...first, r: HIDDEN + (corner + SPARE - HIDDEN) * p ** 1.45 }];
  for (const { x, y, from, size } of OTHERS) {
    const t = Math.max(0, (p - from) / (1 - from));
    drops.push({ x: x * aspect, y, r: HIDDEN + (size - HIDDEN) * t ** 0.75 });
  }
  return drops;
}

export function createLiquid() {
  const moved = Array.from({ length: DROPS }, () => ({ x: 0, y: 0, vx: 0, vy: 0 }));

  return {
    /** The drops for this moment. `pointer` is null when there is none on the page. */
    drops(progress: number, view: LiquidView, pointer: Point | null, milliseconds: number): Drop[] {
      const drops = resting(progress, view);
      const hold = 1 - rise(progress, 0.82, 1); // let go before the end, so it always finishes clean
      let left = Math.min(milliseconds, 100) / 1000;
      while (left > 0) {
        const dt = Math.min(left, 1 / 120);
        left -= dt;
        moved.forEach((m, i) => {
          let ax = -SPRING * m.x - DAMPING * m.vx;
          let ay = -SPRING * m.y - DAMPING * m.vy;
          if (pointer && drops[i].r > HIDDEN / 2) {
            const dx = drops[i].x - pointer.x;
            const dy = drops[i].y - pointer.y;
            const distance = Math.hypot(dx, dy) || 1e-4;
            const force = 7 * Math.exp(-((distance / 0.3) ** 2));
            ax += (dx / distance) * force;
            ay += (dy / distance) * force;
          }
          m.vx += ax * dt;
          m.vy += ay * dt;
          m.x += m.vx * dt;
          m.y += m.vy * dt;
          const far = Math.hypot(m.x, m.y);
          if (far > PUSH) {
            m.x *= PUSH / far;
            m.y *= PUSH / far;
          }
        });
      }
      return drops.map((drop, i) => ({ ...drop, x: drop.x + moved[i].x * hold, y: drop.y + moved[i].y * hold }));
    },
  };
}
