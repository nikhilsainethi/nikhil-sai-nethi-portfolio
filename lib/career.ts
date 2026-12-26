/** Nikhil's career as data. The walk, the plain page and the older pages all read from here. */

export type CaseStudy = {
  category: string;
  company: string;
  title: string;
  description: string;
  tags: string[];
  diagram: [string, string, string];
  challenge: string;
  contribution: string;
  tradeoff: string;
  lesson: string;
  takeaway: string;
};

export const CURRENT_ROLE = {
  title: "Software Engineer, AI Infrastructure",
  company: "Google",
  team: "On the Unified Hardware Modeling team, for data center infrastructure.",
};

export const CASE_STUDIES = {
  nokia: {
    category: "Systems & networking",
    company: "Nokia",
    title: "Where software meets the wire.",
    description:
      "Hardware-facing APIs, network diagnostics, and subsystem integration on a Front Haul Gateway platform.",
    tags: ["Broadcom C APIs", "Python", "Layer 2/3"],
    diagram: ["C APIs", "Python tooling", "Subsystem tests"],
    challenge:
      "Working across the hardware/software boundary means failures can surface in interfaces, packet paths, or the environment around them.",
    contribution:
      "Built Python wrappers across hundreds of Broadcom C APIs and CPRI communication paths. Debugged Layer 2/3 issues with packet analysis, tcpdump, MTR, and kernel logs, and used Docker and Kubernetes for subsystem integration testing.",
    tradeoff:
      "Model only the detail a consumer needs; additional fidelity also adds maintenance and validation cost.",
    lesson: "From hardware symptoms to useful evidence",
    takeaway:
      "Component identity, interfaces, and relationships make a complex system easier to inspect. This experience is the hardware-facing foundation I bring to platform work.",
  },
  observability: {
    category: "Observability & production reliability",
    company: "Moody’s",
    title: "From signals to a response.",
    description:
      "Built SLI/SLO dashboards, alert rules, structured logs, and distributed traces. Supported production on-call for Linux services and Amazon EKS.",
    tags: ["OpenTelemetry", "Prometheus / Grafana", "Datadog", "Amazon EKS"],
    diagram: ["Instrument & observe", "Diagnose & respond", "Runbooks & learning"],
    challenge:
      "Keeping production services understandable requires signals that connect a symptom to the system behind it.",
    contribution:
      "Supported production on-call, incident response, root-cause analysis, runbooks, and blameless postmortems. Built SLI/SLO dashboards, alert rules, structured logs, and distributed traces with Prometheus, Grafana, Datadog, and OpenTelemetry.",
    tradeoff:
      "More telemetry is not always more clarity. Signals need a clear owner and an actionable path from detection to diagnosis.",
    lesson: "What I bring to observability infrastructure",
    takeaway:
      "A service needs both a clear contract and a way to understand when that contract is not being met. Operational feedback belongs in the engineering loop.",
  },
  search: {
    category: "Developer experience",
    company: "Moody’s",
    title: "Make troubleshooting knowledge accessible.",
    description:
      "Internal retrieval and LLM observability workflows for grounded triage steps, incident summaries, and engineering documentation.",
    tags: ["pgvector", "Hybrid retrieval", "LangChain"],
    diagram: ["Engineering question", "Retrieve + rerank", "Grounded answer"],
    challenge:
      "Keyword search struggles with technical context and terminology spread across engineering documentation.",
    contribution:
      "Built an internal RAG search engine over Confluence using pgvector, hybrid retrieval, HyDE, reciprocal rank fusion, and reranking. Added LLM observability and troubleshooting workflows with LangChain, LangSmith, and OpenTelemetry.",
    tradeoff:
      "Retrieval quality, latency, and traceability need to be considered together when a tool sits inside an engineering workflow.",
    lesson: "The connection to model consumers",
    takeaway:
      "Useful infrastructure meets people where they work. Clear tools, inspectable results, and feedback from consumers shape the platform around real use cases.",
  },
  verisk: {
    category: "Cloud workflows",
    company: "Verisk",
    title: "Move the system. Keep the confidence.",
    description: "Cloud migration workflows backed by unit and integration testing.",
    tags: ["AWS", "C#", "Step Functions"],
    diagram: ["Legacy application", "Cloud workflow", "Integration tests"],
    challenge:
      "Migrating an application changes its environment and dependencies. Confidence depends on testing the connections as well as the individual pieces.",
    contribution:
      "Contributed to a legacy application migration using S3, Lambda, CloudWatch, DynamoDB, SQS, Step Functions, and Redshift with C#. Added unit and integration tests while working with cross-functional teams to strengthen migration workflows.",
    tradeoff:
      "Managed services reduce operational work but introduce boundaries that need explicit failure handling and integration tests.",
    lesson: "The connection to a modeling ecosystem",
    takeaway:
      "A platform is a network of contracts. Testing how its components work together helps consumers depend on the system as it evolves.",
  },
} satisfies Record<string, CaseStudy>;

