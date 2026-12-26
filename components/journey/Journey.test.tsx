import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { SiteFrame } from "@/components/SiteFrame";
import { STAGES } from "@/lib/career";
import { LENGTH, ownFrames, positionOfFrame, SCENES, startOf, STEP, STOPS, wordsAt } from "@/lib/journey";
import { Journey } from "./Journey";
import { JourneyCanvas } from "./JourneyCanvas";

let pathname = "/";
vi.mock("next/navigation", () => ({ usePathname: () => pathname }));

const started = vi.fn();
const drawn = vi.fn();
vi.mock("./renderer", () => ({
  createRenderer: () => {
    started();
    return { resize: vi.fn(), explorer: vi.fn(), prepare: vi.fn(), draw: drawn, dispose: vi.fn() };
  },
}));

function setReducedMotion(reduced: boolean) {
  window.matchMedia = ((query: string) => ({
    matches: reduced && query.includes("reduce"),
    media: query,
    addEventListener: () => {},
    removeEventListener: () => {},
  })) as unknown as typeof window.matchMedia;
}

/** jsdom has no layout: give the page a height, and let scrolling move it. */
const SCREEN = 800;
function scrollable() {
  Object.defineProperty(document.querySelector("[data-walk]"), "offsetHeight", { value: (LENGTH + 1) * SCREEN, configurable: true });
  Object.defineProperty(document.querySelector("canvas"), "clientHeight", { value: SCREEN, configurable: true });
  Object.defineProperty(document.querySelector("canvas"), "clientWidth", { value: 1440, configurable: true });
  fireEvent(window, new Event("resize"));
}
function scrollToPosition(position: number) {
  Object.defineProperty(window, "scrollY", { value: position * SCREEN, configurable: true });
  fireEvent.scroll(window);
}
const words = (id: string) => Number(document.querySelector<HTMLElement>(`[data-words="${id}"]`)?.style.getPropertyValue("--shown"));

beforeEach(() => {
  pathname = "/";
  started.mockClear();
  drawn.mockClear();
  window.history.replaceState(null, "", "/");
  Object.defineProperty(window, "scrollY", { value: 0, configurable: true });
  setReducedMotion(false);
  document.documentElement.dataset.webgl = "no";
  vi.stubGlobal("ResizeObserver", class { observe() {} unobserve() {} disconnect() {} });
  vi.stubGlobal("fetch", vi.fn(() => new Promise(() => {})));
  HTMLDialogElement.prototype.showModal ??= function showModal(this: HTMLDialogElement) {
    this.open = true;
  };
  HTMLDialogElement.prototype.close ??= function close(this: HTMLDialogElement) {
    this.open = false;
  };
});
afterEach(() => {
  vi.unstubAllGlobals();
  delete document.documentElement.dataset.webgl;
});

describe("the first screen", () => {
  it("says who this is, what they do now, and how to leave", () => {
    render(<Journey />);
    const heading = screen.getByRole("heading", { level: 1 });
    expect(heading).toHaveTextContent("Nikhil Sai Nethi");
    expect(heading).toHaveTextContent("Software Engineer, AI Infrastructure at Google");
    expect(screen.getByRole("link", { name: "Skip the walk" })).toHaveAttribute("href", "/experience/");
    expect(within(screen.getByRole("banner")).getByRole("link", { name: "Résumé" })).toHaveAttribute("href", "/nikhil-sai-nethi-resume.pdf");
  });

  it("has every place in order, each with a described picture", () => {
    render(<Journey />);
    expect(screen.getAllByRole("heading").map((heading) => heading.textContent)).toEqual([
      expect.stringContaining("Nikhil"),
      "The old forest",
      "First signal",
      "Across the ocean",
      "Cargo to the cloud",
      "The lookout",
      "Machine city",
      "Curious by nature. Reliable by design.",
      "Let’s build something solid.",
    ]);
    expect(screen.getByAltText(/overgrown forest at dawn/)).toHaveAttribute("fetchpriority", "high");
    for (const scene of [/radio tower/, /airliner/, /Cranes lift/, /Smoky Mountains/, /neon shop signs/, /rings of servers/, /violet sky/]) {
      expect(screen.getByAltText(scene)).toHaveAttribute("loading", "lazy");
    }
    expect(screen.getByText(/On the Unified Hardware Modeling team, for data center infrastructure/)).toBeInTheDocument();
    expect(document.body.textContent).not.toMatch(/UHM|Platform Infrastructure/);
  });
});

