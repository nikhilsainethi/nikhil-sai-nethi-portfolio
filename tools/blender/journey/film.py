"""Moving shots: the explorer walks, the camera glides along at a fixed distance.

A scene calls `film.run(...)` when its first argument is `film`:

    blender -b --factory-startup -P forest.py -- film wide 0-96 64
    blender -b --factory-startup -P forest.py -- film tall 0,12,24 64 50      last number: size in percent

Frames go to .work/film/<place>/<shape>/000.png, and the screen positions of things the page
can open go to .work/film/<place>/<shape>.json. Frames that exist are skipped, so a stopped
render carries on where it left off.
"""
import json
import math
import os
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

import gait
from kit import ROOT, camera, cycles

SHAPES = {
    #        last frame, size, lens, how far the camera turns right (metres at the look point),
    #        and for the end of the walk, where the view opens up: its lens, and how far up it looks
    "wide": dict(last=96, size=(1600, 900), lens=35, turn=0.0, open=(23, 1.55)),
    "tall": dict(last=60, size=(720, 1280), lens=38, turn=0.75, open=(28, 0.34)),
}
CAMERA, LOOK, LOOK_UP = Vector((-0.5, -7.5, 1.38)), Vector((0.62, 4.0, 1.93)), 0.32
SPEED = gait.STEP / gait.STEP_FRAMES


def walker(hold, coat=None):
    """The walking explorer from walk.py. Move the returned object along the ground."""
    with bpy.data.libraries.load(f"{ROOT}/explorer/{hold}/walker.blend") as (a, b):
        b.objects = list(a.objects)
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o)
        if o.name.split(".")[0] == "body":
            o.hide_render = True
    if coat:
        for m in bpy.data.materials:
            if m.name.startswith("coat"):
                for n in m.node_tree.nodes:
                    if n.label == "tint":
                        n.inputs[7].default_value = (*coat, 1)
    return next(o for o in b.objects if o.name.split(".")[0] == "walker")


def route(path, height, start, last):
    """Where the explorer stands on each frame: (x, y, z, heading), at an even walking speed."""
    y, places = start, []
    for _ in range(last + 1):
        slope = (path(y + 0.05) - path(y - 0.05)) / 0.1
        places.append((path(y), y, height(path(y), y), -math.atan(slope)))
        y += SPEED * math.cos(math.atan(slope))
    return places


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# Every place after the forest is eight steps long, in both shapes. The last two steps in one place
# and the first two in the next are the same two steps, so the page can change the world around the
# explorer while they walk. Both feet land together only because every film starts on the same foot.
PLACE_LAST, SHARED = 96, 24
STRAIGHT = math.tan(math.radians(3.3))  # the way the explorer faces where two places meet


def along(path, length):
    """`path`, from x = 0, but starting and ending in the direction every place shares."""
    step, count = 0.02, int(length / 0.02) + 60
    x, points = 0.0, []
    for i in range(count):
        y = i * step
        points.append(x)
        turn = smooth(y / 1.6) * smooth((length - y) / 1.6)
        x += step * (STRAIGHT + ((path(y + 0.01) - path(y - 0.01)) / 0.02 - STRAIGHT) * turn)

    def at(y):
        if y <= 0:
            return STRAIGHT * y
        i = min(count - 2, int(y / step))
        return points[i] + (points[i + 1] - points[i]) * (y / step - i)

    return at


def walk(shape, figure, path, height, opened=None):
    """Walk through a place after the forest: the camera already looks up a little, and stays that way.

    `opened` says for each frame how far the view has opened up, from 0 to 1. Only the data center does that.
    """
    shot(shape, route(along(path, SPEED * PLACE_LAST), height, 0.0, PLACE_LAST), figure, up=1.0, opened=opened)
    bpy.context.scene.frame_set(0)
    return 0, PLACE_LAST


def key(o, name, values, first=0):
    """Give a property one value a frame."""
    for i, value in enumerate(values):
        setattr(o, name, value)
        o.keyframe_insert(name, frame=first + i)


def carry(o, parts):
    """Hang things that were placed in the world on something that moves."""
    bpy.context.view_layer.update()
    for part in parts:
        there = o.matrix_world.inverted() @ part.matrix_world
        part.parent, part.matrix_parent_inverse, part.matrix_basis = o, Matrix(), there


