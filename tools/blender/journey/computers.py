"""The computer in each place. Each one is newer than the last, and opens the work done there.

The forest's old television is in forest.py. The screens are real web pages, so the words are sharp.
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from kit import M, boxes, lamp, link, screen, ui

MONO = "font-family:Menlo,monospace"


def paint(name, colour, rough=0.5, metal=0.0):
    m = M(name, Roughness=rough, Metallic=metal)
    m.b.inputs["Base Color"].default_value = (*colour, 1)
    return m.m


def box(name, size, middle, material, bevel=0.0, parent=None):
    """A box with softened edges, given by its size and its middle."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.data.transform(Matrix.Diagonal((*size, 1)))
    o.location = middle
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 3
    o.parent = parent
    return o


def face(name, page, width, height, pixels, strength, parent, middle, turn):
    """A lit screen showing a web page."""
    across = 1200
    picture = ui(page, name, across, round(across * height / width))
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    o.name, o.parent = name, parent
    o.data.transform(Matrix.Diagonal((width, height, 1, 1)))
    o.location, o.rotation_euler = middle, turn
    o.data.materials.append(screen(name, picture, strength, 0.15))
    return o


def holder(name, where, turn):
    e = link(bpy.data.objects.new(name, None))
    e.location, e.rotation_euler = where, (0, 0, turn)
    return e


def glow(parent, where, power, colour, size=0.15):
    """The light a screen throws on what is in front of it."""
    o = lamp((0, 0, 0), power, colour, size)
    o.visible_glossy = False  # its own reflection would sit in the glass as a bright spot
    o.parent, o.location = parent, where
    return o


def console(title, place, when, colour, back, size=1.0):
    """What is on a screen: large enough to read from the path."""
    bars = "".join(f'<i style="display:block;height:30px;margin-top:34px;width:{w}%;background:{colour};opacity:.55"></i>' for w in (92, 70, 84, 48))
    return (
        f'<div style="{MONO};width:100%;height:100%;padding:64px 70px;background:{back};color:{colour}">'
        f'<div style="font:800 {round(150 * size)}px/1 Helvetica Neue,Arial;color:#fff">{title}</div>'
        f'<div style="font-size:{round(56 * size)}px;margin-top:34px">{place}<br>{when}</div>{bars}</div>'
    )


def poster(title, role, when, colour, back):
    """The same for a screen taller than it is wide, over a wall of blinking racks."""
    lights = "".join(
        f'<i style="width:44px;height:44px;border-radius:8px;background:{colour};opacity:{(0.12, 0.2, 0.9, 0.3, 0.55)[(i * i * 7 + i * 3) % 5]}"></i>' for i in range(14 * 11)
    )
    return (
        f'<div style="width:100%;height:100%;padding:120px 95px;background:{back};color:#fff;font-family:Helvetica Neue,Arial">'
        f'<div style="font-weight:800;font-size:300px;line-height:1">{title}</div>'
        f'<div style="font-weight:700;font-size:122px;line-height:1.12;margin-top:60px;color:{colour}">{role}</div>'
        f'<div style="font-size:84px;margin-top:44px">{when}</div>'
        f'<div style="display:grid;grid-template-columns:repeat(11,44px);gap:49px 52px;margin-top:130px">{lights}</div></div>'
    )


def on_top(o, x, y, reach=0.14):
    """The height of the top of an object above a point."""
    bpy.context.view_layer.update()
    corners = (o.matrix_world @ v.co for v in o.data.vertices)
    return max((c.z for c in corners if math.hypot(c.x - x, c.y - y) < reach), default=o.location.z)


def bench(name, where, turn):
    """A plain wooden bench with steel legs. Returns the height of its seat."""
    e = holder(name, where, turn)
    wood = M(f"{name}-wood")
    c, r, n, _ = wood.tex("brown_planks_05", 0.8, box=True, coord="Object", bump=0.4, hsv=(0.5, 0.85, 1.0))
    wood.use(c, r, n)
    steel_ = paint(f"{name}-steel", (0.05, 0.055, 0.06), 0.45, 0.8)
    for i in range(4):
        box("slat", (1.55, 0.105, 0.045), (0, (i - 1.5) * 0.122, 0.45), wood.m, 0.007, e)
    for s in (-0.6, 0.6):
        box("leg", (0.05, 0.44, 0.03), (s, 0, 0.412), steel_, 0.004, e)
        for t in (-0.2, 0.2):
            box("leg", (0.05, 0.05, 0.55), (s, t, 0.14), steel_, 0.004, e)
    return where[2] + 0.4725


