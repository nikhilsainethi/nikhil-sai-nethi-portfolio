import { CaseStudyText } from "@/components/journey/CaseStudyText";
import { CASE_STUDIES, CERTIFICATIONS, CONTACT, CURRENT_ROLE, PROFILE, RESULTS, STAGES, TOOLKIT, TOOLKIT_LINE } from "@/lib/career";
import { resumePath, siteName, withBasePath } from "@/lib/site";
import { ThemeButton } from "./ThemeButton";
import styles from "./plain.module.css";

const outside = { target: "_blank", rel: "noreferrer" } as const;

/** Everything on one page, for people who would rather read than walk. Works without scripts. */
export function PlainPage() {
  return (
    <div className={styles.page}>
      <a className={styles.skip} href="#main">
        Skip to content
      </a>
      <header className={styles.header}>
        <a className={styles.walkLink} href={withBasePath("/")}>
          Take the walk
        </a>
        <nav aria-label="Main">
          <ThemeButton className={styles.theme} />
          <a className={styles.resume} href={resumePath} {...outside}>
            Résumé
          </a>
        </nav>
      </header>

      <main id="main">
        <div className={styles.intro}>
          <h1>{siteName}</h1>
          <p className={styles.role}>
            {CURRENT_ROLE.title} at {CURRENT_ROLE.company}
          </p>
          <p>{PROFILE}</p>
          <p className={styles.links}>
            <a href={`mailto:${CONTACT.email}`}>{CONTACT.email}</a>
            <a href={CONTACT.github} {...outside}>
              GitHub
            </a>
            <a href={CONTACT.linkedin} {...outside}>
              LinkedIn
            </a>
          </p>
        </div>

        <section aria-labelledby="path">
          <h2 id="path">The path so far</h2>
          <ol className={styles.stages}>
            {STAGES.map((stage) => (
              <li key={stage.place}>
                <a className={styles.picture} href={withBasePath(`/#${stage.place}`)} aria-label={`See ${stage.title} on the walk`}>
                  {/* eslint-disable-next-line @next/next/no-img-element -- a static export has no image server */}
                  <img src={withBasePath(`/journey/${stage.place}/small.webp`)} width={480} height={300} alt="" loading="lazy" decoding="async" />
                </a>
                <div>
                  <h3>{stage.title}</h3>
                  <p className={styles.role}>{stage.role}</p>
                  <p className={styles.when}>
                    {stage.when}
                    {stage.where && `, ${stage.where}`}
                  </p>
                  {stage.text && <p>{stage.text}</p>}
                  {stage.bullets && (
                    <ul className={styles.bullets}>
                      {stage.bullets.map(({ text }) => (
                        <li key={text}>{text}</li>
                      ))}
                    </ul>
                  )}
                  {stage.studies?.map((id) => (
                    <details key={id} className={styles.study}>
                      <summary>Case study: {CASE_STUDIES[id].category.toLowerCase()}</summary>
                      <CaseStudyText study={CASE_STUDIES[id]} results={RESULTS[id]} level={4} />
                    </details>
                  ))}
                </div>
              </li>
            ))}
          </ol>
        </section>

        <section aria-labelledby="toolkit">
          <h2 id="toolkit">Toolkit</h2>
          <p>{TOOLKIT_LINE}</p>
          <dl className={styles.toolkit}>
            {TOOLKIT.map(({ label, items }) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{items.join(", ")}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section aria-labelledby="certifications">
          <h2 id="certifications">Certifications</h2>
          <ul className={styles.certifications}>
            {CERTIFICATIONS.map(({ short, name, when, href }) => (
              <li key={short}>
                <a href={href} {...outside}>
                  {short}: {name}
                </a>
                <span>{when}</span>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="contact" className={styles.contact}>
          <h2 id="contact">Let’s build something solid</h2>
          <p className={styles.links}>
            <a href={`mailto:${CONTACT.email}`}>{CONTACT.email}</a>
            <a href={CONTACT.github} {...outside}>
              GitHub
            </a>
            <a href={CONTACT.linkedin} {...outside}>
              LinkedIn
            </a>
            <a href={resumePath} {...outside}>
              Résumé
            </a>
          </p>
        </section>
      </main>
    </div>
  );
}
