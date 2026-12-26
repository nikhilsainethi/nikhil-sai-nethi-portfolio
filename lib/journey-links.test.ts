import { describe, expect, it } from "vitest";
import { STOPS, type StopId } from "./journey";
import { destinationOf, oldNamesOf } from "./journey-links";

describe("addresses", () => {
  it("leads every place's own address to that place", () => {
    for (const stop of Object.keys(STOPS)) expect(destinationOf(`#${stop}`)).toEqual({ stop });
    expect(Object.keys(STOPS)).toEqual([
      "start", "forest", "first-signal", "across-the-ocean", "cargo", "lookout", "machine-city", "about", "contact",
    ]);
  });

  it("keeps every address of the old page working", () => {
    expect(destinationOf("#overview")).toEqual({ stop: "start" });
    for (const old of ["work", "projects", "infrastructure-story"]) expect(destinationOf(`#${old}`)).toEqual({ stop: "lookout" });
    expect(destinationOf("#observability-lab")).toEqual({ stop: "lookout", panel: "signal-lab" });
    expect(destinationOf("#model-lab")).toEqual({ stop: "machine-city", panel: "model-lab" });
    expect(destinationOf("#skills")).toEqual({ stop: "machine-city", panel: "toolkit" });
    expect(destinationOf("#experience")).toEqual({ page: "/experience/" });
  });

  it("ignores anything else, including names every object has", () => {
    for (const hash of ["", "#", "#nowhere", "#constructor", "#toString", "#%E0%A4%A", "#main"]) expect(destinationOf(hash)).toBeNull();
  });

  it("knows the old names of a stop", () => {
    expect(oldNamesOf("lookout")).toEqual(["work", "projects", "infrastructure-story", "observability-lab"]);
    expect(Object.keys(STOPS).flatMap((stop) => oldNamesOf(stop as StopId))).toHaveLength(7);
  });
});
