"use client";

import Image from "next/image";
import { useState } from "react";
import { AnimatePresence, motion, useMotionValue } from "framer-motion";
import {
  CASE_STUDIES,
  CERTIFICATIONS,
  CONTACT,
  EDUCATION,
  HISTORY,
  PROFILE,
  TOOLKIT,
  TOOLKIT_LINE,
} from "@/lib/career";
import { heroPortraitPath, resumePath } from "@/lib/site";
import { useInfrastructureMotion } from "./InfrastructureShell";
import { CinematicHero } from "./CinematicHero";
import { ModelLab } from "./ModelLab";
import ObservabilityStory from "./ObservabilityStory";
import { HeroProgressProvider, WorldCanvas } from "./WorldCanvas";
import { ObservabilityLab } from "./ObservabilityLab";

export { CinematicHero as HeroSection } from "./CinematicHero";

const projects = [
  { id: "01", ...CASE_STUDIES.nokia },
  { id: "02", ...CASE_STUDIES.observability },
  { id: "03", ...CASE_STUDIES.search },
  { id: "04", ...CASE_STUDIES.verisk },
];

function CaseStudyBody({ project: p }: { project: (typeof projects)[number] }) {
  return (
    <>
      <div className="infra-case-diagram" aria-label="Conceptual workflow">
        {p.diagram.map((d, i) => (
          <span key={d}>
            <span>{d}</span>
            {i < 2 && <b aria-hidden="true">→</b>}
          </span>
        ))}
      </div>
      <div className="infra-case-columns">
        <div>
          <span className="infra-eyebrow">THE CHALLENGE</span>
          <p>{p.challenge}</p>
          <span className="infra-eyebrow">A TRADEOFF I THINK ABOUT</span>
          <p>{p.tradeoff}</p>
        </div>
        <div>
          <span className="infra-eyebrow">MY CONTRIBUTION</span>
          <p>{p.contribution}</p>
        </div>
      </div>
      <div className="infra-case-takeaway">
        <span>↳</span>
        <div>
          <h4>{p.lesson}</h4>
          <p>{p.takeaway}</p>
        </div>
      </div>
      <p className="infra-case-note">
        Experience summary · Employer source code and internal artifacts are not
        included.
      </p>
    </>
  );
}