describe("the terminal", () => {
  it("opens with the degree, holds the page still, and closes with Escape or Close", async () => {
    const user = userEvent.setup();
    const scrollTo = vi.fn();
    vi.stubGlobal("scrollTo", scrollTo);
    render(<Journey />);
    const button = screen.getByRole("button", { name: "Read the terminal" });
    act(() => button.focus());
    expect(scrollTo).toHaveBeenCalled(); // tabbing to it brings it into view
    for (const close of [
      () => user.click(screen.getByRole("button", { name: "Close" })),
      async () => void fireEvent(screen.getByRole("dialog"), new Event("cancel", { cancelable: true })), // what Escape sends
    ]) {
      act(() => button.focus());
      await user.keyboard("{Enter}");
      const dialog = screen.getByRole("dialog", { name: "Terminal" });
      expect(within(dialog).getByText("B.Tech, Vellore Institute of Technology, 2016 to 2021")).toBeInTheDocument();
      expect(document.documentElement.style.overflow).toBe("hidden");
      await close();
      await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
      expect(document.documentElement.style.overflow).toBe("");
    }
  });
});

describe("motion", () => {
  it("uses stills when it is paused, and the film when it is not", async () => {
    document.documentElement.dataset.webgl = "yes";
    const user = userEvent.setup();
    const { container } = render(<Journey />);
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    await waitFor(() => expect(started).toHaveBeenCalledTimes(1));
    const asked = vi.mocked(fetch).mock.calls.map(([url]) => String(url));
    expect(asked).toContain("/journey/forest/still-wide.webp"); // the picture on screen, not a second copy of it
    expect(asked).not.toContain("/journey/forest/wide/000.webp");
    const pause = screen.getByRole("button", { name: "Pause motion" });
    expect(pause).toHaveAttribute("aria-pressed", "false");
    await user.click(pause);
    expect(pause).toHaveAttribute("aria-pressed", "true");
    expect(container.querySelector("[data-walk]")).toHaveAttribute("data-mode", "stills");
  });

  it("never starts the film for someone who asked their system for less motion", async () => {
    document.documentElement.dataset.webgl = "yes";
    setReducedMotion(true);
    const { container } = render(<Journey />);
    await act(async () => {});
    expect(started).not.toHaveBeenCalled();
    expect(container.querySelector("[data-walk]")).toHaveAttribute("data-mode", "stills");
    expect(screen.getByRole("button", { name: "Motion is off" })).toBeDisabled();
  });

  it("stays on stills without WebGL 2, and still follows the scroll", async () => {
    const onShow = vi.fn();
    const onMode = vi.fn();
    const { container } = render(
      <div data-walk>
        <JourneyCanvas motionEnabled onShow={onShow} onMode={onMode} />
      </div>,
    );
    Object.defineProperty(container.querySelector("[data-walk]"), "offsetHeight", { value: (LENGTH + 1) * 800 });
    expect(onMode).toHaveBeenCalledWith("stills");
    expect(started).not.toHaveBeenCalled();
    Object.defineProperty(window, "scrollY", { value: 4 * 800, configurable: true });
    fireEvent.scroll(window);
    expect(onShow.mock.lastCall?.[0]).toMatchObject({ moment: { kind: "film", place: 1 }, ready: true });
    Object.defineProperty(window, "scrollY", { value: 0, configurable: true });
  });
});

describe("arriving at an address", () => {
  it("downloads the film of the place an address leads to, and no other", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    document.documentElement.dataset.webgl = "yes";
    Object.defineProperty(window, "scrollY", { value: STOPS.lookout * SCREEN, configurable: true });
    render(<Journey />);
    scrollable();
    scrollToPosition(STOPS.lookout);
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    const asked = () => vi.mocked(fetch).mock.calls.map(([url]) => String(url));
    await waitFor(() => expect(asked().length).toBeGreaterThan(0));
    for (const url of asked()) expect(url).toMatch(/\/journey\/(lookout\/(wide\/\d{3}|still-wide)|explorer\/wide-plain)\.webp$/);
  });
});