export type CaseStudyId = keyof typeof CASE_STUDIES;

export type Result = { figure: string; label: string };

/** Figures from the résumé. */
export const RESULTS: Partial<Record<CaseStudyId, Result[]>> = {
  nokia: [
    { figure: "150+", label: "Layer 2 and 3 network bugs resolved" },
    { figure: "18", label: "subsystems tested on Kubernetes" },
    { figure: "500+", label: "automated unit and regression tests" },
  ],
  search: [{ figure: "~45%", label: "lower query latency after optimization" }],
};

export const VERISK_SERVICES = [
  { name: "S3", job: "Object storage" },
  { name: "Lambda", job: "Functions" },
  { name: "DynamoDB", job: "Key-value database" },
  { name: "SQS", job: "Message queue" },
  { name: "Step Functions", job: "Workflows" },
  { name: "Redshift", job: "Data warehouse" },
];

export type Job = {
  company: string;
  role: string;
  /** For people. */
  when: string;
  description: string;
  current?: boolean;
};

export const HISTORY: Job[] = [
  {
    company: "Google",
    role: CURRENT_ROLE.title,
    when: "Sep 2026 — present",
    description: CURRENT_ROLE.team,
    current: true,
  },
  {
    company: "Moody’s Corporation",
    role: "Software Engineer",
    when: "Aug 2024 — 2026",
    description:
      "SLI/SLO dashboards, distributed tracing, structured logs, alerting, and production incident response on Linux and Amazon EKS.",
  },
  {
    company: "Verisk Analytics",
    role: "Software Development Co-op",
    when: "Sep — Dec 2023",
    description: "AWS migration workflows, C#, and unit and integration testing.",
  },
  {
    company: "Nokia",
    role: "Software Engineer",
    when: "Sep 2020 — Dec 2021",
    description: "Hardware-facing APIs, Layer 2/3 diagnostics, and subsystem integration.",
  },
];

export const EDUCATION = [
  { degree: "MS, Computer Science", school: "California State University, East Bay", place: "Hayward, California", years: "2022–2023" },
  { degree: "B.Tech", school: "Vellore Institute of Technology", place: "Vellore, India", years: "2016–2021" },
];

/** One line of the résumé, in its own words, and what it is about. */
export type Bullet = { topic: string; text: string };

/** Every stage in full, newest first. */
export type Stage = {
  /** The place on the walk that shows this stage. */
  place: string;
  title: string;
  role: string;
  where?: string;
  when: string;
  text?: string;
  bullets?: Bullet[];
  studies?: CaseStudyId[];
};

