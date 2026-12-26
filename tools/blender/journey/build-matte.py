"""Pack the cut-outs from matte.py into one picture per shape and hold, for the page's passages.

    /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 build-matte.py

25 cells, five to a row: one for each frame the two places share. Red is the explorer in the place they leave,
green in the place they reach. The box each cell covers is in components/journey/passages/stage.ts.
"""
import os
import subprocess

import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/../../../public/journey/explorer"
BOX = {  # left, top, width, height in the film
    "wide": (568, 488, 296, 392),
    "tall": (76, 672, 248, 344),
    "wide-open": (640, 576, 200, 288),
    "tall-open": (140, 656, 192, 272),
}
os.makedirs(OUT, exist_ok=True)
for cut, (left, top, width, height) in BOX.items():
    shape, _, view = cut.partition("-")
    for hold in [view] if view else ["plain", "phone"]:
        sheet = np.zeros((height * 5, width * 5, 3), np.float32)
        for step in range(25):
            for channel, name in enumerate(("leaving", "arriving")):
                picture = oiio.ImageBuf(f"{HERE}/.work/film/_matte/{shape}-{hold}/{name}-{step:02d}.png").get_pixels(oiio.FLOAT)[..., 3]
                inside = picture[top:top + height, left:left + width]
                assert abs(picture.sum() - inside.sum()) < 1, (shape, hold, name, step, "sticks out of the box")
                y, x = step // 5 * height, step % 5 * width
                sheet[y:y + height, x:x + width, channel] = np.round(np.clip(inside * 1.15 - 0.1, 0, 1) * 16) / 16  # a hair tighter than the figure
        path = f"{HERE}/.work/film/_matte/{shape}-{hold}.png"
        buffer = oiio.ImageBuf(oiio.ImageSpec(width * 5, height * 5, 3, oiio.UINT8))
        buffer.set_pixels(oiio.ROI(), sheet)
        buffer.write(path)
        subprocess.run(["cwebp", "-quiet", "-lossless", "-z", "9", path, "-o", f"{OUT}/{shape}-{hold}.webp"], check=True)