describe("the films", () => {
  /** A network and a decoder that answer at once, so the player really plays. */
  const online = () => {
    const open = new Set<string>();
    vi.stubGlobal("fetch", vi.fn(async (url: string) => ({ ok: true, blob: async () => ({ url }) })));
    vi.stubGlobal(
      "createImageBitmap",
      vi.fn(async ({ url }: { url: string }) => {
        const key = `${url}#${Math.random()}`;
        open.add(key);
        return { url, width: 1600, height: 900, close: () => open.delete(key) };
      }),
    );
    return open;
  };
  const placesAsked = () => new Set(vi.mocked(fetch).mock.calls.map(([url]) => /journey\/([a-z-]+)\//.exec(String(url))?.[1]).filter((place) => place !== "explorer"));

  it("load where you are, then the next place, and never keep more than three places in memory", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    document.documentElement.dataset.webgl = "yes";
    const open = online();
    const { container } = render(<Journey />);
    scrollable();
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    await waitFor(() => expect(container.querySelector("[data-walk]")).toHaveAttribute("data-mode", "film"));
    expect(placesAsked()).toEqual(new Set(["forest"])); // nothing more until someone scrolls
    scrollToPosition(STOPS.cargo);
    await waitFor(() => expect(placesAsked()).toEqual(new Set(["forest", "cargo", "lookout"])));
    expect(vi.mocked(fetch).mock.calls.filter(([url]) => String(url).includes("/cargo/"))).toHaveLength(97);
    await waitFor(() => expect(words("cargo")).toBe(1));
    for (const stop of ["lookout", "machine-city", "about", "contact", "first-signal"] as const) {
      scrollToPosition(STOPS[stop]);
      await waitFor(() => expect(words(stop)).toBe(1));
      await waitFor(() => expect(placesAsked()).toContain(SCENES.find(({ id }) => id === stop)!.film));
      const films = [...open].filter((key) => !key.includes("/explorer/"));
      const kept = new Set(films.map((key) => /journey\/([a-z-]+)\//.exec(key)?.[1]));
      expect(kept.size, [...kept].join()).toBeLessThanOrEqual(3);
      expect(films.length).toBeLessThanOrEqual(16 + 4 + 4);
    }
  });

  it("carry each place's buttons along with its picture", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    document.documentElement.dataset.webgl = "yes";
    online();
    render(<Journey />);
    scrollable();
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    await waitFor(() => expect(document.querySelector("[data-walk]")).toHaveAttribute("data-mode", "film"));
    const button = screen.getByRole("button", { name: "My work at Moody’s" });
    const seen = new Set<string>();
    for (const frame of [24, 48, 72]) {
      scrollToPosition(positionOfFrame(4, frame, "wide"));
      await waitFor(() => expect(button.style.pointerEvents).toBe("auto"));
      await waitFor(() => expect(seen.has(button.style.transform)).toBe(false));
      seen.add(button.style.transform);
    }
    expect(seen.size).toBe(3);
  });
});

describe("small scrolls", () => {
  it("always walk forwards on the way forwards, even when the walk has finished its step by itself", async () => {
    vi.stubGlobal("scrollTo", vi.fn(({ top }: { top: number }) => {
      Object.defineProperty(window, "scrollY", { value: top, configurable: true });
    }));
    document.documentElement.dataset.webgl = "yes";
    vi.stubGlobal("fetch", vi.fn(async (url: string) => ({ ok: true, blob: async () => ({ url }) })));
    vi.stubGlobal("createImageBitmap", vi.fn(async ({ url }: { url: string }) => ({ url, width: 1600, height: 900, close: () => {} })));
    render(<Journey />);
    scrollable();
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    await waitFor(() => expect(document.querySelector("[data-walk]")).toHaveAttribute("data-mode", "film"));
    scrollToPosition(STOPS["first-signal"]);
    const frame = () => Number(/-(\d+)$/.exec(drawn.mock.lastCall?.[0].here.first.key ?? "")?.[1]);
    await waitFor(() => expect(frame()).toBe(36));
    drawn.mockClear();
    for (let click = 0; click < 3; click += 1) {
      scrollToPosition(window.scrollY / SCREEN + 0.1);
      const before = frame() || 36;
      await waitFor(() => expect(frame()).toBeGreaterThanOrEqual(before + 11), { timeout: 2500 }); // it goes on to the next step
      await waitFor(() => expect(frame() % STEP).toBe(0), { timeout: 2500 });
    }
    const keys = drawn.mock.calls.map(([picture]) => Number(/-(\d+)$/.exec(picture.here.first.key)?.[1]));
    for (let i = 1; i < keys.length; i += 1) expect(keys[i], `drawing ${i}`).toBeGreaterThanOrEqual(keys[i - 1]);
  });
});

describe("between places", () => {
  it("both films play, on the same foot, with the explorer walking on, through the city's doors and up the lift too", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    document.documentElement.dataset.webgl = "yes";
    vi.stubGlobal("fetch", vi.fn(async (url: string) => ({ ok: true, blob: async () => ({ url }) })));
    vi.stubGlobal("createImageBitmap", vi.fn(async ({ url }: { url: string }) => ({ url, width: 1600, height: 900, close: () => {} })));
    render(<Journey />);
    scrollable();
    fireEvent.load(screen.getByAltText(/overgrown forest at dawn/));
    await waitFor(() => expect(document.querySelector("[data-walk]")).toHaveAttribute("data-mode", "film"));
    for (let place = 0; place < SCENES.length - 1; place += 1) {
      const frames = new Set<string>();
      for (const step of [6, 12, 18]) {
        scrollToPosition(positionOfFrame(place + 1, step, "wide"));
        await waitFor(() => {
          const { here, passage } = drawn.mock.lastCall![0];
          expect(passage?.place).toBe(place);
          expect(here.first.key).toBe(`${place}-wide-${72 + step}`);
          expect(passage.there.first.key).toBe(`${place + 1}-wide-${step}`);
        });
        frames.add(drawn.mock.lastCall![0].here.first.key);
      }
      expect(frames.size).toBe(3);
    }
    const cutouts = vi.mocked(fetch).mock.calls.flatMap(([url]) => /explorer\/(.+)\.webp/.exec(String(url))?.[1] ?? []);
    expect(cutouts).toEqual(["wide-phone", "wide-plain", "wide-open"]); // a phone in hand, then nothing, then further away
  }, 20_000);
});

describe("turning the phone", () => {
  it("stays at the same point in the walk", () => {
    const onShow = vi.fn();
    const scrollTo = vi.fn(({ top }: { top: number }) => {
      Object.defineProperty(window, "scrollY", { value: top, configurable: true });
    });
    vi.stubGlobal("scrollTo", scrollTo);
    const { container } = render(
      <div data-walk>
        <JourneyCanvas motionEnabled={false} onShow={onShow} onMode={vi.fn()} />
      </div>,
    );
    const turn = (screenHeight: number) => {
      Object.defineProperty(container.querySelector("[data-walk]"), "offsetHeight", { value: (LENGTH + 1) * screenHeight, configurable: true });
      fireEvent(window, new Event("resize"));
    };
    turn(800);
    Object.defineProperty(window, "scrollY", { value: 1.5 * 800, configurable: true });
    fireEvent.scroll(window);
    expect(onShow.mock.lastCall?.[0].position).toBeCloseTo(1.5);
    turn(400);
    expect(scrollTo).toHaveBeenLastCalledWith({ top: expect.closeTo(600), behavior: "instant" });
    expect(onShow.mock.lastCall?.[0].position).toBeCloseTo(1.5);
    Object.defineProperty(window, "scrollY", { value: 0, configurable: true });
  });
});

describe("the text", () => {
  it("is readable wherever the explorer can stop in a place, and leaves the passages alone", () => {
    for (const shape of ["wide", "tall"] as const) {
      SCENES.forEach((_, place) => {
        const [from, to] = ownFrames(place, shape);
        for (let frame = from; frame <= to; frame += STEP) {
          expect(Math.max(...Object.values(wordsAt(positionOfFrame(place, frame, shape), false))), `${place} ${shape} ${frame}`).toBeGreaterThan(0.99);
        }
        if (place < SCENES.length - 1) expect(Math.max(...Object.values(wordsAt(startOf("passage", place) + 0.5, false)))).toBe(0);
      });
    }
  });
});

describe("the frame around each page", () => {
  it("keeps the site's header and footer everywhere but on the walk and the plain page", () => {
    pathname = "/projects/";
    const { rerender } = render(<SiteFrame>page</SiteFrame>);
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("contentinfo")).toBeInTheDocument();
    for (const own of ["/", "/experience/", "/experience"]) {
      pathname = own;
      rerender(<SiteFrame>page</SiteFrame>);
      expect(screen.queryByRole("banner"), own).toBeNull();
      expect(screen.queryByRole("contentinfo"), own).toBeNull();
    }
    pathname = "/tech-stack/";
    rerender(<SiteFrame>page</SiteFrame>);
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("banner")).not.toHaveTextContent(/platform infrastructure/i);
  });
});

