import { STAGES } from "@/lib/career";
import { PLACES, type PanelId } from "@/lib/journey";
import styles from "./computer.module.css";

/** How new the computer is. The walk goes from a television in the ruins to a sheet of lit glass. */
export type Age = "field" | "dock" | "laptop" | "glass";

type Props = {
  place: string;
  age: Age;
  animated: boolean;
  onOpen: (panel: PanelId) => void;
};

/** What Nikhil did at one place, on that place's own computer. All of it is there at once for screen readers; only its look arrives line by line. */
export function Computer({ place, age, animated, onOpen }: Props) {
  const stage = STAGES.find((each) => each.place === place);
  if (!stage) throw new Error(`No stage for ${place}`);
  const others = PLACES.find((each) => each.id === place)?.marks.filter((mark) => !mark.main) ?? [];
  const command = `open ${stage.title.split(/[\s’]/)[0].toLowerCase()}/experience`;
  let line = 0;
  const next = () => ({ "--line": line++ }) as React.CSSProperties;

  return (
    <div className={styles.computer} data-age={age} data-animated={animated || undefined}>
      <div className={styles.screen}>
        {age === "field" && (
          <p className={styles.command} aria-hidden="true">
            <span style={{ "--letters": command.length + 2 } as React.CSSProperties}>$ {command}</span>
          </p>
        )}
        <div className={styles.role} style={next()}>
          <h3>{stage.role}</h3>
          <p>
            {stage.title}
            {stage.where && `, ${stage.where}`}
          </p>
          <p>{stage.when}</p>
        </div>
        {stage.text && (
          <p className={styles.text} style={next()}>
            {stage.text}
          </p>
        )}
        {stage.bullets && (
          <ul className={styles.work}>
            {stage.bullets.map(({ topic, text }) => (
              <li key={topic} style={next()}>
                <h4>{topic}</h4>
                <p>{text}</p>
              </li>
            ))}
          </ul>
        )}
        {others.length > 0 && (
          <div className={styles.more} style={next()}>
            <h4>Also here</h4>
            <ul>
              {others.map(({ label, opens }) => (
                <li key={opens}>
                  <button type="button" onClick={() => onOpen(opens)}>
                    {label}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
