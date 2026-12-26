"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSystemReducedMotion } from "@/components/infrastructure/InfrastructureShell";
import {
  arrived,
  frameFor,
  frameIn,
  keepIn,
  LENGTH,
  markAt,
  placeAt,
  PLACES,
  positionOfFrame,
  SCENES,
  STOPS,
  stopAt,
  wordsAt,
  type Mark,
  type PanelId,
  type Place,
  type StopId,
  type WordsId,
} from "@/lib/journey";
import { destinationOf } from "@/lib/journey-links";
import { resumePath, withBasePath } from "@/lib/site";
import { themeStorageKey, resolveThemeMode } from "@/lib/theme";
import { Ending } from "./Ending";
import { JourneyCanvas, type Mode, type Showing } from "./JourneyCanvas";
import { JourneyMap, skinFor } from "./JourneyMap";
import { Panel } from "./Panel";
import { PanelContent, PANELS } from "./panels";
import { Marks, Still, Stop, Words } from "./Place";
import { TRACKS } from "./tracks";
import styles from "./journey.module.css";

/** The parts of the page that follow the scroll. */
function partsOf(walk: HTMLElement) {
  const find = <T extends HTMLElement>(selector: string) => walk.querySelector<T>(selector);
  return {
    sections: SCENES.map(({ id }) => find(`[data-section="${id}"]`)),
    stills: SCENES.map(({ id }) => find<HTMLImageElement>(`[data-section="${id}"] img`)),
    words: [...walk.querySelectorAll<HTMLElement>("[data-words]")],
    marks: PLACES.flatMap((place, index) =>
      place.marks.map((mark) => ({ mark, index, id: place.id, element: find<HTMLButtonElement>(`[data-mark="${place.id}/${mark.on}"]`) })),
    ),
  };
}

