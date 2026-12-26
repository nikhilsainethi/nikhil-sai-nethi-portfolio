# Nikhil Sai Nethi: a career you can walk through

[![The sharing picture: an explorer with a yellow backpack walks out of a misty forest into a neon city](public/social-preview.jpg)](https://nikhilsainethi.github.io/nikhil-sai-nethi-portfolio/)

**[Take the walk](https://nikhilsainethi.github.io/nikhil-sai-nethi-portfolio/)** or **[read it all on one page](https://nikhilsainethi.github.io/nikhil-sai-nethi-portfolio/experience/)**

I'm a Software Engineer, AI Infrastructure at Google. This is my portfolio, told as a walk from an old world to a new one. You scroll, and an explorer walks through one place for each part of my career. Every place has a computer that opens what I did there, and the computers get newer along the way.

## The walk

| Place | Part of my career | What opens |
| --- | --- | --- |
| The old forest | VIT, Vellore, 2016 to 2021 | A terminal in the ruins |
| First signal | Nokia, Bangalore, 2020 to 2021 | A field laptop, and a case study at the radio tower |
| Across the ocean | Cal State East Bay, 2022 to 2023 | A notebook on a bench |
| Cargo to the cloud | Verisk, Boston, 2023 | A dock's touch screen, and a case study in the crates |
| The lookout | Moody’s, Charlotte, 2024 to 2026 | A laptop, two case studies and the signal lab |
| Machine city | Google, since September 2026 | A street display, the model lab, the toolkit and certifications |

Then the city's doors open into a data center, and a lift goes up to the roof, where you can get in touch.

Between places the world changes around the explorer, who never stops walking: a liquid reveal, a phone that flips into a boarding pass, a notebook that blows away, falling leaves, a hyperspace tunnel, the doors and the lift. Scrolling back plays all of it backwards.

**Two things to try.** In the signal lab you find out why a service is slow from its metrics, traces and logs. In the model lab you check a hardware model for mistakes and repair it. Both run in your browser on made-up data. They are my own illustrations: they are not connected to Google or any other employer, and do not show how anything there works.

## It works without the show

- **In a hurry:** Skip the walk leads to [one plain page](https://nikhilsainethi.github.io/nikhil-sai-nethi-portfolio/experience/) with everything on it, in light or dark. The map jumps to any place.
- **Less motion:** with Pause motion, or the system's reduced motion setting, the walk becomes a series of still pictures and no film is downloaded. Data saver and browsers without WebGL 2 get the same.
- **No JavaScript:** all the main text and links are still there.
- **Keyboard and screen readers:** everything that opens is a real button with real text, and Escape closes it.
- **Phones** have their own films, framed for a tall screen.
- **Download:** the first screen needs about 2 MB on a laptop and 1 MB on a phone. Films arrive as you scroll. A complete walk is about 66 MB on a laptop and 37 MB on a phone.

## Run it

Node.js 20.19 or newer:

```bash
npm ci
npm run dev
```

Open [localhost:3000](http://localhost:3000). Before a change goes in:

```bash
npm test
npm run lint
npm run build
```

`npm run build` writes the whole site to `out/` as plain files. The site lives under `/nikhil-sai-nethi-portfolio/`, so serve `out/` at that path to try a build. `next start` does not work with a static export.

**Publishing:** every push to `main` is built and published to GitHub Pages by [the workflow](.github/workflows/). It can also be started by hand from the Actions tab.

## How it is made

The places are photorealistic scenes rendered in Blender, saved as numbered pictures. Scrolling chooses the picture. A small Three.js renderer shows it and draws the passages live, with the explorer cut out and laid on top so that nothing ever covers them. The site is Next.js, React and TypeScript, exported as static files.

| Where | What |
| --- | --- |
| `lib/career.ts` | My career as data. Every page reads from here |
| `lib/journey.ts` | The walk as data and arithmetic: which picture belongs to which scroll position |
| `lib/journey-links.ts` | Where each address leads, including those from before the walk |
| `lib/site.ts` | Name, role, addresses and what a shared link shows |
| `components/journey/` | The walk: its page, map, panels, computers and film loading |
| `components/journey/passages/` | One file for each change between places |
| `components/plain/` | The plain page |
| `components/infrastructure/` | The signal lab, the model lab and the older pages at `/projects/`, `/tech-stack/` and `/contact/` |
| `public/journey/` | The finished films |
| `tools/blender/journey/` | The Blender scenes, and [how to render them](tools/blender/journey/README.md) |
| `tools/share-card/` | The picture above. `build.sh` draws it again after a change of role |
| `docs/plans/` | The designs, and why things are the way they are |

`components/portfolio/`, the 3D data center in `components/infrastructure/three/` and its model (`npm run model`) are from earlier versions of the site. No page shows them now.

## Credits

- Plants, buildings, props and skies, down to the explorer's boots, are from [Poly Haven](https://polyhaven.com), which gives them away under CC0. The rest of the explorer, the crowd, the computers and the data center are made with code for this site.
- The lettering is [National Park](https://fonts.google.com/specimen/National+Park), after the signs in American national parks.
- [Transitions.dev](https://transitions.dev/) and [MotionSites](https://motionsites.ai/) informed the older pages.
