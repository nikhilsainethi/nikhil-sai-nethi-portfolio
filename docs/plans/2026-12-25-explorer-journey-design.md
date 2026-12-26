# Explorer journey: site design

Status: **approved by Nikhil on 2026-12-25.** Steps 1 to 6 of the build order are built. The launch waits for Nikhil's word.
Pictures: [the storyboard](https://claude.ai/artifact/VDckEenYvbLwJmVvZNDQpz) (private to Nikhil). Where this document and the storyboard differ, this document wins.

## 1. What this is

The portfolio becomes a walk. One explorer goes through six places, one for each stage of Nikhil's career, from an overgrown forest where nothing is connected to a machine city where everything is. Scrolling moves the explorer. Between places, the world changes in a way that belongs to the story: a phone flips into a boarding pass, leaves stretch into a hyperspace tunnel. The walk ends inside a data centre, and on its roof with the contact links.

**Why:** Nikhil wants people to feel the progress, not read a list of jobs, and asked for something fun, with smooth transitions and pictures that look real.

**Who it is for:** recruiters with under a minute, hiring managers checking depth, and engineers who enjoy how it is made. The walk is for all three, but nobody should need to finish it to get what they came for.

### Goals

1. Someone who has never heard of Nikhil can say the name, current role and employer after ten seconds, and find the résumé without scrolling.
2. The places look like photographs, and moving through them feels continuous in both directions.
3. Every fact and every working demo on today's site is still reachable.
4. The site stays free to host, on GitHub Pages, with no server.

### Not goals

- A game. No score, no controls to learn, no way to lose.
- A face or a likeness of Nikhil. The explorer is only seen from behind.
- Sound, analytics or a content editor.

### It has failed if

- A recruiter gives up before finding the current job.
- Scrolling fights the visitor, or stutters on an ordinary laptop.
- It looks like a video with text on top, where nothing responds.
- It says anything about Google beyond the wording Nikhil gave for it (section 14).

## 2. How to build it

Three ways were considered.

| | What it means | Good | Bad |
| --- | --- | --- | --- |
| **A. Filmed places, live passages** (recommended) | Each place is a short film rendered in Blender, and scrolling moves through its frames. The passages between places are drawn live in the browser. | The realism of the storyboard, with a real walk. The passages react to the pointer. | The largest download. Changing a place means rendering it again. |
| **B. Layered photos** | Each place is one picture cut into layers that slide past each other in 3D. | Tiny download. Quick to change. | The camera can only drift a little, and plants near the lens look like cut-outs. The explorer walks on the spot. |
| **C. Everything live 3D** | The way today's data centre works. | Most freedom, smallest files. | A browser cannot draw this forest at this quality. It would look like a game, which is the look Nikhil turned down. |

**Pick: A.** It is the only one that keeps both the realism and an actual walk. Filming the passages too was ruled out because the pointer could then touch nothing.

What A costs, measured on Nikhil's Mac (M4 Pro) with the storyboard scenes at 1600×900:

| Measured | Result |
| --- | --- |
| Time to render one more frame of a moving shot | forest about 25 seconds, city about 45 seconds (its first two frames took over 90) |
| One forest frame as a download | 111 KB as WebP, 70 KB as AVIF |
| One place, 97 frames | 10.5 MB as WebP, 6.6 MB as AVIF |
| Six places | 63 MB as WebP, 40 MB as AVIF |
| Six still pictures only | 0.7 MB |

Those sizes come from the forest, one of the two most detailed places, so the real totals should be lower. At the WebP size, GitHub Pages' monthly allowance of 100 GB covers about 1,600 complete walks.

**The main risk** is that nobody has yet seen one of these films move under a scroll wheel. Leaves may shimmer from frame to frame, or the frames may load too slowly. So the first thing built is one place and one passage, finished to full quality, and work stops there until Nikhil has tried it (section 11). If it fails, B is the fallback for the places. The page, text, passages and ending stay the same either way.

## 3. The first screen

The storyboard opened on "The old forest", which hides who Nikhil is today. The first screen says that first, over the forest at dawn:

> **Nikhil Sai Nethi**
> Software Engineer, AI Infrastructure at Google
> Six places, from a college forest to a machine city. Scroll to walk.

With two buttons in the header, on every screen: **Skip the walk** and **Résumé**. The name and role are the page's `h1`. After about half a screen of scrolling they give way to the title of the first place.

## 4. The six places

Each place fills the screen for about two screens of scrolling while its film plays. The title, dates and one line sit at the lower left as in the storyboard. They are real text, not part of the picture. The whole walk is roughly 22 screens of scrolling, which is why the map and Skip the walk are always in view.

| | Place and stage | One line | What moves | What opens |
| --- | --- | --- | --- | --- |
| 1 | **The old forest**: VIT, Vellore, 2016 to 2021 | B.Tech. A paper map, a lantern, and one terminal still glowing in the ruins. | Dawn light through the trees; the terminal flickers on | **Terminal:** types out the degree |
| 2 | **First signal**: Nokia, Bangalore, 2020 to 2021 | Front Haul Gateway platform: Python wrappers for 300+ Broadcom C APIs. | The tower wakes; each wave lights another strip of the city | **Field laptop:** what Nikhil did at Nokia. **Tower:** the Nokia case study, one result per ring: 150+ Layer 2 and 3 bugs resolved, 18 subsystems on Kubernetes, 500+ tests |
| 3 | **Across the ocean**: Cal State East Bay, 2022 to 2023 | MS in Computer Science, Hayward, California. | The plane crosses; the bay opens up | **Notebook:** the Master's |
| 4 | **Cargo to the cloud**: Verisk, Boston, Sep to Dec 2023 | Software co-op: helped move a legacy application to AWS. | Cranes lift crates up to the containers in the clouds | **Dock touch screen:** what Nikhil did at Verisk. **Crates:** the Verisk case study, one crate per service: S3, Lambda, DynamoDB, SQS, Step Functions, Redshift |
| 5 | **The lookout**: Moody's, Charlotte, 2024 to 2026 | On call for services on EKS, plus RAG search that cut query latency by about 45%. | Leaves fall; the tower catches a thin line of smoke | **Laptop on a stump:** what Nikhil did at Moody's. **Tower:** the observability case study. **Smoke:** the Signal Lab. **Trail sign:** the search case study |
| 6 | **Machine city**: Google, since September 2026 | Software Engineer, AI Infrastructure. On the Unified Hardware Modeling team, for data center infrastructure. | Neon, crowds, rain, a sky-train, the lit doors | **Street display:** the role at Google. **Hardware sign:** the model lab. **Repair Lab 7:** the toolkit. **Night Shift:** certifications |

**A computer in every place** (Nikhil's request after trying the walk with still pictures). The forest's terminal opens the degree, and each later place has its own computer that opens the full experience for that role: role, employer, place, dates, and every line of the résumé under a short topic. The computers get newer along the way, and so does the screen that opens: a rugged field laptop, a dock's touch screen, a thin laptop, and a street display made of light. The Master's keeps its paper notebook. The computer's label is the brightest one in the picture, and at the end of its screen are links to what else is in that place. Text appears line by line within about a second, and all at once for screen readers and with motion off.

Case-study text is reused from the current site word for word. Numbers come from the résumé. The only new writing is the first screen, the place titles and lines above, and the button labels. The class topics on the storyboard's notebook pages (graphs, operating systems, distributed systems) are placeholders: they need Nikhil's real courses before they are used.

**Old age to new age.** The map button in the header carries the theme by changing with the walk: a folded paper map in place 1, a phone from place 2 to place 5, and a heads-up display in place 6.

**When scrolling stops,** the film plays on to the next moment when both feet are on the ground, then holds. The explorer is never frozen mid-step. Small live touches keep the place breathing: drifting mist, falling leaves, rain, a flickering sign.

**Things that open** are marked with a small dot and a text label, always visible, and are real buttons. They follow the object as the film moves. The content opens in a panel at the right (full height on phones), with the place still visible behind it. The page does not scroll while a panel is open. Escape or Close returns to the same spot.

## 5. The passages

**The explorer never stops.** Nikhil's note after trying the walk with still pictures: it should feel like someone walking through all of it. So the last two steps in one place and the first two in the next are the same two steps, with the same foot forward and the explorer in the same spot on screen. Both films play through every passage, and the world changes around someone who keeps walking.

Each passage is drawn live, takes about one screen of scrolling, and runs backwards as smoothly as forwards. The explorer is cut out of both films for those two steps and laid over the change, so nothing that flies past ever hides or breaks the figure.

| From → to | What happens | What the visitor can affect |
| --- | --- | --- |
| 1 → 2 **Liquid reveal** | A ripple opens into a drop with the tower inside. Drops join until the forest is gone. | The pointer pushes and splits the drops. On touch, they grow from the tower. |
| 2 → 3 **Phone flip** | Daylight lifts out of the phone in the explorer's hand. The phone turns over: its back is a boarding pass, Bangalore to Bay Area. It turns again, and its screen is a window onto California that grows until the explorer has walked into it. | The phone tilts towards the pointer. |
| 3 → 4 **Notebook pages** | The wind gets into the notebook and then into the whole place, which comes away in sheets. The first have notes on their backs, the last are shipping labels, and the pier is underneath. | Pages bend away from the pointer. |
| 4 → 5 **Falling leaves** | The calm one. Autumn starts at the far end of the pier and comes nearer until Boston is gone. | Leaves drift around the pointer. |
| 5 → 6 **Hyperspace** | The morning stretches into streaks, the streaks become a tunnel around the path, orange gives way to blue and pink, and the streaks settle into city lights. | The tunnel leans with the pointer. |
| 6 → core **The doors** | The lit doorway at the end of the street comes towards the explorer, slowly and then all at once, with the data centre already visible inside. Its frame goes past the edges of the window and they are walking in the aisle. | The frames of light lean towards the pointer. |
| core → roof **The lift** | The floor is a lift. The rings of servers slide down past the explorer, their top edge follows, and the sky is behind it. The beam of light never moves. | The wall lights up near the pointer. |

The tunnel must not flash. Brightness changes smoothly, and nothing blinks more than twice a second.

## 6. The ending

Two more films, made like the six places, with the same explorer still walking. Until 2026-12-26 this was the site's live 3D world, which looked like a game next to the films and had nobody in it. Nikhil asked for it to get the walk's look.

- **In the core:** an aisle of servers opens onto a round hall, thirteen floors of them around a beam of light. The portrait and the profile text.
- **On the roof:** wet concrete, the city from place 6 around it and the first light of the morning. "Let's build something solid", with email, GitHub, LinkedIn and the résumé. The explorer walks to the end of the page.

The case studies that used to be exhibits in the core live in places 2, 4 and 5. No page shows the old 3D world now: `/projects/`, `/tech-stack/` and `/contact/` are flat pages. Its code and model are still in the repository.

## 7. Getting around

- **Header, on every screen:** name (back to the start), map, pause motion, Skip the walk, Résumé.
- **Map:** opens a drawing of the six places and the roof. Choosing one goes straight there. It works with the keyboard, and shows where you are.
- **Skip the walk** goes to `/experience/`, rebuilt as the complete plain version on one page: current role, all six stages, case studies, toolkit, certifications, education, résumé and contact. It has the light and dark themes. The walk has one look, because its light is part of the pictures, so a saved light-theme choice applies only to the plain pages.
- **Scrolling is the browser's own.** The page never takes over the wheel, so the scrollbar, keyboard, page search and back button all work.
- **Every place has an address:** `#forest`, `#first-signal`, `#across-the-ocean`, `#cargo`, `#lookout`, `#machine-city`, `#about`, `#contact`.
- **Old links keep working:**

| Old link | Goes to |
| --- | --- |
| `#overview` | the first screen |
| `#work`, `#projects`, `#infrastructure-story` | the lookout |
| `#observability-lab` | the lookout, with the Signal Lab open |
| `#model-lab`, `#skills` | the machine city, with that panel open |
| `#experience` | `/experience/` |
| `#about`, `#contact` | the core and the roof |
| `/projects/`, `/tech-stack/`, `/contact/` | unchanged pages |

## 8. What happens to today's page

| Today | In the walk |
| --- | --- |
| Hero with the server aisle and slider | Replaced by the first screen. The ending starts in an aisle too. |
| "Follow the signals" scroll story | Leaves the home page. The lookout and the Signal Lab tell the same story. |
| Four case studies | Nokia in place 2, Verisk in place 4, both Moody's ones in place 5 |
| Signal Lab | Opens in place 5. Injecting a fault makes the smoke on the ridge glow like a fire until it recovers. |
| Hardware model lab | Opens in place 6 |
| Timeline and education | The six places, and `/experience/` |
| Portrait and profile text | The core |
| Toolkit and certifications | Place 6, and `/experience/` |

## 9. The explorer

The current figure is good enough at storyboard distance and not in motion, so it is rebuilt before any film is rendered.

- Seen from behind or three-quarters behind. The face is never shown.
- Hood, red scarf, long coat and canvas backpack stay the same throughout, so the figure is recognisable at a glance. The coat's colour follows the place.
- A real skeleton, a walk that repeats every 24 frames (two steps), and cloth that swings with it. Hands hold the lantern, phone and suitcase properly.
- Start with a walk animated by hand in Blender. Kimodo is worth trying only if a computer with a suitable NVIDIA card is available, because its authors have not tested it on a Mac.
- Accepted when a ten-second loop looks right from the film camera, with no sliding feet and no coat passing through the legs.

The crowd in the city uses the same figure with at least four different outfits and builds, so nobody is an obvious copy.

## 10. Look, phones and access

**Type:** National Park for everything, as on the storyboard. It comes from park signs, which suits an explorer. It is on Google Fonts and available through `next/font`.

**Colour:** each place has its own dark base and one bright accent, taken from the storyboard.

| Place | Base | Accent |
| --- | --- | --- |
| Forest | `#161c14` | `#f3d587` |
| First signal | `#06212a` | `#93fbe5` |
| Across the ocean | `#33230c` | `#ffd684` |
| Cargo | `#18203a` | `#a5ece2` |
| The lookout | `#2b130e` | `#ffbe74` |
| Machine city | `#0c0e2b` | `#84f7ec` |
| Core | `#07161d` | `#84f7ec` |
| Roof | `#150f2b` | `#84f7ec` |

Text is white on a soft shade of the base colour, never straight on the picture. Contrast is at least 4.5 to 1 over the brightest frame of each film. Sentence case, no all-capitals labels, no numbered section titles.

| Situation | What people get |
| --- | --- |
| Phone held upright, or any window taller than it is wide | Films framed for a tall screen, 97 frames each (61 in the forest), 3 to 5.5 MB a place. Same passages, driven by scrolling. |
| Reduced motion, or motion paused | One still picture per place, and a quick fade from one to the next. Everything still opens. |
| Data saver, or a slow connection | The same stills, 0.7 MB in total. |
| No WebGL 2 | The same stills. |
| No JavaScript | Stills with all the text in order, and links to the plain pages. |
| Screen reader or keyboard | Headings in order, a text description for each place, every opening object reachable by Tab, and focus returned when a panel closes. |

## 11. Build order

Work happens on a branch. Nothing reaches the live site until Nikhil says so. Each step ends with something to open and try.

1. **Save the scenes.** The Blender scripts exist only in a temporary folder. Move them into `tools/blender/journey/`, with a list of the Poly Haven scans to download, so any place can be rebuilt. The scans (4.5 GB) stay out of the repository.
2. **One place, one passage.** The explorer, the forest film and the liquid reveal, at full quality. **Stop. Nikhil tries it.** It passes if the forest has no visible shimmer, scrolling stays smooth on this Mac and on a phone, the first picture appears at once, and Nikhil likes how it feels.
3. **The whole site with stills.** All six places, text, panels, map, old links and the plain page, with today's 3D ending. This version is complete and could go live by itself.
4. **The other five films** (built). Nikhil asked for all of them in one go. Each set has to be made longer first, because it was built for one picture and the explorer now covers about 5.6 metres.
5. **The other passages** (built), **and the restyled ending** (built, as two more films).
6. **Films for phones** (built).
7. **Checks, then launch,** on Nikhil's word. This includes a new sharing picture (made, `tools/share-card/`), an updated README (done) and a résumé PDF that agrees with the walk (needed from Nikhil).

Rendering time is an estimate. The forest and city were timed as moving shots, and the other four are scaled from their single pictures: about four and a half hours for all six wide films, and about two more for the tall ones. A walking figure and longer sets will add to that, and most films will need more than one try. The renders can run overnight.

## 12. For the builder

Read `AGENTS.md` first: this Next.js version differs from older ones, and its guides are in `node_modules/next/dist/docs/`. Start from `origin/main`, which is four commits ahead of the local `main`.

**Keep:** Next.js static export, React, TypeScript, Three.js, Framer Motion and Vitest. No new runtime dependency is expected.

| Part | Job |
| --- | --- |
| `lib/journey.ts` | The six places and the two scenes of the ending as data: text, dates, colours, frame counts, what opens. Pure functions from scroll position to place, frame and passage progress. |
| `lib/journey-links.ts` | Old and new addresses to a place and an open panel |
| `components/journey/JourneyCanvas.tsx` | One fixed canvas behind the page. |
| `components/journey/frames.ts` | Loads, keeps and decodes film frames |
| `components/journey/passages/` | One module per passage. Each reads the two films, the explorer's cut-out, progress from 0 to 1 and the pointer. `stage.ts` is what they share, and `camera.ts` is the films' camera, for the two that need to know how far away things are. |
| `components/journey/Place.tsx`, `Panel.tsx`, `JourneyMap.tsx` | The page's real text, buttons, panels and map |
| `components/journey/Ending.tsx` | The text in the core and on the roof |
| `tools/blender/journey/` | Scene scripts, the explorer, the scan list, and one command per place that renders and compresses it |
| `public/journey/<place>/` | Wide and tall frames in their own folders, plus a small file giving each opening object's screen position on every frame |

**Rules that matter**

- **Films:** wide ones are 97 frames at 1600×900 (frames 0 to 96, eight steps). Tall ones are the same at 720×1280, except the forest, which has 61 (frames 0 to 60, five steps). A step is 12 frames, so both feet are down on frames 0, 12, 24 and so on. The last 24 frames of one film and the first 24 of the next are shared: they play together during the passage. The storyboard picture is near the middle of each film, and is the still used wherever stills are shown.
- **Opening objects are in the film:** the terminal, tower, notebook, crates, trail sign and shop signs all have to be in the Blender scenes. The notebook and the trail sign are not there yet. The notebook lies on the path at the end of film 3, where passage 3 picks it up.
- **Live extras over a film** (mist, leaves, rain, the fire glow) use the same per-frame positions as the buttons.
- **Other window shapes:** crop the film around the explorer, never stretch it. Button positions go through the same crop.
- **Loading:** the first picture is an ordinary image in the HTML. After it, load every eighth frame, then every fourth, then the rest, and always show the nearest frame that has arrived. Start the next place when the visitor is halfway through the current one. Scrolling never waits for a download.
- **Memory:** a decoded frame is 5.8 MB, so 97 of them would be over 500 MB. Keep compressed frames for the current place and its neighbours, and at most 16 decoded.
- **Following the scroll:** ease towards the target frame so a wheel click does not jump.
- **The cut-out:** `matte.py` renders the walking explorer alone, as white on nothing, for the 24 shared frames. One set fits every place, because the walk and the camera are the same everywhere. The view is wider from the core to the roof, so those have their own.
- **The lift is measured, not faked:** `passages/lift.ts` knows the hall's radius, the height of its floors and where the beam is. They must match `core.py`, and a test checks that they do.
- **Blender files:** only approved films are committed, because each version of a place adds several megabytes to the repository for good.
- **Credits:** Poly Haven models are CC0. Credit them in the README anyway.

**Limits**

| | Limit |
| --- | --- |
| First picture on screen, on simulated slow 4G | 2.5 seconds |
| Download before the first scroll, all files | 2.5 MB (today's page is about 1 MB) |
| One place, wide / tall | 11 MB / 5 MB. The core is over it, at 12 and 6.4 MB, because of its thousands of small lights |
| Whole published site | 150 MB (GitHub Pages allows 1 GB). It is 107 MB with the ending, and a complete walk downloads 66 MB on a laptop and 37 MB on a phone |
| Smoothness while scrolling | 60 frames a second on this Mac, 30 on a mid-range phone |
| Layout shift | none |

**Left to the builder:** WebP or AVIF (AVIF is smaller, WebP usually decodes faster: measure both in step 2), how the drops are drawn, exact easing, and module names.

## 13. How we know it works

- **Automatic tests:** scroll position to frame and passage, forwards and backwards; loading order and the memory limit; button positions after the picture is cropped; every old link; the still versions; panel focus. Existing tests for the Signal Lab and model lab keep passing, and so do the 3D world's. Lint and build stay clean.
- **By eye, in real browsers:** Chrome, Safari and Firefox on the Mac, and Safari on an iPhone. Each film and passage is played slowly in both directions, looking for cuts, shimmer and jumps. Each place is compared side by side with real photographs, which the storyboard pictures have not been.
- **With people:** before launch, three to five people who do not know the site, ideally including a recruiter. Show the first screen for ten seconds, then ask who this is and what they do now. Then ask them to find the résumé and one project. Everyone should manage both without help.

## 14. Decisions, confirmed

These started as proposals. Nikhil agreed to all seven on 2026-12-25, and gave the wording for number 6.

1. The first screen shows name and current role before the forest story begins.
2. Boston and Verisk get their own place, between the Master's and the Smokies.
3. "Follow the signals" leaves the home page.
4. The walk has no light theme. The plain page keeps both.
5. Skip the walk goes to a rebuilt `/experience/` page.
6. The Google role is **Software Engineer, AI Infrastructure**, on the **Unified Hardware Modeling team**, for data center infrastructure. The first screen, the city and the plain page all use this. The walk does not use the model name on today's site.
7. The city's three working signs open the model lab, toolkit and certifications.

**Needed from Nikhil, and when**

| What | By |
| --- | --- |
| Two to four real courses or projects from the Master's, for the notebook | before the California film (step 4) |
| An up-to-date résumé PDF | before launch |
