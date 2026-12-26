"use client";

import { useEffect, useRef } from "react";
import { webglAvailable } from "@/components/infrastructure/WorldCanvas";
import {
  cover,
  ease,
  FILM,
  frameIn,
  lastOf,
  LENGTH,
  momentAt,
  paceAt,
  positionOfFrame,
  restFrame,
  rise,
  SCENES,
  settle,
  shapeFor,
  type Moment,
  type Point,
  type Shape,
  type Size,
} from "@/lib/journey";
import { withBasePath } from "@/lib/site";
import { Film } from "./frames";
import { createLiquid } from "./passages/liquid";
import type { Cut } from "./passages/stage";
import type { Air, JourneyRenderer, Strip } from "./renderer";
import { TRACKS } from "./tracks";
import styles from "./journey.module.css";

/** What is on screen right now. Sent on every drawn frame, so the page's text can keep in step. */
export type Showing = {
  position: number;
  moment: Moment;
  shape: Shape;
  view: Size;
  /** The film has something to show here. Until then its first picture is up. */
  ready: boolean;
};
export type Mode = "film" | "stills";

type Props = {
  motionEnabled: boolean;
  onShow: (showing: Showing) => void;
  onMode: (mode: Mode) => void;
  /** The visitor went somewhere far away, so the page should not play everything in between. */
  onJump?: () => void;
};

const JUMP = 2.2; // screens

const REST_AFTER = 250; // milliseconds without scrolling before the walk finishes its step
const WEIGHT = 170; // milliseconds: how gently the walk picks up and slows down
const LAST = SCENES.length - 1;

/** The air of each scene, from the forest's lit dust to the city's rain and the clear night on the roof. */
const AIR: Air[] = [
  { mist: [0.16, 0.144, 0.112], dust: 1, rain: 0 },
  { mist: [0.05, 0.095, 0.115], dust: 0, rain: 0 },
  { mist: [0.1, 0.082, 0.055], dust: 0.22, rain: 0 },
  { mist: [0.1, 0.082, 0.088], dust: 0, rain: 0 },
  { mist: [0.13, 0.1, 0.082], dust: 0, rain: 0 },
  { mist: [0.06, 0.08, 0.11], dust: 0, rain: 1 },
  { mist: [0.02, 0.06, 0.07], dust: 0, rain: 0 },
  { mist: [0.05, 0.045, 0.085], dust: 0, rain: 0 },
];
function airBetween(a: Air, b: Air, t: number): Air {
  const mix = (from: number, to: number) => from + (to - from) * t;
  return {
    mist: [mix(a.mist[0], b.mist[0]), mix(a.mist[1], b.mist[1]), mix(a.mist[2], b.mist[2])],
    dust: mix(a.dust, b.dust),
    rain: mix(a.rain, b.rain),
  };
}

/** Where the path disappears, in shares of a film's picture. The camera is always at the same height and tilt. */
const AHEAD: Record<Shape, Point> = { wide: { x: 0.462, y: 0.615 }, tall: { x: 0.31, y: 0.575 } };
/** The explorer's raised phone in the first signal, which is where the daylight comes out of it. */
const PHONE: Record<Shape, Point> = { wide: { x: 0.52, y: 0.6 }, tall: { x: 0.425, y: 0.565 } };
/** Decoded pictures kept: in the film you are in, in each of two while one turns into the other, and in one that waits. */
const KEEP = { alone: 16, shared: 10, waiting: 4 };

/** The first frame is the still that is already on screen, so it is not downloaded twice. */
const frameUrl = (place: number, shape: Shape, frame: number) =>
  withBasePath(`/journey/${SCENES[place].film}/${frame === 0 ? `still-${shape}` : `${shape}/${String(frame).padStart(3, "0")}`}.webp`);

/** Everything on the page that decides a scroll position, measured only when it can have changed. */
function measure(canvas: HTMLElement, walk: HTMLElement) {
  const view = { width: Math.max(1, canvas.clientWidth), height: Math.max(1, canvas.clientHeight) };
  return { view, shape: shapeFor(view.width, view.height), screen: walk.offsetHeight / (LENGTH + 1) };
}

/** Turning a phone or resizing a window changes how long a screen is. Stay at the same point in the walk. */
function holdPlace(position: number, screen: number) {
  const top = position * screen;
  if (Math.abs(window.scrollY - top) > 1) window.scrollTo({ top, behavior: "instant" });
}

