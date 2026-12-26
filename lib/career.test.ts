import { describe, expect, it } from "vitest";
import * as career from "./career";
import { PLACES } from "./journey";
import { siteDescription, siteTitle } from "./site";

const everything = JSON.stringify([career, siteTitle, siteDescription]);

describe("the career text", () => {
  it("names the current role the way Nikhil wrote it, and nothing older or internal", () => {
    expect(career.CURRENT_ROLE.title).toBe("Software Engineer, AI Infrastructure");
    expect(career.CURRENT_ROLE.team).toContain("Unified Hardware Modeling team");
    expect(career.STAGES[0]).toMatchObject({ title: "Google", role: career.CURRENT_ROLE.title });
    expect(everything).not.toMatch(/Platform Infrastructure Engineer|UHM/i);
  });

  it("has one stage for each place on the walk, newest first", () => {
    expect(career.STAGES.map((stage) => stage.place)).toEqual(PLACES.map((place) => place.id).reverse());
  });

  it("only shows figures that the résumé's own bullets have", () => {
    const bullets = career.STAGES.flatMap((stage) => stage.bullets ?? []).map((bullet) => bullet.text).join(" ");
    const figures = Object.values(career.RESULTS).flatMap((results) => results?.map((result) => result.figure) ?? []);
    expect(figures).toEqual(["150+", "18", "500+", "~45%"]);
    for (const figure of figures) expect(bullets).toContain(figure);
  });

  it("puts each case study with one stage", () => {
    expect(career.STAGES.flatMap((stage) => stage.studies ?? []).sort()).toEqual(Object.keys(career.CASE_STUDIES).sort());
  });

  it("publishes no phone number", () => {
    expect(everything).not.toMatch(/\+?\d[\d\s().-]{8,}\d/);
  });
});