export const STAGES: Stage[] = [
  {
    place: "machine-city",
    title: "Google",
    role: CURRENT_ROLE.title,
    when: "Since September 2026",
    text: CURRENT_ROLE.team,
  },
  {
    place: "lookout",
    title: "Moody’s Corporation",
    role: "Software Engineer",
    where: "Charlotte, North Carolina",
    when: "August 2024 to 2026",
    bullets: [
      {
        topic: "On call",
        text: "Supported on-call for production services on Linux and Amazon EKS, handling incident response, root-cause analysis, and follow-through via structured runbooks and blameless postmortems.",
      },
      {
        topic: "Resilience",
        text: "Improved service resilience by implementing timeouts, retries with exponential backoff, circuit breakers, idempotency, and rate limiting to harden systems against downstream failures and traffic spikes.",
      },
      {
        topic: "Observability",
        text: "Built observability using Prometheus, Grafana, Datadog, and OpenTelemetry, including SLI/SLO dashboards, alert rules, structured JSON logs, correlation IDs, and distributed tracing for faster diagnosis of latency and error regressions.",
      },
      {
        topic: "Safer releases",
        text: "Automated release safety and operational workflows using Python, Bash, Jenkins, and Git, including pre-deploy validation, smoke tests, canary checks, rollback automation, and configuration drift detection.",
      },
      {
        topic: "Network troubleshooting",
        text: "Troubleshot DNS, TLS, HTTP routing, L4/L7 load balancers, and firewall path issues using curl, dig, traceroute, tcpdump, and Wireshark.",
      },
      {
        topic: "Search over Confluence",
        text: "Designed and shipped an internal RAG search engine over Confluence using PostgreSQL/pgvector, hybrid BM25 + dense vector retrieval, HyDE, reciprocal rank fusion (RRF), and a cross-encoder reranker, reducing query latency by ~45% after optimization.",
      },
      {
        topic: "LLM troubleshooting workflows",
        text: "Built LangChain/LangGraph troubleshooting workflows and LLM observability with LangSmith + OpenTelemetry to generate grounded triage steps and Jira-ready incident summaries from runbooks and postmortems.",
      },
      {
        topic: "On-call assistant",
        text: "Built a domain-specific RAG assistant over runbooks, postmortems, and tickets using LangChain and Jinja to standardize prompts, citations, and remediation outputs for on-call use.",
      },
    ],
    studies: ["observability", "search"],
  },
  {
    place: "cargo",
    title: "Verisk Analytics",
    role: "Software Development Co-op",
    where: "Boston, Massachusetts",
    when: "September to December 2023",
    bullets: [
      {
        topic: "Migration to AWS",
        text: "Contributed to migration of a legacy application to AWS using S3, Lambda, CloudWatch, DynamoDB, SQS, Step Functions, and Redshift with C#.",
      },
      {
        topic: "Tests and teamwork",
        text: "Wrote unit and integration tests and partnered with cross-functional teams to improve cloud migration workflows.",
      },
    ],
    studies: ["verisk"],
  },
  {
    place: "across-the-ocean",
    title: "California State University, East Bay",
    role: "MS, Computer Science",
    where: "Hayward, California",
    when: "2022 to 2023",
  },
  {
    place: "first-signal",
    title: "Nokia",
    role: "Software Engineer",
    where: "Bangalore, India",
    when: "September 2020 to December 2021",
    bullets: [
      {
        topic: "Hardware APIs",
        text: "Built Python wrappers to manage communication channels, interfacing with 300+ Broadcom C APIs and CPRI ports on Nokia’s Front Haul Gateway platform.",
      },
      {
        topic: "Network bugs",
        text: "Debugged and resolved 150+ Layer 2/3 networking bugs using packet analysis, tcpdump, MTR, kernel logs, and network statistics across telecom infrastructure.",
      },
      {
        topic: "Test environments",
        text: "Deployed Docker-based test environments on FHGW hardware and managed Kubernetes pods across 18 subsystems for integration and regression testing.",
      },
      {
        topic: "Automated tests",
        text: "Automated testing and deployment workflows using Pytest, Robot Framework, Jenkins, Docker, Kubernetes, and Ansible, including 500+ unit/regression tests and upgrade/downgrade validation.",
      },
      {
        topic: "Defect tracking",
        text: "Documented and tracked 100+ defects in Jira, improving debugging handoffs and release readiness across telecom subsystems.",
      },
    ],
    studies: ["nokia"],
  },
  {
    place: "forest",
    title: "Vellore Institute of Technology",
    role: "B.Tech",
    where: "Vellore, India",
    when: "2016 to 2021",
  },
];

export const TOOLKIT = [
  { label: "Platform foundations", items: ["Linux", "Kubernetes", "AWS / EKS", "Docker", "Terraform"] },
  {
    label: "Observability & monitoring",
    items: ["OpenTelemetry", "Prometheus", "Grafana", "Datadog", "SLI / SLO dashboards", "Incident response"],
  },
  { label: "Software & data", items: ["Python", "TypeScript", "Java", "Bash / SQL", "PostgreSQL", "Kafka / Redis"] },
];

export const TOOLKIT_LINE = "Tools are useful. Understanding how they fit together matters more.";

export const CERTIFICATIONS = [
  { short: "CKA", name: "Certified Kubernetes Administrator", when: "June 2024", href: "https://www.credly.com/badges/55e7e691-b5df-4be7-87f4-da042a70b5b2" },
  { short: "AWS", name: "Developer – Associate", when: "March 2024", href: "https://www.credly.com/badges/2ef43aed-5ff7-46da-acb9-bab22d26b784" },
  { short: "CCNA", name: "Cisco Certified Network Associate", when: "December 2025", href: "https://www.credly.com/badges/5d44ead0-d834-459c-9431-4c8546c665c8" },
];

export const PROFILE =
  "I like turning a confusing production symptom into something an engineer can investigate. Good instrumentation, useful alerts, and clear runbooks make complex systems easier to operate.";

export const CONTACT = {
  email: "nikhilsainethi@gmail.com",
  github: "https://github.com/nikhilsainethi",
  linkedin: "https://www.linkedin.com/in/nikhilsai/",
};