/** Stills: nothing is drawn or animated. The page only needs to know which place is showing. */
function followStills(canvas: HTMLElement, walk: HTMLElement, onShow: Props["onShow"]) {
  let position = 0;
  let length = 0;
  const update = () => {
    const { view, shape, screen } = measure(canvas, walk);
    if (length && screen !== length) holdPlace(position, screen);
    length = screen;
    position = window.scrollY / screen || 0;
    onShow({ position, moment: momentAt(position, 1), shape, view, ready: true });
  };
  update();
  window.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
  return () => {
    window.removeEventListener("scroll", update);
    window.removeEventListener("resize", update);
  };
}

function playFilm(
  canvas: HTMLCanvasElement,
  walk: HTMLElement,
  renderer: JourneyRenderer,
  onShow: Props["onShow"],
  onReady: () => void,
  onJump: () => void,
) {
  let { view, shape, screen } = measure(canvas, walk);
  /** The film you are in and its neighbours. */
  const films = new Map<number, Film>();
  let alone = true; // the first film's download is still sparing
  let drawn = false;

  let scroll = window.scrollY;
  let target = scroll / screen;
  let position = target;
  let direction: 1 | -1 = 1;
  let scrolledAt = -Infinity;
  let resting = false;
  let holding = false; // a finger is on the screen
  let everScrolled = scroll > 1;
  let reported = "";

  const liquid = createLiquid();
  let pointer: Point | null = null;
  const touch = { x: 0, y: 0, strength: 0 };

  const filmOf = (place: number) => {
    const known = films.get(place);
    if (known) return known;
    const cut = shape;
    const film = new Film({ url: (frame) => frameUrl(place, cut, frame), last: lastOf(place, cut) });
    films.set(place, film);
    return film;
  };
  const forget = () => {
    films.forEach((film) => film.dispose());
    films.clear();
  };

  /** The cut-out of the explorer for a scene's way out. Only the first signal's explorer holds up a phone, and only the core's is further away. */
  let figure = "";
  const figureFor = (place: number) => {
    const wanted = `${shape}-${place === 1 ? "phone" : place === LAST - 1 ? "open" : "plain"}`;
    if (figure === wanted) return;
    figure = wanted;
    const cut: Cut = place === LAST - 1 ? `${shape}-open` : shape;
    renderer.explorer(null, cut);
    void fetch(withBasePath(`/journey/explorer/${wanted}.webp`))
      .then((response) => (response.ok ? response.blob() : Promise.reject(new Error(String(response.status)))))
      .then((blob) => createImageBitmap(blob, { colorSpaceConversion: "none", premultiplyAlpha: "none" }))
      .then((image) => {
        if (figure === wanted && !stopped) renderer.explorer(image, cut);
      })
      .catch(() => {
        /* The passages work without it: the explorer is still in both pictures underneath. */
      });
  };

  /** Downloads what is needed here, then what comes next. Films further away are let go. */
  const load = ({ kind, place, progress }: Moment) => {
    if (!everScrolled) {
      if (alone) filmOf(0).start(0, 1);
      alone = false;
      return;
    }
    for (const [at, film] of films) {
      if (Math.abs(at - place) <= 1) continue;
      film.dispose();
      films.delete(at);
    }
    const film = filmOf(place);
    const between = kind === "passage";
    const frame = frameIn(place, position, shape);
    film.hold = between ? KEEP.shared : KEEP.alone;
    film.start(frame, 3);
    film.want(frame);
    const ahead = direction > 0;
    for (const at of [place - 1, place + 1]) {
      if (at < 0 || at > LAST) continue;
      const next = ahead === at > place;
      const reached = between && at > place;
      const there = frameIn(at, position, shape); // its first or last picture, unless you are on your way in
      const close = between || (ahead ? progress > 0.3 : progress < 0.7);
      if (next && (film.complete || close)) filmOf(at).start(there, film.complete || reached ? 3 : 1);
      const neighbour = films.get(at);
      if (!neighbour) continue;
      if (reached) neighbour.start(there, 3);
      else if (!next) neighbour.pause();
      neighbour.hold = reached ? KEEP.shared : KEEP.waiting;
      neighbour.want(there);
    }
    if (place > 0 && place < LAST) figureFor(place);
    if (kind === "film" && drawn) renderer.prepare(ahead || place === 0 ? place : place - 1);
  };

  load(momentAt(position, 1));
  renderer.resize(view);

  const resize = () => {
    const measured = measure(canvas, walk);
    if (measured.screen === screen && measured.view.width === view.width && measured.view.height === view.height) return;
    const before = shape;
    const length = screen;
    ({ view, shape, screen } = measured);
    renderer.resize(view);
    reported = "";
    if (screen !== length) {
      holdPlace(scroll / length, screen);
      scroll = window.scrollY; // not something the visitor did
    }
    if (shape === before) return;
    // The other cut of the films, at the same point in the walk. The still is up until it arrives.
    forget();
    alone = true;
    load(momentAt(position, 1));
  };
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  observer.observe(walk);

  const move = (event: PointerEvent) => {
    if (event.pointerType === "touch") return;
    if (!pointer) Object.assign(touch, { x: event.clientX / view.height, y: event.clientY / view.height });
    pointer = { x: event.clientX / view.height, y: event.clientY / view.height };
  };
  const leave = () => {
    pointer = null;
  };
  const hold = () => {
    holding = true;
  };
  const letGo = (event: TouchEvent) => {
    holding = event.touches.length > 0;
    scrolledAt = performance.now();
  };
  window.addEventListener("touchstart", hold, { passive: true });
  window.addEventListener("touchend", letGo, { passive: true });
  window.addEventListener("touchcancel", letGo, { passive: true });
  window.addEventListener("pointermove", move, { passive: true });
  document.documentElement.addEventListener("pointerleave", leave);

  /** The two pictures of a place's film around this point in the walk, or null while there are none. */
  const stripOf = (place: number): Strip | null => {
    const film = films.get(place);
    const frame = frameIn(place, position, shape);
    const low = Math.floor(frame + 1e-6);
    const first = film?.nearest(low);
    if (!film || !first) return null;
    const following = first.frame === low ? film.nearest(Math.min(low + 1, lastOf(place, shape))) : null;
    const second = following?.frame === low + 1 ? following : first;
    const named = (found: { frame: number; image: ImageBitmap }) => ({ key: `${place}-${shape}-${found.frame}`, image: found.image });
    // A short blend: long enough to be smooth, too short to see double.
    return { first: named(first), second: named(second), blend: rise(frame - low, 0.25, 0.75) };
  };

  /** A point of a film's picture as a share of the window. */
  const share = (point: Point): Point => {
    const { x, y } = cover(point, shape, view);
    return { x: x / view.width, y: y / view.height };
  };

  /** Where the way out of a place begins, on the thing it comes from. */
  const originOf = (place: number): Point => {
    if (place === 1) return share(PHONE[shape]);
    const from = { 0: { at: 1, name: "tower" }, 2: { at: 2, name: "notebook" }, 5: { at: 5, name: "doors" } }[place];
    if (!from) return share(AHEAD[shape]);
    const [x, y] = TRACKS[from.at][shape][from.name][Math.round(frameIn(from.at, position, shape))];
    return share({ x, y });
  };

  const airAt = ({ kind, place, progress }: Moment) => {
    if (kind === "passage") return airBetween(AIR[place], AIR[place + 1], rise(progress, 0.2, 1));
    return AIR[place];
  };

  let last = performance.now();
  let skipped = false;
  let request = 0;
  let stopped = false;

  const tick = (now: number) => {
    request = window.requestAnimationFrame(tick);
    const milliseconds = Math.min(100, Math.max(0, now - last));

    // Safari scrolls by itself when the phone turns. Put that right before reading it as the visitor's.
    if (window.scrollY !== scroll) resize();
    if (window.scrollY !== scroll) {
      direction = window.scrollY > scroll ? 1 : -1;
      scroll = window.scrollY;
      scrolledAt = now;
      resting = false;
      everScrolled = true;
    }
    if (!resting) target = Math.min(LENGTH, Math.max(0, scroll / screen));
    const aimed = momentAt(target, 1);
    if (!resting && !holding && everScrolled && now - scrolledAt > REST_AFTER) {
      const { place } = aimed;
      target = positionOfFrame(place, restFrame(frameIn(place, target, shape), direction, lastOf(place, shape)), shape);
      resting = true;
      // The page comes along. Otherwise the next small scroll would start from behind the explorer, and walk them backwards.
      if (Math.abs(target - scroll / screen) * screen > 1) window.scrollTo({ top: target * screen, behavior: "instant" });
      scroll = window.scrollY;
    }

    if (Math.abs(target - position) > JUMP) {
      position = target;
      onJump();
    }

    // Nothing to follow: half the frames are plenty for drifting mist.
    const still = position === target;
    skipped = still && drawn && !skipped && aimed.kind !== "passage" && !AIR[aimed.place].rain;
    if (skipped) return;
    last = now;

    position = resting ? settle(position, target, milliseconds, paceAt(position, shape)) : ease(position, target, milliseconds, WEIGHT);
    if (Math.abs(position - target) < 2e-4) position = target;

    const moment = momentAt(position, 1);
    load(moment);
    const report = (ready: boolean) => {
      const now = `${position} ${ready}`;
      if (now !== reported) onShow({ position, moment, shape, view, ready });
      reported = now;
    };
    const begin = () => {
      if (!drawn) onReady();
      drawn = true;
    };
    // Between places there are two films. If only one of them has arrived, that one is shown by itself.
    const leaving = stripOf(moment.place);
    const reaching = moment.kind === "passage" ? stripOf(moment.place + 1) : null;
    const here = leaving ?? reaching;
    const there = leaving ? reaching : null;
    if (!here) {
      canvas.style.visibility = "hidden"; // nothing to draw yet: the ordinary pictures are underneath
      if (everScrolled) begin();
      report(false);
      return;
    }
    canvas.style.visibility = "visible";

    const { progress, place } = moment;
    const amount = there ? progress : 0;
    const pressing = pointer ? 1 - rise(amount, 0.82, 1) : 0;
    touch.strength = ease(touch.strength, pressing, milliseconds, 160);
    if (pointer) {
      touch.x = ease(touch.x, pointer.x, milliseconds, 70);
      touch.y = ease(touch.y, pointer.y, milliseconds, 70);
    }
    const origin = there ? originOf(place) : { x: 0, y: 0 };
    renderer.draw({
      seconds: (now / 1000) % 3600,
      air: airAt(moment),
      here,
      keep: FILM[shape].keep,
      passage: there
        ? {
            place,
            there,
            progress,
            step: frameIn(place + 1, position, shape),
            touch,
            origin,
            ahead: share(AHEAD[shape]),
            drops: place === 0 ? liquid.drops(progress, { aspect: view.width / view.height, origin }, pointer, milliseconds) : [],
          }
        : undefined,
    });
    begin();
    report(true);
  };
  request = window.requestAnimationFrame(tick);

  return () => {
    stopped = true;
    window.cancelAnimationFrame(request);
    observer.disconnect();
    window.removeEventListener("touchstart", hold);
    window.removeEventListener("touchend", letGo);
    window.removeEventListener("touchcancel", letGo);
    window.removeEventListener("pointermove", move);
    document.documentElement.removeEventListener("pointerleave", leave);
    forget();
  };
}