describe("what opens", () => {
  it("opens the right thing for every mark, ready to read", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    const user = userEvent.setup();
    render(<Journey />);
    for (const [label, title, text] of [
      ["My work at Nokia", "My work at Nokia", /Debugged and resolved 150\+/],
      ["Open the notebook", "Notebook", /California State University, East Bay/],
      ["My work at Verisk", "My work at Verisk", /Step Functions, and Redshift with C#/],
      ["My work at Moody’s", "My work at Moody’s", /EKS/],
      ["On-call case study", "Moody’s, on call", /blameless postmortems/],
      ["Search case study", "Moody’s, search", /~45%/],
      ["My role at Google", "My role at Google", /Unified Hardware Modeling team/],
      ["See the toolkit", "Repair Lab 7: the toolkit", /OpenTelemetry/],
      ["See certifications", "Night Shift: certifications", /Certified Kubernetes Administrator/],
    ] as const) {
      act(() => screen.getByRole("button", { name: label }).focus());
      await user.keyboard("{Enter}");
      const dialog = screen.getByRole("dialog", { name: title });
      expect(within(dialog).getAllByText(text).length, label).toBeGreaterThan(0);
      await user.click(within(dialog).getByRole("button", { name: "Close" }));
      await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    }
  });

  it("lights the smoke while the signal lab has a fault, and puts it out on recovery and on closing", async () => {
    vi.stubGlobal("scrollTo", vi.fn());
    const user = userEvent.setup();
    const { container } = render(<Journey />);
    const walk = container.querySelector("[data-walk]");
    act(() => screen.getByRole("button", { name: "Try the signal lab" }).focus());
    await user.keyboard("{Enter}");
    const inject = await screen.findByRole("button", { name: /Inject slow lookup/ }, { timeout: 5000 });
    expect(walk).not.toHaveAttribute("data-burning");
    await user.click(inject);
    expect(walk).toHaveAttribute("data-burning");
    await user.click(screen.getByRole("button", { name: /Recover service/ }));
    expect(walk).not.toHaveAttribute("data-burning");
    await user.click(inject);
    expect(walk).toHaveAttribute("data-burning");
    await user.click(screen.getByRole("button", { name: "Close" }));
    expect(walk).not.toHaveAttribute("data-burning");
  });

  it("opens what an old address asks for", async () => {
    window.history.replaceState(null, "", "/#observability-lab");
    render(<Journey />);
    expect(await screen.findByRole("dialog", { name: "Signal lab" })).toBeInTheDocument();
    expect(document.getElementById("observability-lab")?.style.getPropertyValue("--at")).toBe(String(STOPS.lookout));
  });

  it("has a place on the page for every address, once", () => {
    render(<Journey />);
    for (const id of [...Object.keys(STOPS), "overview", "work", "projects", "infrastructure-story", "observability-lab", "model-lab", "skills"]) {
      expect(document.querySelectorAll(`[id="${id}"]`), id).toHaveLength(1);
    }
  });
});

