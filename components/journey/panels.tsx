"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";
import { CASE_STUDIES, CERTIFICATIONS, EDUCATION, RESULTS, TOOLKIT, TOOLKIT_LINE, VERISK_SERVICES } from "@/lib/career";
import type { PanelId } from "@/lib/journey";
import { CaseStudyText } from "./CaseStudyText";
import { Computer } from "./Computer";
import styles from "./panels.module.css";

const loading = () => <p className={styles.lead}>Setting up the lab…</p>;
const ObservabilityLab = dynamic(() => import("@/components/infrastructure/ObservabilityLab"), { ssr: false, loading });
const ModelLab = dynamic(() => import("@/components/infrastructure/ModelLab"), { ssr: false, loading });

export const PANELS: Record<PanelId, { title: string; wide?: boolean }> = {
  terminal: { title: "Terminal" },
  "nokia-work": { title: "My work at Nokia" },
  nokia: { title: "Nokia, front haul" },
  notebook: { title: "Notebook" },
  "verisk-work": { title: "My work at Verisk" },
  verisk: { title: "Verisk, to the cloud" },
  "moodys-work": { title: "My work at Moody’s" },
  observability: { title: "Moody’s, on call" },
  "signal-lab": { title: "Signal lab", wide: true },
  search: { title: "Moody’s, search" },
  "google-role": { title: "My role at Google" },
  "model-lab": { title: "Hardware: the model lab", wide: true },
  toolkit: { title: "Repair Lab 7: the toolkit" },
  certifications: { title: "Night Shift: certifications" },
};

type ContentProps = { id: PanelId; animated: boolean; onOpen: (panel: PanelId) => void };

export function PanelContent({ id, animated, onOpen }: ContentProps) {
  switch (id) {
    case "terminal":
      return <Terminal animated={animated} />;
    case "nokia-work":
      return <Computer place="first-signal" age="field" animated={animated} onOpen={onOpen} />;
    case "verisk-work":
      return <Computer place="cargo" age="dock" animated={animated} onOpen={onOpen} />;
    case "moodys-work":
      return <Computer place="lookout" age="laptop" animated={animated} onOpen={onOpen} />;
    case "google-role":
      return <Computer place="machine-city" age="glass" animated={animated} onOpen={onOpen} />;
    case "nokia":
      return <CaseStudyText study={CASE_STUDIES.nokia} results={RESULTS.nokia} />;
    case "notebook":
      return <Notebook />;
    case "verisk":
      return (
        <CaseStudyText study={CASE_STUDIES.verisk}>
          <ul className={styles.crates} aria-label="AWS services used">
            {VERISK_SERVICES.map(({ name, job }) => (
              <li key={name}>
                <strong>{name}</strong>
                <span>{job}</span>
              </li>
            ))}
          </ul>
        </CaseStudyText>
      );
    case "observability":
      return <CaseStudyText study={CASE_STUDIES.observability} />;
    case "search":
      return <CaseStudyText study={CASE_STUDIES.search} results={RESULTS.search} />;
    case "signal-lab":
      return <ObservabilityLab embedded motionEnabled={animated} />;
    case "model-lab":
      return <ModelLab embedded motionEnabled={animated} />;
    case "toolkit":
      return <Toolkit />;
    case "certifications":
      return <Certifications />;
  }
}

const [MASTERS, BACHELORS] = EDUCATION;
const years = (text: string) => text.replace("–", " to ");
const DEGREE = [
  { ask: "cat degree.txt", answer: [BACHELORS.degree, BACHELORS.school, years(BACHELORS.years)] },
  { ask: "cat next.txt", answer: ["Nokia, Bangalore", "Started September 2020"] },
];
const TYPED = DEGREE.flatMap(({ ask, answer }) => [`$ ${ask}`, ...answer, ""]).join("\n");

/** The terminal in the ruins types out the degree. The full text is there at once for screen readers. */
function Terminal({ animated }: { animated: boolean }) {
  const [count, setCount] = useState(animated ? 0 : TYPED.length);
  const shown = animated ? count : TYPED.length;

  useEffect(() => {
    if (!animated) return;
    const timer = window.setInterval(() => {
      setCount((now) => {
        if (now >= TYPED.length) window.clearInterval(timer);
        return Math.min(TYPED.length, now + 1);
      });
    }, 24);
    return () => window.clearInterval(timer);
  }, [animated]);

  return (
    <div className={styles.terminal}>
      <dl className={styles.srOnly}>
        <dt>Degree</dt>
        <dd>{DEGREE[0].answer.join(", ")}</dd>
        <dt>Next</dt>
        <dd>{DEGREE[1].answer.join(", ")}</dd>
      </dl>
      <pre aria-hidden="true">
        {TYPED.slice(0, shown)}
        <span className={styles.cursor} />
      </pre>
    </div>
  );
}

/** Only what is certain is written here. The real courses go on the empty lines when Nikhil picks them. */
function Notebook() {
  return (
    <div className={styles.notebook}>
      <h3>{MASTERS.degree}</h3>
      <p>{MASTERS.school}</p>
      <p>{MASTERS.place}</p>
      <p>{years(MASTERS.years)}</p>
      <p className={styles.gap}>Next stop: Boston, September 2023.</p>
    </div>
  );
}

function Toolkit() {
  return (
    <div className={styles.toolkit}>
      <p className={styles.lead}>{TOOLKIT_LINE}</p>
      {TOOLKIT.map(({ label, items }) => (
        <section key={label}>
          <h3>{label}</h3>
          <ul>
            {items.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

function Certifications() {
  return (
    <ul className={styles.certifications}>
      {CERTIFICATIONS.map(({ short, name, href }) => (
        <li key={short}>
          <a href={href} target="_blank" rel="noreferrer">
            <strong>{short}</strong>
            <span>{name}</span>
            <span className={styles.check}>Check it on Credly</span>
          </a>
        </li>
      ))}
    </ul>
  );
}
