"""The explorer cut out of the two steps that neighbouring places share, so a passage can happen behind them.

    blender -b --factory-startup -P matte.py -- wide plain
    blender -b --factory-startup -P matte.py -- tall phone      what the explorer holds in the place they leave
    blender -b --factory-startup -P matte.py -- wide open       for the lift from the core to the roof, where the view is wider

The explorer walks the same way in every place, so one cut-out fits every film. White is explorer. Each picture
covers the last steps of one film and the first steps of the next, whose scarf and coat swing a little differently.
Frames go to .work/film/_matte/<shape>-<hold>/; build-matte.sh packs them for the page.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
from kit import ROOT, cycles, reset

shape, hold = sys.argv[sys.argv.index("--") + 1:]
scene = reset()
cycles(*film.SHAPES[shape]["size"], 12)
scene = bpy.context.scene
scene.cycles.use_denoising = False
scene.cycles.max_bounces = scene.cycles.diffuse_bounces = scene.cycles.glossy_bounces = 0
scene.render.film_transparent = True
scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"

folder = f"{ROOT}/film/_matte/{shape}-{hold}"
os.makedirs(folder, exist_ok=True)
figures = {}
for name, held, start in (("leaving", "phone" if hold == "phone" else "plain", film.PLACE_LAST - film.SHARED), ("arriving", "plain", 0)):
    before = set(scene.objects)
    figure = film.walker(held)
    figures[name] = (figure, start, set(scene.objects) - before)
for name, (figure, start, parts) in figures.items():
    for _, _, others in figures.values():
        for o in others:
            if o.name.split(".")[0] != "body":
                o.hide_render = others is not parts
    film.walk(shape, figure, lambda y: film.STRAIGHT * y, lambda x, y: 0.0, opened=(lambda i: 1.0) if hold == "open" else None)
    scene.camera.data.dof.use_dof = False
    for step in range(film.SHARED + 1):
        path = f"{folder}/{name}-{step:02d}.png"
        if os.path.exists(path):
            continue
        scene.frame_set(start + step)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
