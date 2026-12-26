import type { CaseStudy, Result } from "@/lib/career";
import styles from "./panels.module.css";

type Props = {
  study: CaseStudy;
  results?: Result[];
  /** The heading level of the title: 3 in a panel. */
  level?: 3 | 4;
  children?: React.ReactNode;
};

/** A case study in full. The panels and the plain page both use this. */
export function CaseStudyText({ study, results, level = 3, children }: Props) {
  const Title = `h${level}` as "h3" | "h4";
  const Part = `h${level + 1}` as "h4" | "h5";
  return (
    <article className={styles.study}>
      <Title>{study.title}</Title>
      <p className={styles.lead}>{study.description}</p>
      {results && (
        <dl className={styles.results}>
          {results.map(({ figure, label }) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{figure}</dd>
            </div>
          ))}
        </dl>
      )}
      {children}
      <Part>The challenge</Part>
      <p>{study.challenge}</p>
      <Part>My contribution</Part>
      <p>{study.contribution}</p>
      <ol className={styles.steps} aria-label="How the work flows">
        {study.diagram.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
      <Part>A tradeoff I think about</Part>
      <p>{study.tradeoff}</p>
      <Part>{study.lesson}</Part>
      <p>{study.takeaway}</p>
      <p className={styles.note}>
        Tools: {study.tags.join(", ")}. This is a summary of my experience. Employer source code and internal artifacts are not included.
      </p>
    </article>
  );
}