export function Journey() {
  const root = useRef<HTMLDivElement>(null);
  const veil = useRef<HTMLDivElement>(null);
  const parts = useRef<ReturnType<typeof partsOf> | null>(null);
  const showing = useRef<Showing | null>(null);
  const mode = useRef<Mode>("stills");
  const seen = useRef(new Set<number>([0]));
  const lift = useRef<(() => void) | null>(null);
  const [shownMode, setShownMode] = useState<Mode | null>(null);
  const [at, setAt] = useState<{ stop: StopId; place: number }>({ stop: "forest", place: 0 });
  const [open, setOpen] = useState<PanelId | null>(null);
  const [openedFrom, setOpenedFrom] = useState<PanelId | null>(null);
  const [mapOpen, setMapOpen] = useState(false);
  const [fault, setFault] = useState(false);
  const [paused, setPaused] = useState(false);
  const reduced = useSystemReducedMotion();
  const motionEnabled = !paused && !reduced;

  /** Puts everything where it belongs for a point in the walk. Runs on every frame that moves. */
  const show = useCallback((now: Showing) => {
    showing.current = now;
    const walk = root.current;
    if (!walk) return;
    parts.current ??= partsOf(walk);
    const { sections, stills, words, marks } = parts.current;
    const { position, shape, view } = now;
    const cut = mode.current === "stills";
    const current = placeAt(position);
    const started = position >= 0.47;
    walk.dataset.started = String(started);

    // The pictures under the films: only the ones in use, and never one that is completely covered.
    stills.forEach((still, i) => {
      const section = sections[i];
      if (!still || !section) return;
      const amount = cut ? Number(current >= i) : arrived(i, position);
      const near = i === 0 || (started && Math.abs(i - current) <= 1);
      if (near) seen.current.add(i);
      section.toggleAttribute("data-near", near || (cut && seen.current.has(i)));
      still.style.opacity = amount.toFixed(3);
      if (i < 2) return;
      const covered = !cut && i < SCENES.length - 1 && arrived(i + 1, position) === 1;
      still.style.visibility = amount === 0 || covered ? (cut ? "" : "hidden") : "";
    });
    if (now.ready) lift.current?.();

    const shown = wordsAt(position, cut);
    for (const element of words) {
      const amount = shown[element.dataset.words as WordsId];
      element.style.setProperty("--shown", amount.toFixed(3));
      element.toggleAttribute("data-here", amount > 0.5);
    }
    for (const { mark, index, id, element } of marks) {
      if (!element) continue;
      const amount = shown[id as WordsId];
      const point = markAt(TRACKS[index], mark, cut ? 0 : frameIn(index, position, shape), shape, view);
      const below = mark.below?.includes(shape) ?? false;
      const place = keepIn(point, view, below);
      const there = cut ? amount : amount * Number(point.seen);
      element.style.transform = `translate(${place.x.toFixed(1)}px, ${place.y.toFixed(1)}px)`;
      element.toggleAttribute("data-below", below);
      element.style.opacity = there.toFixed(3);
      element.style.pointerEvents = there > 0.5 ? "auto" : "none";
      element.dataset.side = place.x > view.width * 0.74 ? "left" : place.x < view.width * 0.32 ? "right" : "middle";
    }

    const stop = stopAt(position);
    setAt((before) => (before.stop === stop && before.place === current ? before : { stop, place: current }));
  }, []);

  const changeMode = useCallback(
    (next: Mode) => {
      mode.current = next;
      setShownMode(next);
      if (showing.current) show(showing.current);
    },
    [show],
  );
  useEffect(() => {
    if (showing.current) show(showing.current);
  }, [show, shownMode]);

  /** Going far: straight there, under a moment of the place's own darkness, instead of racing past everything. */
  const jump = useCallback(() => {
    const element = veil.current;
    const walk = root.current;
    if (!element || !walk) return;
    const position = window.scrollY / (walk.offsetHeight / (LENGTH + 1));
    const place = placeAt(position);
    element.style.background = SCENES[place].base;
    element.dataset.on = "true";
    const lifted = () => {
      element.dataset.on = "false";
      lift.current = null;
    };
    lift.current = null;
    window.clearTimeout(Number(element.dataset.timer));
    // Until the film is there. If it is slow, the place's still picture will do.
    element.dataset.timer = String(
      window.setTimeout(() => {
        lift.current = lifted;
        element.dataset.timer = String(window.setTimeout(lifted, 1400));
        if (showing.current?.ready) lifted();
      }, 120),
    );
  }, []);

  const openPanel = (panel: PanelId | null, from: PanelId | null = null) => {
    setOpen(panel);
    setOpenedFrom(from);
  };
  const goTo = (position: number) => {
    const walk = root.current;
    if (walk) window.scrollTo({ top: position * (walk.offsetHeight / (LENGTH + 1)), behavior: "instant" });
  };
  /** Tabbing to something you cannot see brings you to where you can. */
  const bringIntoView = (place: Place, mark: Mark) => {
    const now = showing.current;
    const button = root.current?.querySelector<HTMLElement>(`[data-mark="${place.id}/${mark.on}"]`);
    if (!now || Number(button?.style.opacity || 0) > 0.5) return;
    const index = PLACES.indexOf(place);
    // Pictures stand still, so any point in the place will do.
    goTo(mode.current === "stills" && index > 0 ? STOPS[place.id as StopId] : positionOfFrame(index, frameFor(TRACKS[index], index, mark, now.shape), now.shape));
  };
  const bringEndingIntoView = (stop: "about" | "contact") => {
    const now = showing.current;
    if (now && wordsAt(now.position, mode.current === "stills")[stop] < 0.5) goTo(STOPS[stop]);
  };

  // Addresses that open something, or that moved to another page.
  useEffect(() => {
    const arrive = () => {
      const destination = destinationOf(window.location.hash);
      if (!destination) return;
      if ("page" in destination) window.location.replace(withBasePath(destination.page));
      else if (destination.panel) setOpen(destination.panel);
    };
    const first = window.setTimeout(arrive, 0);
    window.addEventListener("hashchange", arrive);
    return () => {
      window.clearTimeout(first);
      window.removeEventListener("hashchange", arrive);
    };
  }, []);

  // The walk's light is part of its pictures, so what opens here is dark even if the plain pages are not.
  useEffect(() => {
    const page = document.documentElement;
    page.dataset.mode = "dark";
    return () => {
      try {
        page.dataset.mode = resolveThemeMode({ storedValue: window.localStorage.getItem(themeStorageKey) });
      } catch {
        /* Storage is off: dark is the default anyway. */
      }
    };
  }, []);

  // A fault in the signal lab lights a fire where the smoke is.
  useEffect(() => {
    const change = (event: Event) => setFault((event as CustomEvent<string>).detail === "slow-lookup");
    window.addEventListener("infra:lab-scenario", change);
    return () => window.removeEventListener("infra:lab-scenario", change);
  }, []);

  const place = SCENES[at.place];
  useEffect(() => {
    document.documentElement.style.setProperty("--around", place.base);
    return () => {
      document.documentElement.style.removeProperty("--around");
    };
  }, [place]);
  const colours = useMemo(() => ({ "--base": place.base, "--accent": place.accent }) as React.CSSProperties, [place]);

  return (
    <div
      ref={root}
      className={styles.walk}
      data-walk
      data-mode={shownMode ?? undefined}
      data-burning={(open === "signal-lab" && fault) || undefined}
      style={{ "--length": LENGTH, ...colours } as React.CSSProperties}
    >
      <header className={styles.header}>
        <a className={styles.name} href="#start">
          Nikhil Sai Nethi
        </a>
        <nav aria-label="Main">
          <button type="button" className={styles.needsScript} onClick={() => setMapOpen(true)} aria-haspopup="dialog">
            Map
          </button>
          <button
            type="button"
            className={styles.needsScript}
            onClick={() => setPaused(!paused)}
            disabled={reduced}
            aria-pressed={reduced || paused}
          >
            {reduced ? (
              <>
                Motion <span className={styles.extra}>is</span> off
              </>
            ) : (
              <>
                Pause <span className={styles.extra}>motion</span>
              </>
            )}
          </button>
          <a href={withBasePath("/experience/")}>
            Skip <span className={styles.extra}>the walk</span>
          </a>
          <a className={styles.resume} href={resumePath} target="_blank" rel="noreferrer">
            Résumé
          </a>
        </nav>
      </header>

      <main id="main">
        <JourneyCanvas motionEnabled={motionEnabled} onShow={show} onMode={changeMode} onJump={jump} />

        {PLACES.map((each, i) => (
          <section
            key={each.id}
            id={i === 0 ? "start" : undefined}
            className={styles.place}
            data-section={each.id}
            style={{ "--base": each.base, "--accent": each.accent } as React.CSSProperties}
            aria-label={i === 0 ? "Start" : each.title}
          >
            <Still of={SCENES[i]} first={i === 0} />
            {i === 0 && (
              <>
                <Stop id="start" />
                <div className={styles.words} data-words="intro">
                  <h1>
                    <span className={styles.big}>
                      Nikhil <br />
                      Sai Nethi
                    </span>
                    <span className={styles.role}>
                      Software Engineer, <span className={styles.together}>AI Infrastructure at Google</span>
                    </span>
                  </h1>
                  <p>
                    Six places, from a college forest to a machine city. <span className={styles.together}>Scroll to walk.</span>
                  </p>
                </div>
                <noscript>
                  <p className={styles.plain}>
                    Scripts are off, so this is the walk as pictures. The work behind each place is on{" "}
                    <a href={withBasePath("/experience/")}>the plain page</a>.
                  </p>
                </noscript>
              </>
            )}
            <Stop id={each.id as StopId} />
            <Words place={each} />
            <Marks place={each} onOpen={openPanel} onFocus={bringIntoView} />
          </section>
        ))}

        <Ending onFocus={bringEndingIntoView} />
      </main>

      <div ref={veil} className={styles.veil} aria-hidden="true" />

      <JourneyMap open={mapOpen} onClose={() => setMapOpen(false)} skin={skinFor(at.place)} at={at.stop} />
      <Panel
        title={open ? PANELS[open].title : "Closed"}
        wide={open ? PANELS[open].wide : false}
        open={open !== null}
        onClose={() => openPanel(null)}
        onBack={openedFrom ? () => openPanel(openedFrom) : undefined}
        style={colours}
      >
        {open && <PanelContent key={open} id={open} animated={motionEnabled} onOpen={(panel) => openPanel(panel, open)} />}
      </Panel>
    </div>
  );
}
