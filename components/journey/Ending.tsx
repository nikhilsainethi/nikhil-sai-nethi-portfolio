import { CONTACT, PROFILE } from "@/lib/career";
import { PLACES, SCENES, type Scene, type StopId } from "@/lib/journey";
import { heroPortraitPath, resumePath, withBasePath } from "@/lib/site";
import styles from "./journey.module.css";
import { Still, Stop } from "./Place";

const [CORE, ROOF] = SCENES.slice(PLACES.length);

type Props = { onFocus: (stop: "about" | "contact") => void };

/** Behind the city's doors: in the core, and out on the roof. */
export function Ending({ onFocus }: Props) {
  return (
    <>
      <Room scene={CORE} onFocus={() => onFocus("about")}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className={styles.portrait} src={heroPortraitPath} width={580} height={700} alt="Nikhil Sai Nethi" loading="lazy" decoding="async" />
        <h2>
          Curious by nature. <br />
          Reliable by design.
        </h2>
        <p>{PROFILE}</p>
        <p className={styles.links}>
          <a href={withBasePath("/experience/")}>See my full experience</a>
        </p>
      </Room>

      <Room scene={ROOF} onFocus={() => onFocus("contact")}>
        <h2>
          Let’s build <br />
          something solid.
        </h2>
        <p className={styles.links}>
          <a href={`mailto:${CONTACT.email}`}>{CONTACT.email}</a>
          <a href={CONTACT.github} target="_blank" rel="noreferrer">
            GitHub
          </a>
          <a href={CONTACT.linkedin} target="_blank" rel="noreferrer">
            LinkedIn
          </a>
          <a href={resumePath} target="_blank" rel="noreferrer">
            Résumé
          </a>
        </p>
      </Room>
    </>
  );
}

function Room({ scene, onFocus, children }: { scene: Scene; onFocus: () => void; children: React.ReactNode }) {
  return (
    <section
      className={styles.place}
      data-section={scene.id}
      style={{ "--base": scene.base, "--accent": scene.accent } as React.CSSProperties}
      aria-label={scene.title}
    >
      <Still of={scene} />
      <Stop id={scene.id as StopId} />
      <div className={styles.words} data-words={scene.id} onFocus={onFocus}>
        {children}
      </div>
    </section>
  );
}
