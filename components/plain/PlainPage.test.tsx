import { render, screen, within } from "@testing-library/react";
import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CASE_STUDIES, STAGES } from "@/lib/career";
import { STOPS } from "@/lib/journey";
import { PlainPage } from "./PlainPage";

describe("the plain page", () => {
  it("has one title and an outline without gaps", () => {
    render(<PlainPage />);
    const levels = screen.getAllByRole("heading", { hidden: true }).map((heading) => Number(heading.tagName[1]));
    expect(levels.filter((level) => level === 1)).toHaveLength(1);
    expect(levels[0]).toBe(1);
    levels.forEach((level, i) => i > 0 && expect(level - levels[i - 1]).toBeLessThanOrEqual(1));
  });

  it("tells every stage in full, newest first, with every case study closed until asked for", () => {
    const { container } = render(<PlainPage />);
    expect(screen.getAllByRole("heading", { level: 3 }).slice(0, STAGES.length).map((heading) => heading.textContent)).toEqual(
      STAGES.map((stage) => stage.title),
    );
    for (const bullet of STAGES.flatMap((stage) => stage.bullets ?? [])) expect(screen.getByText(bullet.text)).toBeInTheDocument();
    const studies = [...container.querySelectorAll("details")];
    expect(studies).toHaveLength(Object.keys(CASE_STUDIES).length);
    expect(studies.some((study) => study.open)).toBe(false);
  });

  it("leads back to each place on the walk, with a picture that exists", () => {
    render(<PlainPage />);
    for (const stage of STAGES) {
      const link = screen.getByRole("link", { name: `See ${stage.title} on the walk` });
      expect(link.getAttribute("href")).toMatch(new RegExp(`/#${stage.place}$`));
      expect(Object.keys(STOPS)).toContain(stage.place);
      expect(existsSync(`public/journey/${stage.place}/small.webp`)).toBe(true);
      expect(within(link).getByRole("presentation", { hidden: true })).toHaveAttribute("alt", "");
    }
  });
});