describe("the map", () => {
  it("lists seven stops as links, says where you are, and changes with the walk", async () => {
    const user = userEvent.setup();
    render(<Journey />);
    scrollable();
    const openMap = async () => {
      await user.click(screen.getByRole("button", { name: "Map" }));
      return screen.getByRole("dialog", { name: "Map" });
    };
    for (const [position, skin, here] of [
      [0, "paper", /The old forest/],
      [STOPS.cargo, "phone", /Cargo to the cloud/],
      [STOPS["machine-city"], "display", /Machine city/],
      [STOPS.contact, "display", /The roof/],
    ] as const) {
      scrollToPosition(position);
      const map = await openMap();
      expect(map).toHaveAttribute("data-skin", skin);
      const links = within(map).getAllByRole("link");
      expect(links.map((link) => link.getAttribute("href"))).toEqual([
        "#forest", "#first-signal", "#across-the-ocean", "#cargo", "#lookout", "#machine-city", "#contact",
      ]);
      expect(links.filter((link) => link.hasAttribute("aria-current")).map((link) => link.textContent)).toEqual([expect.stringMatching(here)]);
      await user.click(links[2]);
      await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    }
  });
});

describe("a place's computer", () => {
  const open = async (label: string) => {
    vi.stubGlobal("scrollTo", vi.fn());
    const user = userEvent.setup();
    render(<Journey />);
    act(() => screen.getByRole("button", { name: label }).focus());
    await user.keyboard("{Enter}");
    return { user, dialog: screen.getByRole("dialog") };
  };

  it.each([
    ["My work at Nokia", "first-signal"],
    ["My work at Verisk", "cargo"],
    ["My work at Moody’s", "lookout"],
    ["My role at Google", "machine-city"],
  ])("%s shows the role, the dates and every line of the résumé at once", async (label, place) => {
    const { dialog } = await open(label);
    const stage = STAGES.find((each) => each.place === place)!;
    expect(within(dialog).getByRole("heading", { name: stage.role })).toBeInTheDocument();
    expect(within(dialog).getByText(stage.when)).toBeInTheDocument();
    for (const { topic, text } of stage.bullets ?? []) {
      expect(within(dialog).getByRole("heading", { name: topic })).toBeInTheDocument();
      expect(within(dialog).getByText(text)).toBeInTheDocument();
    }
    expect(dialog.textContent).not.toMatch(/UHM|Platform Infrastructure/);
  });

  it("leads to what else is there, and back", async () => {
    const { user, dialog } = await open("My work at Nokia");
    expect(within(dialog).queryByRole("button", { name: "Back" })).toBeNull();
    await user.click(within(dialog).getByRole("button", { name: "Read the case study" }));
    expect(screen.getByRole("dialog", { name: "Nokia, front haul" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Nokia, front haul" })).toHaveFocus();
    await user.click(within(dialog).getByRole("button", { name: "Back" }));
    expect(screen.getByRole("dialog", { name: "My work at Nokia" })).toBeInTheDocument();
    await user.click(within(dialog).getByRole("button", { name: "Close" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });
});

describe("scrolling through the stills", () => {
  it("shows each place's words, picture and marks, and only loads pictures nearby", () => {
    const { container } = render(<Journey />);
    scrollable();
    const near = () => [...container.querySelectorAll("section[data-near]")].map((section) => section.getAttribute("data-section"));
    expect(near()).toEqual(["forest"]); // nothing else competes with the first picture
    scrollToPosition(STOPS.lookout);
    expect(words("lookout")).toBe(1);
    expect(words("cargo")).toBe(0);
    expect(near()).toEqual(["forest", "cargo", "lookout", "machine-city"]);
    expect(screen.getByRole("button", { name: "Try the signal lab" }).style.pointerEvents).toBe("auto");
    expect(screen.getByRole("button", { name: "Read the terminal" }).style.pointerEvents).toBe("none");
    scrollToPosition(STOPS.contact);
    expect(words("contact")).toBe(1);
    expect(screen.getByAltText(/violet sky/).style.opacity).toBe("1");
    scrollToPosition(0);
    expect(words("intro")).toBe(1);
  });

  it("brings a hidden place into view when something in it gets focus", () => {
    const scrollTo = vi.fn();
    vi.stubGlobal("scrollTo", scrollTo);
    render(<Journey />);
    scrollable();
    act(() => screen.getByRole("button", { name: "See the toolkit" }).focus());
    expect(scrollTo).toHaveBeenLastCalledWith({ top: expect.closeTo(STOPS["machine-city"] * SCREEN), behavior: "instant" });
    act(() => screen.getByRole("link", { name: "GitHub" }).focus());
    expect(scrollTo).toHaveBeenLastCalledWith({ top: expect.closeTo(STOPS.contact * SCREEN), behavior: "instant" });
  });
});