def shot(shape, places, figure, first=0, up=None, opened=None):
    """Key the figure and a camera that keeps it in the same part of the picture.

    `first` is the moment of the walk the film starts on. The tall film of the forest is shorter, so it
    starts later and ends on the same foot as the wide one. `up` keeps the camera's tilt fixed.
    """
    spec, scene = SHAPES[shape], bpy.context.scene
    last = len(places) - 1
    cam = camera(CAMERA, LOOK, spec["lens"], 2.8, 7.6)
    cam.data.sensor_fit = "HORIZONTAL" if shape == "wide" else "VERTICAL"
    cam.data.sensor_width, cam.data.sensor_height = 36, 36
    for i, (x, y, z, heading) in enumerate(places):
        figure.location, figure.rotation_euler = (x, y, z), (0, 0, heading)
        near = [p[2] for p in places[max(0, i - 14):i + 15]]
        ground = Vector((x, y, sum(near) / len(near)))
        rise = LOOK_UP * (smooth((i / last - 0.5) / 0.5) if up is None else up)
        if opened:
            lens, high = spec["open"]
            rise += (high - rise) * opened(i)
            cam.data.lens = spec["lens"] + (lens - spec["lens"]) * opened(i)
            cam.data.keyframe_insert("lens", frame=first + i)
        look = LOOK + Vector((spec["turn"], 0, rise))
        cam.location = CAMERA + ground
        cam.rotation_euler = (look - CAMERA).to_track_quat("-Z", "Y").to_euler()
        for o in (figure, cam):
            o.keyframe_insert("location", frame=first + i)
            o.keyframe_insert("rotation_euler", frame=first + i)
    scene.frame_start, scene.frame_end = first, first + last
    return cam


def frames(text):
    if "-" in text:
        a, b = map(int, text.split("-"))
        return list(range(a, b + 1))
    return [int(n) for n in text.split(",")]


def render(path):
    """A 16-bit picture at `path`, and how far each pixel moves in an .exr beside it."""
    scene = bpy.context.scene
    save = scene.render.image_settings
    save.media_type = "MULTI_LAYER_IMAGE"
    save.file_format, save.color_depth, save.exr_codec = "OPEN_EXR_MULTILAYER", "16", "ZIP"
    scene.render.filepath = path[:-4] + ".exr"
    bpy.ops.render.render(write_still=True)
    save.media_type = "IMAGE"
    save.file_format, save.color_mode, save.color_depth = "PNG", "RGB", "16"
    bpy.data.images["Render Result"].save_render(path + ".part.png", scene=scene)
    os.rename(path + ".part.png", path)


def run(place, args, track, exposure=0.0, first=0, volume_bounces=1):
    """Render the frames asked for. `track` maps a name to the world position the page follows: a point, or an object that moves."""
    shape, wanted, samples = args[0], frames(args[1]), int(args[2])
    percent = int(args[3]) if len(args) > 3 else 100
    scene, spec, t0 = bpy.context.scene, SHAPES[shape], time.time()
    cycles(*spec["size"], samples, scale=percent)
    scene.cycles.volume_bounces = volume_bounces
    scene.render.use_persistent_data = True
    scene.cycles.use_animated_seed = True
    scene.view_settings.exposure += exposure
    folder = f"{ROOT}/film/{place}/{shape}" + ("" if percent == 100 else f"-{percent}")
    os.makedirs(folder, exist_ok=True)
    seen = {name: [] for name in track}
    for i in range(scene.frame_end - scene.frame_start + 1):
        scene.frame_set(first + i)
        for name, point in track.items():
            at = point.matrix_world.translation if hasattr(point, "matrix_world") else Vector(point)
            x, y, depth = world_to_camera_view(scene, scene.camera, at)
            seen[name].append([round(x, 4), round(1 - y, 4), int(depth > 0 and 0.02 < x < 0.98 and 0.02 < y < 0.98)])
    with open(f"{ROOT}/film/{place}/{shape}.json", "w") as f:
        json.dump(seen, f)
    bpy.context.view_layer.use_pass_vector = True  # steady.py follows each pixel with this
    for i in wanted:
        path = f"{folder}/{i:03d}.png"
        if os.path.exists(path):
            continue
        t = time.time()
        scene.frame_set(first + i)
        render(path)
        print(f"frame {shape} {i} {time.time() - t:.1f}s, {time.time() - t0:.0f}s in all", flush=True)
