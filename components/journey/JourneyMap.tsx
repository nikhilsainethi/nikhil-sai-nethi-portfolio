"use client";

import { PLACES, type StopId } from "@/lib/journey";
import { useDialog } from "./Panel";
import styles from "./map.module.css";

/** What people carried to find their way: paper, then a phone, then a display in front of their eyes. */
export type Skin = "paper" | "phone" | "display";
export const skinFor = (place: number): Skin => (place === 0 ? "paper" : place < 5 ? "phone" : "display");

type MapStop = { id: StopId; title: string; where: string; across: number; drawing: React.ReactNode };

const DRAWINGS: Record<string, React.ReactNode> = {
  forest: <path d="M12 21v-5M12 3 6.5 10H9l-3.5 6h13L15 10h2.5L12 3Z" />,
  "first-signal": <path d="M12 9.5 8.5 21m3.5-11.5L15.5 21M9.8 17h4.4M12 9.5a1.2 1.2 0 1 0 0-2.4 1.2 1.2 0 0 0 0 2.4ZM8.3 12a5.2 5.2 0 0 1 0-7.4m7.4 0a5.2 5.2 0 0 1 0 7.4M5.6 14.2a8.6 8.6 0 0 1 0-11.8m12.8 0a8.6 8.6 0 0 1 0 11.8" />,
  "across-the-ocean": <path d="M20.5 3.5c-1-1-2.4-.6-3.3.3L14 7 5 4.8 3.6 6.2l7.2 4-3.4 3.4-2.6-.4-1.2 1.2 3.4 2 2 3.4 1.2-1.2-.4-2.6 3.4-3.4 4 7.2 1.4-1.4L16.4 9.4l3.8-2.6c.9-.9 1.3-2.3.300-3.3Z" />,
  cargo: <path d="M12 2v4m0 0L6 11m6-5 6 5M4 11h16v10H4V11Zm0 5h16M9 11v10m6-10v10" />,
  lookout: <path d="M12 2 5.5 6h13L12 2ZM7 6v4h10V6M6 10h12M8 10 6 21m10-11 2 11M7.5 13.5l9 4m0-4-9 4" />,
  "machine-city": <path d="M3 21V9h5v12M8 21V4h7v17m0 0V11h6v10M2 21h20M10.5 8h2m-2 4h2m-2 4h2M5.5 12v0m0 4v0m12.5-2v0m0 3.5v0" />,
  contact: <path d="M12 3v14M6 21h12M4 17h16M8.5 7a4.5 4.5 0 0 1 0-5M15.5 2a4.5 4.5 0 0 1 0 5" />,
};
const ACROSS = [17, 27, 15, 28, 18, 27, 16]; // how the trail winds, in percent

const STOPS_ON_MAP: MapStop[] = [
  ...PLACES.map(({ id, title, where }) => ({ id: id as StopId, title, where })),
  { id: "contact" as const, title: "The roof", where: "Email, GitHub and LinkedIn" },
].map((stop, i) => ({ ...stop, across: ACROSS[i], drawing: DRAWINGS[stop.id] }));

type Props = { open: boolean; onClose: () => void; skin: Skin; at: StopId };

export function JourneyMap({ open, onClose, skin, at }: Props) {
  const dialog = useDialog(open);
  const here = at === "about" ? "machine-city" : at === "start" ? "forest" : at; // the core is inside the city's data center
  const reached = STOPS_ON_MAP.findIndex((stop) => stop.id === here);

  return (
    <dialog
      ref={dialog}
      className={styles.map}
      data-skin={skin}
      aria-label="Map"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onClick={(event) => {
        if (event.target === dialog.current) onClose();
      }}
    >
      {open && (
        <div className={styles.sheet}>
          <div className={styles.top}>
            <h2>Map</h2>
            <button type="button" onClick={onClose}>
              Close
            </button>
          </div>
          <ol className={styles.stops}>
            <svg className={styles.trail} viewBox="0 0 100 700" preserveAspectRatio="none" aria-hidden="true">
              {STOPS_ON_MAP.slice(1).map((stop, i) => {
                const [x0, x1, y0, y1] = [ACROSS[i], stop.across, i * 100 + 50, i * 100 + 150];
                return (
                  <path
                    key={stop.id}
                    data-walked={i < reached || undefined}
                    d={`M${x0} ${y0}C${x0} ${y0 + 55} ${x1} ${y1 - 55} ${x1} ${y1}`}
                    vectorEffect="non-scaling-stroke"
                  />
                );
              })}
            </svg>
            {STOPS_ON_MAP.map((stop) => (
              <li key={stop.id} style={{ "--across": `${stop.across}%` } as React.CSSProperties}>
                {/* The browser goes there by itself, so the back button and shared links work. */}
                <a href={`#${stop.id}`} aria-current={stop.id === here ? "location" : undefined} onClick={onClose}>
                  <svg className={styles.drawing} viewBox="0 0 24 24" aria-hidden="true">
                    {stop.drawing}
                  </svg>
                  <span>
                    <strong>{stop.title}</strong>
                    <span className={styles.where}>{stop.where}</span>
                    {stop.id === here && <span className={styles.here}>You are here</span>}
                  </span>
                </a>
              </li>
            ))}
          </ol>
        </div>
      )}
    </dialog>
  );
}