/** Resolves once the first picture is on screen, so nothing else competes with it on a slow connection. */
function firstPicture(walk: HTMLElement) {
  const image = walk.querySelector("img");
  if (!image || image.complete) return Promise.resolve();
  return new Promise<void>((resolve) => {
    image.addEventListener("load", () => resolve(), { once: true });
    image.addEventListener("error", () => resolve(), { once: true });
  });
}

export function JourneyCanvas({ motionEnabled, onShow, onMode, onJump }: Props) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    const walk = canvas?.closest<HTMLElement>("[data-walk]");
    if (!canvas || !walk) return;
    let stop = followStills(canvas, walk, onShow); // until the film is ready, or for good
    let renderer: JourneyRenderer | null = null;
    let cancelled = false;

    const fallBack = () => {
      stop();
      stop = followStills(canvas, walk, onShow);
      onMode("stills");
    };
    if (!motionEnabled || !webglAvailable()) {
      onMode("stills");
      return () => stop();
    }

    firstPicture(walk)
      .then(() => import("./renderer"))
      .then(({ createRenderer }) => {
        if (cancelled) return;
        renderer = createRenderer(canvas, fallBack);
        stop();
        stop = playFilm(canvas, walk, renderer, onShow, () => onMode("film"), () => onJump?.());
      })
      .catch(() => {
        if (!cancelled) fallBack();
      });

    return () => {
      cancelled = true;
      stop();
      renderer?.dispose();
    };
  }, [motionEnabled, onShow, onMode, onJump]);

  return <canvas ref={ref} className={styles.canvas} aria-hidden="true" />;
}