def laptop(name, where, turn, page, strength, colour, light, rugged=False, scale=1.0):
    """Open and facing -Y when `turn` is 0. Returns the middle of its screen."""
    e = holder(name, where, turn)
    e.scale = (scale,) * 3
    wide, deep, thick = (0.37, 0.27, 0.034) if rugged else (0.35, 0.24, 0.014)
    body = paint(f"{name}-body", (0.035, 0.04, 0.035) if rugged else (0.42, 0.43, 0.45), 0.55 if rugged else 0.32, 0.1 if rugged else 0.9)
    keys = paint(f"{name}-keys", (0.012, 0.012, 0.014), 0.6)
    box("base", (wide, deep, thick), (0, 0, thick / 2), body, 0.006 if rugged else 0.003, e)
    for row in range(5):
        for column in range(12):
            box("key", (wide * 0.066, deep * 0.095, 0.005), ((column - 5.5) * wide * 0.076, deep * (0.36 - row * 0.115), thick + 0.002), keys, 0, e)
    lean = math.radians(14)
    lid = link(bpy.data.objects.new("lid", None))
    lid.parent, lid.location, lid.rotation_euler = e, (0, deep / 2, thick), (-lean, 0, 0)
    tall = deep * 0.98
    box("back", (wide, 0.022 if rugged else 0.008, tall), (0, 0.014 if rugged else 0.006, tall / 2), body, 0.006 if rugged else 0.003, lid)
    shown = face(f"{name}-screen", page, wide * 0.9, tall * 0.86, 1200, strength, lid, (0, 0.0015, tall * 0.52), (math.pi / 2, 0, 0))
    if rugged:
        for s in (-1, 1):
            box("bumper", (0.03, 0.045, tall * 1.03), (s * wide / 2, 0.012, tall / 2), keys, 0.008, lid)
        box("handle", (wide * 0.5, 0.03, 0.016), (0, -deep / 2 - 0.028, thick / 2), keys, 0.006, e)
    glow(e, (0, -0.32, 0.25), light, colour)
    bpy.context.view_layer.update()
    return shown.matrix_world.translation.copy()


def post(name, where, turn, page, strength, colour, light):
    """A weatherproof touch screen on a steel post, for a dock."""
    e = holder(name, where, turn)
    grey, dark = paint(f"{name}-steel", (0.16, 0.18, 0.2), 0.42, 0.8), paint(f"{name}-dark", (0.012, 0.014, 0.018), 0.5)
    yellow = paint(f"{name}-yellow", (0.55, 0.30, 0.02), 0.5)
    box("foot", (0.34, 0.34, 0.03), (0, 0, 0.015), grey, 0.005, e)
    box("post", (0.10, 0.10, 0.98), (0, 0.03, 0.5), grey, 0.008, e)
    box("band", (0.106, 0.106, 0.09), (0, 0.03, 0.62), yellow, 0.004, e)
    head = link(bpy.data.objects.new("head", None))
    head.parent, head.location, head.rotation_euler = e, (0, 0, 1.24), (math.radians(-12), 0, 0)
    box("case", (0.76, 0.09, 0.54), (0, 0.05, 0), dark, 0.018, head)
    box("hood", (0.80, 0.17, 0.018), (0, -0.02, 0.285), grey, 0.005, head)
    shown = face(f"{name}-screen", page, 0.68, 0.46, 1200, strength, head, (0, 0.003, -0.005), (math.pi / 2, 0, 0))
    glow(e, (0, -0.45, 1.25), light, colour)
    bpy.context.view_layer.update()
    return shown.matrix_world.translation.copy()


def kiosk(name, where, turn, page, strength, colour, light):
    """A tall sheet of lit glass standing in the street."""
    e = holder(name, where, turn)
    frame = paint(f"{name}-frame", (0.02, 0.022, 0.028), 0.25, 0.9)
    box("foot", (1.12, 0.42, 0.10), (0, 0.02, 0.05), frame, 0.015, e)
    box("slab", (1.02, 0.085, 2.02), (0, 0.045, 1.10), frame, 0.02, e)
    shown = face(f"{name}-screen", page, 0.94, 1.86, 1200, strength, e, (0, 0.0015, 1.12), (math.pi / 2, 0, 0))
    glow(e, (0, -0.6, 1.2), light, colour, 0.4)
    bpy.context.view_layer.update()
    return shown.matrix_world.translation.copy()
