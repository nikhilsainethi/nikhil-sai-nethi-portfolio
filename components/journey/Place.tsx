import { FILM, STOPS, type Mark, type PanelId, type Place as PlaceData, type Scene, type StopId } from "@/lib/journey";
import { oldNamesOf } from "@/lib/journey-links";
import { withBasePath } from "@/lib/site";
import styles from "./journey.module.css";

/** A scene's picture, framed for the window's shape. The page works with only this: the scene's film is drawn on top of it. */
export function Still({ of, first = false }: { of: Scene; first?: boolean }) {
  const source = (shape: string) => withBasePath(`/journey/${of.film}/still-${shape}.webp`);
  return (
    <picture>
      <source media="(max-aspect-ratio: 9999/10000)" srcSet={source("tall")} width={FILM.tall.width} height={FILM.tall.height} />
      <img
        className={styles.still}
        src={source("wide")}
        width={FILM.wide.width}
        height={FILM.wide.height}
        alt={of.scene}
        fetchPriority={first ? "high" : "auto"}
        loading={first ? "eager" : "lazy"}
        decoding={first ? "sync" : "async"}
      />
    </picture>
  );
}

/** Where the browser goes for an address. Old addresses of the same stop are here too. */
export function Stop({ id }: { id: StopId }) {
  const style = { "--at": STOPS[id] } as React.CSSProperties;
  return (
    <>
      {[...(id === "start" ? [] : [id]), ...oldNamesOf(id)].map((name) => (
        <span key={name} id={name} className={styles.stop} style={style} />
      ))}
    </>
  );
}

/** A place's title, dates and one line. */
export function Words({ place }: { place: PlaceData }) {
  return (
    <div className={styles.words} data-words={place.id}>
      <h2>{place.title}</h2>
      <p className={styles.where}>{place.where}</p>
      <p>{place.line}</p>
    </div>
  );
}

type MarksProps = { place: PlaceData; onOpen: (panel: PanelId) => void; onFocus: (place: PlaceData, mark: Mark) => void };

/** The buttons that ride on things in the picture. */
export function Marks({ place, onOpen, onFocus }: MarksProps) {
  return place.marks.map((mark) => (
    <button
      key={mark.on}
      type="button"
      className={styles.mark}
      data-mark={`${place.id}/${mark.on}`}
      data-main={mark.main}
      onClick={() => onOpen(mark.opens)}
      onFocus={() => onFocus(place, mark)}
      aria-haspopup="dialog"
    >
      {mark.opens === "signal-lab" && <span className={styles.fire} aria-hidden="true" />}
      <span className={styles.dot} />
      <span className={styles.label}>{mark.label}</span>
    </button>
  ));
}
