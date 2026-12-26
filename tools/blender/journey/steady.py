"""Take the sparkle out of a film: average each frame with its neighbours, following the motion.

Runs in Blender's own Python, which has numpy and OpenImageIO:

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 steady.py .work/film/forest/wide

Reads 000.png and 000.exr (how far every pixel moves to the previous and next frame), and
writes steady/000.png.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import OpenImageIO as oiio

REACH = 3  # frames on each side
BLEND = (1.0, 0.85, 0.6, 0.4)


def picture(folder, i):
    return oiio.ImageBuf(f"{folder}/{i:03d}.png").get_pixels(oiio.FLOAT)[..., :3]


def motion(folder, i):
    """(to previous, to next), each as (right, down) in pixels."""
    path = f"{folder}/{i:03d}.exr"
    v = {}
    for part in range(oiio.ImageBuf(path).nsubimages):  # Blender keeps each kind of data in its own part
        image = oiio.ImageBuf(path, part, 0)
        for k, name in enumerate(image.spec().channelnames):
            if ".Vector." in name:
                v[name[-1]] = image.get_pixels(oiio.FLOAT)[..., k]
    return np.stack([v["X"], -v["Y"]], -1), np.stack([-v["Z"], v["W"]], -1)


def sample(image, x, y):
    """Bilinear lookup, and whether the point is inside the picture."""
    h, w = image.shape[:2]
    inside = (x >= 0) & (y >= 0) & (x <= w - 1) & (y <= h - 1)
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    top = image[j, i] * (1 - fx) + image[j, i + 1] * fx
    return top * (1 - fy) + (image[j + 1, i] * (1 - fx) + image[j + 1, i + 1] * fx) * fy, inside


def spread(image):
    """Mean and spread of colour in the 3 by 3 pixels around each one."""
    p = np.pad(image, ((1, 1), (1, 1), (0, 0)), "edge")
    h, w = image.shape[:2]
    near = [p[a:a + h, b:b + w] for a in range(3) for b in range(3)]
    mean = sum(near) / 9
    return mean, np.sqrt(np.maximum(0, sum(n * n for n in near) / 9 - mean**2))


def steady(folder, i, frames):
    here = picture(folder, i)
    h, w = here.shape[:2]
    mean, deviation = spread(here)
    low, high = mean - 1.6 * deviation - 0.012, mean + 1.6 * deviation + 0.012
    total, weight = here.copy(), np.ones((h, w, 1), np.float32)
    grid_y, grid_x = np.mgrid[0:h, 0:w].astype(np.float32)
    for way in (0, 1):
        x, y, valid = grid_x.copy(), grid_y.copy(), np.ones((h, w), bool)
        at = i
        for step in range(1, REACH + 1):
            following = at + (1 if way else -1)
            if following not in frames:
                break
            shift, inside = sample(motion(folder, at)[way], x, y)
            x, y, valid = x + shift[..., 0], y + shift[..., 1], valid & inside
            colour, inside = sample(picture(folder, following), x, y)
            valid &= inside
            kept = np.clip(colour, low, high)  # something new here: do not smear the old over it
            trust = np.exp(-(np.abs(colour - kept).max(-1) / 0.03) ** 2) * valid * BLEND[step]
            total += kept * trust[..., None]
            weight += trust[..., None]
            at = following
    return total / weight


def job(args):
    folder, i, frames = args
    out = oiio.ImageBuf(np.ascontiguousarray(steady(folder, i, frames), np.float32))
    out.write(f"{folder}/steady/{i:03d}.png", oiio.UINT8)
    return i


if __name__ == "__main__":
    folder = sys.argv[1].rstrip("/")
    frames = {int(f[:3]) for f in os.listdir(folder) if f.endswith(".png") and f[:3].isdigit() and len(f) == 7}
    os.makedirs(f"{folder}/steady", exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        done = list(pool.map(job, [(folder, i, frames) for i in sorted(frames)]))
    print(f"steadied {len(done)} frames")
