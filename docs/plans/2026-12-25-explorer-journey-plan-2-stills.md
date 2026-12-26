# Explorer journey, plan 2: the whole site with stills

**Goal:** all six places, the panels, the map, the 3D ending and the plain page, working together. Films for places 2 to 6 come later, one at a time.

**Since then:** all the films and passages are built. The cross-fades and still pictures described here are now only used when motion is off or cannot run. The [design](2026-12-25-explorer-journey-design.md) has the current picture.

**Spec:** [the design](2026-12-25-explorer-journey-design.md), step 3 of the build order. [Plan 1](2026-12-25-explorer-journey-plan-1-forest.md) built the forest film and the liquid, which stay as they are.

**Rules that hold throughout:** nothing is committed or published until Nikhil says so. No new runtime dependency. Case-study text is the current site's, word for word, and figures come from the résumé. The Google role is "Software Engineer, AI Infrastructure", on the Unified Hardware Modeling team, for data center infrastructure. Nothing about the Master's is invented: the notebook holds the degree, the school and the dates until Nikhil sends courses.

## Choices the design left open

| Question | Choice | Why |
| --- | --- | --- |
| Where the walk lives | It becomes the home page on this branch, and `/walk/` goes away | The old links only mean something there. The live site is untouched until launch. |
| Old home page's files | Left in place, unused, and deleted at launch | Going back is one line until then |
| How places 3 to 6 are drawn | Ordinary images stacked in the page, faded and scaled by scroll | Smooth on any device, and the reduced-motion version uses the same images. Each moves onto the canvas when its film exists. |
| What a still does while you scroll | Moves in or out by 6%, centred on the explorer | Holding a still for a full screen of scrolling feels broken |
| Zoom direction | Alternates, so both pictures are the same size during every fade | The explorer stands in the same spot in every picture, so the world changes around them |
| Long jumps (map, End key) | Go straight there under a short dip to the place's dark colour | Racing through every place in half a second would flash |
| Length of a still place | 1.3 to 1.5 screens, plus 0.7 for the fade | Two screens is for films |
| Shorter 3D route | Same stops up to the core, two new ones for the climb, then the roof | Passing the four exhibits without their text would only be spinning |
| No WebGL in the ending | The storyboard's picture of the aisle | |

## Files

| File | Job |
| --- | --- |
| `lib/career.ts` | Case studies, history, toolkit, certifications, education and links, moved out of `InfrastructurePortfolio.tsx` so all three pages share one copy |
| `lib/journey.ts` | Six places with their marks, the segments, and pure functions for what is showing at a scroll position |
| `lib/journey-links.ts` | Old and new addresses to a stop, a panel or another page |
| `lib/world-path.ts` | `worldPose` takes a route. `WALK_ROUTE` is the short one. |
| `components/journey/JourneyCanvas.tsx` | Draws only the forest and the liquid. Follows the scroll for everything else. |
| `components/journey/Place.tsx` | A place's picture, words and marks |
| `components/journey/Panel.tsx`, `panels.tsx` | The dialog, and what goes in it |
| `components/journey/JourneyMap.tsx` | The map: paper, phone, heads-up display |
| `components/journey/Ending.tsx` | The 3D world on the short route |
| `components/plain/PlainPage.tsx` | `/experience/` |
| `tools/blender/journey/*.py` | `film` mode for the four remaining places, the notebook and the trail sign |

## Tasks

- [x] **1. Pictures.** Four places, wide and tall, first frame only, explorer placed by `film.stand`. Screen positions of everything that opens go to `track.json`. Check: explorer's hood within 1% of the same spot in all six.
- [x] **2. `lib/career.ts`.** Moving the text changes no wording. Test: figures and role, and no old title or model name anywhere in the shared text.
- [x] **3. `lib/journey.ts`.** Tests:
  - every place has words fully visible somewhere, and never two places' words above half at once
  - fades run the same backwards
  - neighbouring pictures have the same scale during a fade
  - each stop's position shows that place, with its words and marks visible
  - marks stay inside the window at 1440×900, 1024×768, 768×1024, 402×714 and 360×640
- [x] **4. Links.** Tests: every row of the design's table of old links, and unknown ones do nothing.
- [x] **5. Canvas and places.** Tests: a deep link past the liquid downloads no film; a long jump does not pass through other places; tabbing to a hidden mark brings its place into view.
- [x] **6. Panels.** Tests: each mark opens its own panel; the labs load only when opened; injecting a fault lights the smoke, recovering puts it out, and so does closing the panel.
- [x] **7. Map.** Tests: seven stops as links, the current one marked, choosing one closes the map and goes there.
- [x] **8. Ending.** Tests: `WALK_ROUTE` starts in the aisle, ends at the beacon and never comes within a metre of the core's centre; the full route's poses are unchanged. By eye: no wall or cable through the camera.
- [x] **9. Plain page and shell.** Everything readable with no JavaScript, light and dark. The three older pages get the right role and links that still make sense.
- [x] **10. Checks.** Chrome, Safari's engine, iPhone simulator; laptop, tablet, two phone sizes; keyboard, reduced motion, no WebGL, no JavaScript; contrast; loading and smoothness against the design's limits.

## Most likely to go wrong

- **A fast flick through several places** should never leave two titles on screen or a picture missing.
- **Going straight to `#machine-city` on a slow connection** should show the words at once and the picture when it arrives.
- **A phone turned sideways with a panel open** should keep both the panel and the place.
- **Someone who saved the light theme** should still get readable labs inside the walk.
- **The back button after choosing places on the map** should step back through them.

## Results, 2026-12-25

Built and checked on this Mac. Nothing is committed or live.

| | Limit | Measured |
| --- | --- | --- |
| First picture, simulated slow 4G | 2.5 s | 2.35 s laptop, 2.2 s phone; the name after 0.9 s |
| Download before the first scroll | 2.5 MB | 1.8 MB laptop, 1.1 MB phone |
| Whole walk | none set | 12 MB laptop, 6 MB phone |
| Smoothness | 60 a second | 60, with single late frames of up to 50 ms (167 ms with the processor slowed four times) |
| Layout shift | none | none |
| Text contrast | 4.5, large text 3 | lowest 6.0 |

Looked at in Chrome, Safari's engine and the iPhone simulator, from 360 to 1440 wide, upright and sideways, without motion, without WebGL (tests only) and without JavaScript.

Not checked: Firefox, a real phone, a screen reader, and people who do not know the site.

Changed while checking: buttons stay inside squarer windows; the city turns towards its doorway so that it lines up with the aisle's doors; the walk ends level with the skyline instead of looking up; the 3D camera no longer waits for the scroll to stop.
