import { afterEach, describe, expect, it, vi } from "vitest";
import { Film, loadOrder } from "./frames";

const settled = async () => {
  for (let i = 0; i < 400; i += 1) await Promise.resolve();
};

/** A pretend network and decoder that record what they were asked for. */
function rig({ fail = {}, hold = false }: { fail?: Record<number, number>; hold?: boolean } = {}) {
  const asked: number[] = [];
  const closed: number[] = [];
  const signals: AbortSignal[] = [];
  const waiting: (() => void)[] = [];
  const left = { ...fail };
  const fetchBlob = vi.fn(async (url: string, signal: AbortSignal) => {
    const frame = Number(url);
    asked.push(frame);
    signals.push(signal);
    if (hold) await new Promise<void>((resolve) => waiting.push(resolve));
    if (left[frame]) {
      left[frame] -= 1;
      throw new Error("offline");
    }
    return { frame } as unknown as Blob;
  });
  const decode = vi.fn(async (blob: Blob) => {
    const { frame } = blob as unknown as { frame: number };
    return { frame, close: () => closed.push(frame) } as unknown as ImageBitmap;
  });
  return { asked, closed, signals, waiting, fetchBlob, decode, url: (frame: number) => String(frame) };
}

afterEach(() => vi.useRealTimers());

describe("loading order", () => {
  it("covers the whole film coarsely first, then fills in", () => {
    const order = loadOrder(96);
    expect(order.slice(0, 13)).toEqual([0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96]);
    expect(order.slice(13, 16)).toEqual([4, 12, 20]);
    expect([...order].sort((a, b) => a - b)).toEqual(Array.from({ length: 97 }, (_, i) => i));
  });

  it("loads the last frame in the first group even when it is not a multiple of eight", () => {
    expect(loadOrder(60).slice(0, 9)).toEqual([0, 8, 16, 24, 32, 40, 48, 56, 60]);
    expect(new Set(loadOrder(60)).size).toBe(61);
  });
});

