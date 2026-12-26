/**
 * One film: numbered pictures that arrive in a useful order and are decoded
 * just before they are needed. Downloads are kept compressed (about 100 KB
 * each); only a few are ever decoded, because one decoded picture is 5.8 MB.
 */

export type FilmOptions = {
  url: (frame: number) => string;
  last: number;
  fetchBlob?: (url: string, signal: AbortSignal) => Promise<Blob>;
  decode?: (blob: Blob) => Promise<ImageBitmap>;
  /** Downloads at the same time. */
  parallel?: number;
  /** Decoded pictures kept at the same time. */
  keep?: number;
};

const DECODERS = 4;
/** Failed downloads, with none that worked, before a film is given up. The place's still picture stays. */
const ENOUGH = 8;

async function download(url: string, signal: AbortSignal) {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error(`${response.status} for ${url}`);
  return response.blob();
}

const decodePicture = (blob: Blob) =>
  createImageBitmap(blob, { colorSpaceConversion: "none", premultiplyAlpha: "none" });

/** Every eighth frame first, then every fourth, then the rest. */
function groups(last: number): number[][] {
  const tiers: number[][] = [[], [], []];
  for (let frame = 0; frame <= last; frame += 1) {
    tiers[frame % 8 === 0 || frame === last ? 0 : frame % 4 === 0 ? 1 : 2].push(frame);
  }
  return tiers;
}

export const loadOrder = (last: number) => groups(last).flat();

export class Film {
  private readonly options: Required<FilmOptions>;
  private readonly abort = new AbortController();
  private readonly waiting: Set<number>[];
  private readonly failed = new Set<number>();
  private readonly blobs = new Map<number, Blob>();
  private readonly pictures = new Map<number, ImageBitmap>();
  private readonly decoding = new Set<number>();
  private downloads = 0;
  private open = 0;
  private wanted = 0;
  private direction = 1;
  private most: number;
  private paused = false;

  constructor(options: FilmOptions) {
    this.options = { fetchBlob: download, decode: decodePicture, parallel: 6, keep: 16, ...options };
    this.most = this.options.keep;
    this.waiting = groups(options.last).map((group) => new Set(group));
  }

  get loaded() {
    return this.blobs.size;
  }

  get decoded() {
    return this.pictures.size;
  }

  /** Everything it is going to get has arrived. */
  get complete() {
    return this.open === 3 && this.downloads === 0 && this.waiting.every((group) => group.size === 0);
  }

  /** How many decoded pictures to keep: many for the film that is playing, a few for one that waits. */
  set hold(pictures: number) {
    this.most = pictures;
    this.makeRoom(this.room);
  }

  private get room() {
    return Math.min(this.most, this.options.keep);
  }

  /**
   * Begin loading around a frame. `detail` is how far to go: 1 stops after every
   * eighth frame, 2 after every fourth, 3 loads them all. Call again to go further.
   */
  start(from = 0, detail: 1 | 2 | 3 = 3) {
    if (!this.open) this.wanted = Math.round(from);
    this.open = Math.max(this.open, detail);
    this.paused = false;
    this.fill();
  }

  /** Ask for nothing more until the next start, so that a film someone has left does not hold up the one ahead. */
  pause() {
    this.paused = true;
  }

  /** Say which frame is about to be shown, so it and its neighbours get ready. */
  want(frame: number) {
    const next = Math.round(frame);
    if (next !== this.wanted) this.direction = next > this.wanted ? 1 : -1;
    this.wanted = next;
    this.prepare();
  }

  /** The closest picture that is ready to draw. */
  nearest(frame: number): { frame: number; image: ImageBitmap } | null {
    let best: { frame: number; image: ImageBitmap } | null = null;
    for (const [candidate, image] of this.pictures) {
      if (!best || Math.abs(candidate - frame) < Math.abs(best.frame - frame)) best = { frame: candidate, image };
    }
    return best;
  }

  dispose() {
    this.abort.abort();
    for (const picture of this.pictures.values()) picture.close();
    this.pictures.clear();
    this.blobs.clear();
  }

  private closest(frames: Iterable<number>) {
    let best = -1;
    for (const frame of frames) {
      if (best < 0 || Math.abs(frame - this.wanted) < Math.abs(best - this.wanted)) best = frame;
    }
    return best;
  }

  private fill() {
    while (!this.paused && this.downloads < this.options.parallel && !this.abort.signal.aborted) {
      const group = this.waiting.slice(0, this.open).find((frames) => frames.size > 0);
      if (!group) return;
      const frame = this.closest(group);
      group.delete(frame);
      this.downloads += 1;
      void this.load(frame, group);
    }
  }

  private async load(frame: number, group: Set<number>) {
    try {
      const blob = await this.options.fetchBlob(this.options.url(frame), this.abort.signal);
      if (this.abort.signal.aborted) return;
      this.blobs.set(frame, blob);
      this.prepare();
    } catch {
      if (this.abort.signal.aborted) return;
      if (!this.failed.has(frame)) group.add(frame); // one more try
      this.failed.add(frame);
      if (this.blobs.size === 0 && this.failed.size >= ENOUGH) this.waiting.forEach((frames) => frames.clear()); // it is not there
    } finally {
      this.downloads -= 1;
      this.fill();
    }
  }

  /** The frames worth having decoded now: mostly ahead, a few behind. */
  private window() {
    const ahead = Math.ceil(this.room * 0.6);
    const frames: number[] = [];
    const taken = new Set<number>();
    const add = (frame: number) => {
      if (frames.length < this.room && this.blobs.has(frame) && !taken.has(frame)) {
        taken.add(frame);
        frames.push(frame);
      }
    };
    add(this.wanted);
    for (let i = 1; i <= ahead; i += 1) {
      add(this.wanted + i * this.direction);
      if (i <= this.room - ahead - 1) add(this.wanted - i * this.direction);
    }
    // While little has arrived, the nearest frames that exist are better than none.
    if (frames.length < 3) {
      [...this.blobs.keys()]
        .sort((a, b) => Math.abs(a - this.wanted) - Math.abs(b - this.wanted))
        .slice(0, 3)
        .forEach(add);
    }
    return frames;
  }

  private prepare() {
    if (this.abort.signal.aborted) return;
    const frames = this.window();
    for (const frame of frames) {
      if (this.decoding.size >= DECODERS) return;
      if (!this.pictures.has(frame) && !this.decoding.has(frame)) void this.decode(frame);
    }
  }

  private async decode(frame: number) {
    const blob = this.blobs.get(frame);
    if (!blob) return;
    this.decoding.add(frame);
    try {
      const picture = await this.options.decode(blob);
      if (this.abort.signal.aborted) {
        picture.close();
        return;
      }
      this.makeRoom(this.room - 1);
      if (this.pictures.size >= this.room) return picture.close(); // the film moved on while this was being decoded
      this.pictures.set(frame, picture);
    } catch {
      this.blobs.delete(frame); // a damaged file: carry on with its neighbours
    } finally {
      this.decoding.delete(frame);
    }
    this.prepare();
  }

  /** Lets go of the pictures furthest away, but never one that is still wanted: it would only be decoded again. */
  private makeRoom(most: number) {
    const wanted = new Set(this.window());
    while (this.pictures.size > most) {
      let farthest = -1;
      for (const frame of this.pictures.keys()) {
        if (wanted.has(frame)) continue;
        if (farthest < 0 || Math.abs(frame - this.wanted) > Math.abs(farthest - this.wanted)) farthest = frame;
      }
      if (farthest < 0) return;
      this.pictures.get(farthest)?.close();
      this.pictures.delete(farthest);
    }
  }
}
