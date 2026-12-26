/**
 * Draws the walk: the film you are in, and between places the passage that turns
 * it into the next one. Pictures are put on the graphics card only when they change.
 */
import { LinearFilter, NoColorSpace, OrthographicCamera, Texture, WebGLRenderer } from "three";
import { fit, type Point, type Size } from "@/lib/journey";
import { doors } from "./passages/doors";
import { hyperspace } from "./passages/hyperspace";
import { leaves } from "./passages/leaves";
import { lift } from "./passages/lift";
import { pages } from "./passages/pages";
import { flip } from "./passages/phone";
import { ripple } from "./passages/ripple";
import { commonUniforms, FIGURE, stage, type Cut, type MakePassage, type Passage, type PassageFrame } from "./passages/stage";

export type FilmPicture = { key: string; image: ImageBitmap };
/** A moment of a film: one picture, or part-way between two neighbours. */
export type Strip = { first: FilmPicture; second: FilmPicture; blend: number };
/** What hangs in the air of a place: the colour of its mist, and how much dust and rain. */
export type Air = { mist: readonly [number, number, number]; dust: number; rain: number };
export type Picture = {
  seconds: number;
  air: Air;
  here: Strip;
  /** How the film sits in a window of another shape. */
  keep: Point;
  /** The next place, while the walk is on its way there. */
  passage?: PassageFrame & { place: number; there: Strip };
};
export type JourneyRenderer = ReturnType<typeof createRenderer>;

/** What turns each scene into the next. */
const PASSAGES: MakePassage[] = [ripple, flip, pages, leaves, hyperspace, doors, lift];

/** A film picture is 1600 wide, so a bigger canvas would only sharpen the edges in the passages. */
const MOST_PIXELS = 2_400_000;

const plain = /* glsl */ `
in vec2 screen;
out vec4 colour;
void main() { colour = vec4(here(screen) + breathe(vec2(screen.x * aspect, screen.y)), 1.); }`;

function pictureTexture() {
  const texture = new Texture();
  texture.colorSpace = NoColorSpace; // the picture is already as it should look
  texture.generateMipmaps = false;
  texture.minFilter = texture.magFilter = LinearFilter;
  texture.flipY = false;
  return texture;
}

/** Reuses the texture's memory while the size stays the same. The old picture may be closed by now, and then says it is 0 by 0. */
function put(texture: Texture, image: ImageBitmap) {
  const size = `${image.width}x${image.height}`;
  if (texture.name && texture.name !== size) texture.dispose();
  texture.name = size;
  texture.image = image;
  texture.needsUpdate = true;
}

export function createRenderer(canvas: HTMLCanvasElement, onLost: () => void) {
  const renderer = new WebGLRenderer({ canvas, antialias: false, alpha: false, depth: true, stencil: false, powerPreference: "high-performance" });
  const slots = [0, 1, 2, 3].map(() => ({ key: "", texture: pictureTexture() }));
  const textures = slots.map((slot) => slot.texture) as [Texture, Texture, Texture, Texture];
  const figure = pictureTexture();
  const common = commonUniforms(textures, figure);
  const film = stage(common, [{ fragment: plain, order: 0 }], null);
  const passages = new Map<number, Passage>();
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
  let view: Size = { width: 1, height: 1 };

  const lost = (event: Event) => {
    event.preventDefault();
    onLost();
  };
  canvas.addEventListener("webglcontextlost", lost);

  const passage = (place: number) => {
    const known = passages.get(place);
    if (known) return known;
    const made = PASSAGES[place](common);
    passages.set(place, made);
    return made;
  };

  const crop = (size: Size, keep: Point) => {
    const { left, top, width, height } = fit(size, keep, view);
    common.crop.value.set(view.width / width, view.height / height, -left / width, -top / height);
  };

  /** Puts pictures on the graphics card, leaving alone the ones that are already there. */
  const load = (pictures: FilmPicture[]) => {
    const wanted = new Set(pictures.map(({ key }) => key));
    return pictures.map(({ key, image }) => {
      const ready = slots.find((slot) => slot.key === key);
      if (ready) return ready.texture;
      const slot = slots.find((candidate) => !wanted.has(candidate.key))!;
      put(slot.texture, image);
      slot.key = key;
      return slot.texture;
    });
  };

  return {
    resize(size: Size) {
      view = size;
      const wanted = Math.min(window.devicePixelRatio || 1, 2);
      const ratio = Math.min(wanted, Math.sqrt(MOST_PIXELS / Math.max(1, size.width * size.height)));
      renderer.setPixelRatio(ratio);
      renderer.setSize(size.width, size.height, false);
      common.aspect.value = size.width / size.height;
      common.pixel.value = 1 / (size.height * ratio);
      common.window_.value.set(canvas.width, canvas.height);
    },
    /** The explorer cut out of the steps two places share, or nothing while it is on its way. */
    explorer(image: ImageBitmap | null, cut: Cut) {
      if (image) put(figure, image);
      common.hasFigure.value = Number(image !== null);
      common.figureBox.value.set(...FIGURE[cut].box);
      common.body.value.set(...FIGURE[cut].body);
    },
    /** Gets the way out of a place ready before it is needed, so that walking into it does not catch. */
    prepare(place: number) {
      if (PASSAGES[place] && !passages.has(place)) renderer.compile(passage(place).scene, camera);
    },
    draw({ seconds, air, here, keep, passage: going }: Picture) {
      const pictures = [here.first, here.second, ...(going ? [going.there.first, going.there.second] : [])];
      const [here0, here1, there0 = here0, there1 = here1] = load(pictures);
      common.here0.value = here0;
      common.here1.value = here1;
      common.there0.value = there0;
      common.there1.value = there1;
      common.hereBlend.value = here.blend;
      common.thereBlend.value = going?.there.blend ?? 0;
      crop(here.first.image, keep);
      common.time.value = seconds;
      common.mist.value.set(...air.mist);
      common.dust.value = air.dust;
      common.rain.value = air.rain;
      if (!going) {
        renderer.render(film.scene, camera);
        return;
      }
      common.progress.value = going.progress;
      common.stride.value = going.step;
      common.touch.value.set(going.touch.x, going.touch.y, going.touch.strength);
      common.origin.value.set(going.origin.x, going.origin.y);
      common.ahead.value.set(going.ahead.x, going.ahead.y);
      const drawn = passage(going.place);
      drawn.update(going);
      renderer.render(drawn.scene, camera);
    },
    dispose() {
      canvas.removeEventListener("webglcontextlost", lost);
      [...textures, figure].forEach((texture) => texture.dispose());
      passages.forEach((made) => made.dispose());
      film.dispose();
      renderer.dispose();
    },
  };
}