describe("Film", () => {
  it("gives up on a film that is not there, and on nothing else", async () => {
    const missing = rig({ fail: Object.fromEntries(Array.from({ length: 97 }, (_, i) => [i, 9])) });
    const film = new Film({ ...missing, last: 96 });
    film.start();
    await settled();
    expect(missing.asked.length).toBeLessThan(24);
    expect(film.complete).toBe(true);
    const patchy = rig({ fail: Object.fromEntries(Array.from({ length: 30 }, (_, i) => [i * 3 + 1, 9])) });
    const other = new Film({ ...patchy, last: 96 });
    other.start();
    await settled();
    expect(other.loaded).toBe(67);
  });

  it("decodes each picture once while it plays, and nothing at all while it stands", async () => {
    const net = rig();
    const film = new Film({ ...net, last: 96 });
    film.start();
    await settled();
    for (let frame = 0; frame <= 96; frame += 1) {
      film.want(frame);
      await settled();
      expect(film.nearest(frame)?.frame).toBe(frame);
    }
    expect(net.decode.mock.calls.length).toBeLessThanOrEqual(97 + 16);
    net.decode.mockClear();
    await settled();
    film.want(96);
    await settled();
    expect(net.decode).not.toHaveBeenCalled();
  });

  it("asks for nothing more while it is paused, and carries on where it was", async () => {
    const net = rig({ hold: true });
    const film = new Film({ ...net, last: 96, parallel: 3 });
    film.start();
    film.pause();
    net.waiting.splice(0).forEach((release) => release());
    await settled();
    expect(net.asked).toEqual([0, 8, 16]);
    film.start();
    expect(net.asked).toHaveLength(6);
  });

  it("keeps only the pictures at its edge while it waits for its turn", async () => {
    const net = rig();
    const film = new Film({ ...net, last: 96 });
    film.start();
    film.want(40);
    await settled();
    expect(film.complete).toBe(true);
    expect(film.decoded).toBe(16);
    film.hold = 4;
    expect(film.decoded).toBe(4);
    film.want(96);
    await settled();
    expect(film.nearest(96)?.frame).toBe(96);
    expect(film.decoded).toBeLessThanOrEqual(4);
    film.hold = 16;
    film.want(90);
    await settled();
    expect(film.decoded).toBeGreaterThan(8);
  });

  it("shows the nearest frame it has while others are still coming", async () => {
    const net = rig({ hold: true });
    const film = new Film({ ...net, last: 96, parallel: 3 });
    expect(film.nearest(50)).toBeNull();
    film.start();
    expect(net.asked).toEqual([0, 8, 16]);
    net.waiting.splice(0).forEach((release) => release());
    await settled();
    film.want(50);
    await settled();
    expect(film.nearest(50)?.frame).toBe(16);
    expect(film.loaded).toBe(3);
  });

  it("starts with the frames around you when the page opens halfway down", async () => {
    const net = rig({ hold: true });
    const film = new Film({ ...net, last: 96, parallel: 4 });
    film.start(40);
    expect(new Set(net.asked)).toEqual(new Set([40, 32, 48, 24]));
    film.dispose();
  });

  it("loads only every eighth frame until it is asked for the rest", async () => {
    const net = rig();
    const film = new Film({ ...net, last: 96 });
    film.start(0, 1);
    await settled();
    expect(film.loaded).toBe(13);
    film.start(0, 3);
    await settled();
    expect(film.loaded).toBe(97);
  });

  it("keeps at most 16 decoded pictures and closes the ones it drops", async () => {
    const net = rig();
    const film = new Film({ ...net, last: 96 });
    film.start();
    await settled();
    expect(film.loaded).toBe(97);
    for (let frame = 0; frame <= 96; frame += 1) {
      film.want(frame);
      await settled();
      expect(film.decoded).toBeLessThanOrEqual(16);
      expect(film.nearest(frame)?.frame).toBe(frame);
    }
    expect(net.closed.length).toBe(net.decode.mock.calls.length - film.decoded);
  });

  it("has the right frame after a flick from top to bottom and back", async () => {
    const net = rig();
    const film = new Film({ ...net, last: 96 });
    film.start();
    await settled();
    for (const frame of [0, 96, 3, 61]) {
      film.want(frame);
      expect(film.nearest(frame)).not.toBeNull(); // never blank, even before the new one is ready
      await settled();
      expect(film.nearest(frame)?.frame).toBe(frame);
    }
  });

  it("tries a failed download once more, then goes on without it", async () => {
    const net = rig({ fail: { 8: 1, 16: 5 } });
    const film = new Film({ ...net, last: 24 });
    film.start();
    await settled();
    expect(net.asked.filter((frame) => frame === 8)).toHaveLength(2);
    expect(net.asked.filter((frame) => frame === 16)).toHaveLength(2);
    expect(film.loaded).toBe(24); // all 25 but frame 16
    film.want(16);
    await settled();
    expect([15, 17]).toContain(film.nearest(16)?.frame);
  });

  it("stops everything when it is thrown away", async () => {
    const net = rig({ hold: true });
    const film = new Film({ ...net, last: 96, parallel: 2 });
    film.start();
    film.dispose();
    expect(net.signals.every((signal) => signal.aborted)).toBe(true);
    net.waiting.splice(0).forEach((release) => release());
    await settled();
    expect(net.asked).toHaveLength(2);
    expect(net.decode).not.toHaveBeenCalled();
    expect(film.nearest(0)).toBeNull();
  });

  it("closes a picture that finishes decoding after it was thrown away", async () => {
    const net = rig();
    let finish = () => {};
    const late = { close: vi.fn() } as unknown as ImageBitmap;
    const decode = () => new Promise<ImageBitmap>((resolve) => (finish = () => resolve(late)));
    const film = new Film({ ...net, decode, last: 0 });
    film.start();
    await settled();
    film.dispose();
    finish();
    await settled();
    expect(late.close).toHaveBeenCalled();
  });
});
