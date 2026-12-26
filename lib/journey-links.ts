import { STOPS, type PanelId, type StopId } from "./journey";

/** Where an address leads: a stop on the walk, perhaps with something open there, or another page. */
export type Destination = { stop: StopId; panel?: PanelId } | { page: "/experience/" };

/** Addresses from before the walk. People and search engines still have them. */
const OLD: Record<string, Destination> = {
  overview: { stop: "start" },
  work: { stop: "lookout" },
  projects: { stop: "lookout" },
  "infrastructure-story": { stop: "lookout" },
  "observability-lab": { stop: "lookout", panel: "signal-lab" },
  "model-lab": { stop: "machine-city", panel: "model-lab" },
  skills: { stop: "machine-city", panel: "toolkit" },
  experience: { page: "/experience/" },
};

export function destinationOf(hash: string): Destination | null {
  let id = hash.replace(/^#/, "");
  try {
    id = decodeURIComponent(id);
  } catch {
    return null;
  }
  if (Object.hasOwn(STOPS, id)) return { stop: id as StopId };
  return Object.hasOwn(OLD, id) ? OLD[id] : null;
}

/** Every old name for a stop, so the browser can find it by itself, even before any script runs. */
export function oldNamesOf(stop: StopId): string[] {
  return Object.keys(OLD).filter((id) => {
    const destination = OLD[id];
    return "stop" in destination && destination.stop === stop;
  });
}
