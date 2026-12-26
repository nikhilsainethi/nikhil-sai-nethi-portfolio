# The walk: Blender scenes

Every place in the explorer journey, and both scenes of its ending, is a Python script that builds its scene from scratch. Nothing here is hand-edited in Blender.

```bash
python3 scans.py get      # about 4 GB of Poly Haven scans, once
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
$BLENDER -b --factory-startup -P explorer.py -- lantern      # also: phone, plain, case
$BLENDER -b --factory-startup -P forest.py -- 50 64 "$PWD/.work/out/forest.jpg"
```

The numbers are the size in percent of 1920×1080 and the samples per pixel.

## Rendering a film

A place's film has a wide cut (97 pictures, 1600×900) and a tall one for phones (720×1280, also 97 pictures, except the forest, which has 61).

```bash
$BLENDER -b --factory-startup -P walk.py -- lantern              # the walking explorer, about a minute; also phone, plain
$BLENDER -b --factory-startup -P nokia.py -- film wide 0,48,96 24 50  # a quick look: three pictures, half size
$BLENDER -b --factory-startup -P nokia.py -- film wide 0-96 32   # pictures already rendered are skipped
$BLENDER -b --factory-startup -P nokia.py -- film tall 0-96 32
./build-film.sh first-signal                                     # smooths the grain, writes public/journey/first-signal
./build-film.sh lookout 56                                       # all those leaves need a lower quality (66 is usual) to stay near 10 MB
./build-film.sh core 28                                          # and so do thousands of little lamps. The still picture keeps 66
```

The first picture of a film is also the place's still picture, for the start of the page, paused motion, and browsers without WebGL.

| Script | Place on the site | Seconds for a wide picture |
| --- | --- | --- |
| `forest.py` | `forest` (rendered with 64 samples) | 28 |
| `nokia.py` | `first-signal` | 25 |
| `california.py` | `across-the-ocean` | 8 |
| `boston.py` | `cargo` | 15 |
| `smoky.py` | `lookout` | 22 |
| `city.py` | `machine-city` | 15 |
| `core.py` | `about` (its files are in `core`) | 20 |
| `roof.py` | `contact` (its files are in `roof`) | 5 |

These are for an M4 Pro. A tall picture takes about two thirds as long.

Every place has a computer that opens what Nikhil did there. It gets newer along the walk: the forest's terminal, a rugged laptop, a paper notebook for the Master's, a dock's touch screen, a thin laptop and a street display. Each film writes where its computer and its other things are in every picture, so the page's buttons can follow them.

The explorer walks through the change from one place to the next. The last two steps of one film and the first two of the next are the same steps, seen from the same spot, and the page plays both while the world changes. `film.py` takes care of that: every path begins and ends in the same direction, and every film starts on the same foot.

The passages need the explorer cut out of those two steps. One set fits every place, and takes about a minute to render. `open` is for the lift, from the core to the roof, where the view is wider:

```bash
for shape in wide tall; do for hold in plain phone open; do $BLENDER -b --factory-startup -P matte.py -- $shape $hold; done; done
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 build-matte.py    # writes public/journey/explorer
```

Each place also has `small.webp`, a 480×300 crop of its wide picture for the plain page.

The page turns the core into the roof by moving the hall's wall down past the explorer. For that it has to know where the wall and the beam of light are, so the numbers at the top of `core.py` and in `datacenter.py` are repeated in `components/journey/passages/lift.ts`. A test compares them.

| File | What it is |
| --- | --- |
| `kit.py` | Shared tools: loading scans, scattering plants, materials, fog, lights, camera |
| `explorer.py` | The storyboard's standing explorer, one pose at a time |
| `gait.py`, `test_gait.py` | How the explorer walks, and its tests: `python3 -m unittest test_gait` |
| `walk.py` | Dresses the walking explorer and saves the moving coat |
| `computers.py` | The computer in each place, and the bench under the notebook |
| `crowd.py` | The people in the city, walking |
| `film.py` | The walk, the camera and the rendering shared by every film |
| `matte.py`, `build-matte.py` | The explorer cut out of the steps two places share, for the passages |
| `steady.py` | Averages each picture with its neighbours along the motion, so the grain does not flicker |
| `build-film.sh` | Turns finished pictures into the files the site loads |
| `forest.py`, `nokia.py`, `california.py`, `boston.py`, `smoky.py`, `city.py` | The six places |
| `datacenter.py`, `core.py`, `roof.py` | The ending, and what its two scenes share |
| `transitions.py` | Foreground pieces for the storyboard's passages |
| `storyboard/comp.py` | Puts those pieces together into the storyboard's frames |
| `scans.py`, `scans.txt` | Which scans are used, and a script to download and check them |

Scans, caches and renders go into `.work`, which git ignores. It grows to several gigabytes, so if this folder is synced (iCloud, Dropbox), make `.work` a link to a folder that is not, or set `JOURNEY_WORK`.

Needs Blender 5.3. `shot.sh` draws screens and signs with Playwright's headless Chromium.

The scans are from [Poly Haven](https://polyhaven.com) and are CC0.