export function WorkSection() {
  const [open, setOpen] = useState<string | null>("02");
  const enabled = useInfrastructureMotion();
  return (
    <section className="infra-work infra-section infra-wrap" id="work">
      <div className="infra-section-heading">
        <div>
          <p className="infra-eyebrow">02 / SELECTED ENGINEERING EXPERIENCE</p>
          <h2>
            Built from experience.
            <br />
            <span className="infra-muted">Applied every day.</span>
          </h2>
        </div>
        <p>
          Production observability at Moody’s. Hardware-facing diagnosis at
          Nokia. Cloud workflows at Verisk. The foundation for the work I do now.
        </p>
      </div>
      <div className="infra-work-list">
        {[projects[1], projects[0], projects[2], projects[3]].map(
          (p, index) => (
            <motion.article
              layout={enabled}
              key={p.id}
              data-world-anchor={`project-${index}`}
              className={`infra-project ${open === p.id ? "is-expanded" : ""}`}
            >
              <button
                className="infra-project-trigger"
                aria-expanded={open === p.id}
                aria-controls={`case-${p.id}`}
                onClick={() => setOpen(open === p.id ? null : p.id)}
              >
                <span className="infra-project-index">/0{index + 1}</span>
                <div className="infra-project-summary">
                  <span className="infra-eyebrow">
                    {p.category.toUpperCase()} <span>· {p.company.toUpperCase()}</span>
                  </span>
                  <h3>{p.title}</h3>
                  <p>{p.description}</p>
                  <div className="infra-tags">
                    {p.tags.map((t) => (
                      <span key={t}>{t}</span>
                    ))}
                  </div>
                </div>
                <span className="infra-project-open" aria-hidden="true">
                  {open === p.id ? "−" : "+"}
                </span>
                <span className="sr-only">
                  {open === p.id ? "Close" : "Read"} case study
                </span>
              </button>
              <AnimatePresence initial={false}>
                {open === p.id && (
                  <motion.div
                    id={`case-${p.id}`}
                    initial={{
                      height: enabled ? 0 : "auto",
                      opacity: enabled ? 0 : 1,
                    }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="infra-case-content"
                  >
                    <CaseStudyBody project={p} />
                  </motion.div>
                )}
              </AnimatePresence>
              {p.id !== "02" && (
                <noscript>
                  <div className="infra-case-content">
                    <CaseStudyBody project={p} />
                  </div>
                </noscript>
              )}
            </motion.article>
          ),
        )}
      </div>
    </section>
  );
}

export function AboutSection() {
  return (
    <section
      className="infra-about infra-section infra-wrap"
      id="about"
      data-world-anchor="about"
    >
      <div className="infra-section-heading">
        <div>
          <p className="infra-eyebrow">04 / THE ENGINEER BEHIND THE SYSTEMS</p>
          <h2>
            Curious by nature.
            <br />
            <span className="infra-muted">Reliable by design.</span>
          </h2>
        </div>
      </div>
      <div className="infra-about-grid">
        <div className="infra-profile">
          <div className="infra-portrait">
            <Image
              src={heroPortraitPath}
              alt="Nikhil Sai Nethi"
              width={580}
              height={700}
              sizes="(max-width: 760px) 90vw, 30vw"
            />
            <span className="infra-photo-corner top-left" />
            <span className="infra-photo-corner bottom-right" />
            <div>
              <span>NIKHIL SAI NETHI</span>
              <small>SOFTWARE × INFRASTRUCTURE</small>
            </div>
          </div>
          <p>
            {PROFILE}
          </p>
          <a
            className="infra-text-link"
            href={resumePath}
            target="_blank"
            rel="noreferrer"
          >
            Read my résumé <span>↗</span>
          </a>
        </div>
        <div className="infra-timeline" id="experience">
          {HISTORY.map((h, i) => (
            <article
              key={h.company}
              className={h.current ? "is-current" : ""}
            >
              <div className="infra-timeline-track">
                <span>{h.current ? "●" : `0${i}`}</span>
              </div>
              <div>
                <span className="infra-eyebrow">{h.when.toUpperCase()}</span>
                <h3>{h.company}</h3>
                <h4>{h.role}</h4>
                <p>{h.description}</p>
              </div>
            </article>
          ))}
          <div className="infra-education">
            <span className="infra-eyebrow">EDUCATION</span>
            {EDUCATION.map((e) => (
              <p key={e.degree}>
                <strong>{e.degree}</strong>
                <br />
                {e.school} · {e.years}
              </p>
            ))}
          </div>
        </div>
      </div>
      <CapabilitiesSection />
    </section>
  );
}

export function CapabilitiesSection() {
  return (
    <div className="infra-capabilities" id="skills">
      <div className="infra-capability-heading">
        <span className="infra-eyebrow">THE TOOLKIT</span>
        <span>
          {TOOLKIT_LINE}
        </span>
      </div>
      <div className="infra-capability-grid">
        {TOOLKIT.map((c, i) => (
          <div key={c.label}>
            <span className="infra-capability-icon" aria-hidden="true">
              {["⌘", "⌁", "⟨/⟩"][i]}
            </span>
            <h3>{c.label}</h3>
            <p>{c.items.join(" · ")}</p>
          </div>
        ))}
      </div>
      <div className="infra-credentials">
        <span className="infra-eyebrow">CREDENTIALS</span>
        {CERTIFICATIONS.map((c) => (
          <a key={c.short} href={c.href} target="_blank" rel="noreferrer">
            <strong>{c.short}</strong>
            <span>{c.name}</span>↗
          </a>
        ))}
      </div>
    </div>
  );
}

export function ContactSection() {
  return (
    <section
      className="infra-contact infra-section"
      id="contact"
      data-world-anchor="contact"
    >
      <div className="infra-wrap">
        <div className="infra-contact-top">
          <p className="infra-eyebrow">05 / LET’S CONNECT</p>
          <span className="infra-mono">
            GOOD SYSTEMS START WITH A CONVERSATION.
          </span>
        </div>
        <div className="infra-contact-main">
          <h2>
            Let’s build
            <br />
            something <em>solid.</em>
          </h2>
          <a
            href={`mailto:${CONTACT.email}`}
            className="infra-contact-arrow"
            aria-label="Email Nikhil Sai Nethi"
          >
            ↗
          </a>
        </div>
        <div className="infra-contact-bottom">
          <a href={`mailto:${CONTACT.email}`}>
            {CONTACT.email} <span>↗</span>
          </a>
          <div>
            <a
              href={CONTACT.github}
              target="_blank"
              rel="noreferrer"
            >
              GitHub ↗
            </a>
            <a
              href={CONTACT.linkedin}
              target="_blank"
              rel="noreferrer"
            >
              LinkedIn ↗
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}

/**
 * A stretch of page with nothing in front of the 3D world, so the camera's
 * move between two places can be seen. Only laid out when the world is shown.
 */
function Interlude({
  anchor,
  title,
  line,
}: {
  anchor: string;
  title: string;
  line: string;
}) {
  return (
    <div
      className={`world-interlude world-interlude-${anchor}`}
      data-world-anchor={`interlude-${anchor}`}
      aria-hidden="true"
    >
      <p>
        <strong>{title}</strong>
        <span>{line}</span>
      </p>
    </div>
  );
}

export function InfrastructurePortfolio() {
  const enabled = useInfrastructureMotion();
  const heroProgress = useMotionValue(0.28);
  return (
    <main id="main">
      <HeroProgressProvider value={heroProgress}>
        <WorldCanvas progress={heroProgress} motionEnabled={enabled} />
        <CinematicHero />
      </HeroProgressProvider>
      <Interlude
        anchor="door"
        title="Through the doors."
        line="The aisle is the surface. The signal goes deeper."
      />
      <ObservabilityStory />
      <Interlude
        anchor="core"
        title="The core."
        line="Sixteen tiers of machines, and one path for everything they report."
      />
      <WorkSection />
      <Interlude
        anchor="ring"
        title="Top of the core."
        line="Everything below is talking. The next part is listening."
      />
      <ObservabilityLab />
      <Interlude
        anchor="roof"
        title="Above the machine."
        line="Where the signal leaves the building."
      />
      <AboutSection />
      <div className="infra-wrap infra-foundation-wrap">
        <details className="infra-foundation">
          <summary>
            <span className="infra-eyebrow">UNDER THE HOOD</span>
            <strong>Explore the hardware-model foundation</strong>
            <span className="infra-muted">
              A separate playground for entities, relationships, validation, and
              revisions.
            </span>
            <b aria-hidden="true">＋</b>
          </summary>
          <div className="infra-foundation-content">
            <ModelLab motionEnabled={enabled} />
          </div>
        </details>
      </div>
      <ContactSection />
    </main>
  );
}

export function StandaloneSection({
  section,
}: {
  section: "work" | "about" | "skills" | "contact";
}) {
  return (
    <main id="main" className="infra-standalone">
      {section !== "skills" && (
        <h1 className="sr-only">
          {section === "work"
            ? "Selected engineering work"
            : section === "about"
              ? "About Nikhil Sai Nethi"
              : "Contact Nikhil Sai Nethi"}
        </h1>
      )}
      {section === "work" ? (
        <WorkSection />
      ) : section === "about" ? (
        <AboutSection />
      ) : section === "skills" ? (
        <section className="infra-section infra-wrap">
          <h1>Platform capabilities</h1>
          <CapabilitiesSection />
        </section>
      ) : (
        <ContactSection />
      )}
    </main>
  );
}
