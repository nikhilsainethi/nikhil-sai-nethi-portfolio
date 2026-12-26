"""The end of the walk: the roof of the data center after the rain, with the beam rising beside the explorer.

    blender -b --factory-startup -P roof.py -- film wide 0,48,96 24 50

The view is as wide as it was in the core, from the first picture to the last. The beam is in the same spot as
in core.py, because the lift between them never lets it move.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
from datacenter import BEAM_AHEAD, beam, hoop, unlit
from kit import LIB, M, asset, boxes, emit, fog, inst, lamp, lattice, link, panel, reset, screen, smoke, steel, tube, ui, windows, world

args = sys.argv[sys.argv.index("--") + 1:]
scene = reset()
r = random.Random(21)
R = r.uniform
BEAM = BEAM_AHEAD
LIFT = 7.5  # how much of the core's floor shows up here, as a round of dark metal
EDGE = 24.0  # the far parapet

# ---------------------------------------------------------------- the roof, still wet
roof = M("roof")
colour, rough, normal, _ = roof.tex("asphalt_02", .42, box=True, coord="Object", hsv=(.5, .45, .42), bump=.4, normal=.7)
where = roof.n("ShaderNodeNewGeometry")
noise = roof.n("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = .34, 6
roof.lk(where.outputs["Position"], noise.inputs["Vector"])
puddle = roof.n("ShaderNodeMapRange")
puddle.inputs[1].default_value, puddle.inputs[2].default_value = .47, .55
roof.lk(noise.outputs[0], puddle.inputs[0])
shine = roof.n("ShaderNodeMix")
roof.lk(puddle.outputs[0], shine.inputs[0])
shine.inputs[2].default_value, shine.inputs[3].default_value = .02, .38
roof.lk(shine.outputs[0], roof.b.inputs["Roughness"])
level = roof.n("ShaderNodeMix", data_type="VECTOR")
roof.lk(puddle.outputs[0], level.inputs[0])
roof.lk(where.outputs["True Normal"], level.inputs[4])
roof.lk(normal, level.inputs[5])
roof.lk(level.outputs[1], roof.b.inputs["Normal"])
roof.lk(colour, roof.b.inputs["Base Color"])
roof.b.inputs["Specular IOR Level"].default_value = .7
boxes("roof", [(0, 4, -.4, 62, 2 * EDGE - 8, .4)], roof.m)

metal = steel("roof metal", (.11, .12, .135), .42, .12)
plate = steel("plate", (.05, .056, .066), .26, 0)
boxes("parapet", [(0, EDGE, 0, 62, .4, .62), (-31, 4, 0, .4, 2 * EDGE, .62), (31, 4, 0, .4, 2 * EDGE, .62)], metal)
rails = [((x, EDGE, .6), (x, EDGE, 1.35)) for x in range(-30, 31, 2)] + [((-31, EDGE, z), (31, EDGE, z)) for z in (.98, 1.35)]
tube("rails", rails, .028, metal)

# ---------------------------------------------------------------- the beam, as in the core
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=LIFT, depth=.05, location=(BEAM.x, BEAM.y, -.018))
bpy.context.object.data.materials.append(plate)
hoop(BEAM, LIFT, .12, -.02, .05, metal)
hoop(BEAM, LIFT - .16, .05, .004, .012, emit("lift edge", (.34, .80, 1), 4))
beam(BEAM, 900, ((1.5, 330), (6, 420), (15, 600)))

# ---------------------------------------------------------------- what stands on it
aircon = asset("exterior_aircon_unit", "unit$|rusted$")
for x, y, turn, size in ((-9.5, 12.5, .2, 1.7), (-11.9, 12.9, .1, 1.7), (-10.4, 16.2, -.1, 1.7), (15.5, 17.5, 0, 1.7), (17.9, 17.7, .06, 1.7), (20.4, 17.4, -.05, 1.7), (14.6, 8.2, -.5, 1.5)):
    inst(r.choice(aircon), (x, y, 0), (0, 0, turn), size)
# the stair house, its door left open, and a big duct
house = steel("house", (.07, .078, .09), .6, .2)
boxes("house", [(-18.5, 17, 0, 6.2, 5.0, 3.5), (-18.5, 17, 3.5, 6.8, 5.6, .18)], house)
boxes("house door", [(-15.38, 16.2, 0, .04, 1.2, 2.25)], emit("house door", (1, .58, .28), 5))
boxes("house lamp", [(-15.3, 16.2, 2.55, .12, .5, .12)], emit("house lamp", (1, .70, .42), 16))
lamp((-14.7, 16.0, 2.0), 160, (1, .58, .30), .3)
boxes("duct", [(9.5, 21.4, .55, 15, 1.1, .95), (16.9, 19.6, .55, 1.1, 4.4, .95)] + [(x, 21.4, 0, .16, 1.0, .56) for x in (3, 7, 11, 15)], metal)
boxes("duct joints", [(x, 21.4, .52, .07, 1.18, 1.01) for x in range(3, 17, 2)], metal)
vents = [(-6.2, 18.6), (-3.8, 20.2), (12.2, 13.6)]
tube("vents", [((x, y, 0), (x, y, 1.05), .24) for x, y in vents] + [((x, y, 1.05), (x, y, 1.22), .40) for x, y in vents], .24, metal, sides=20)
for i, (x, y) in enumerate(vents):
    smoke(f"steam{i}", (x, y, 1.15), 5.5, .25, 1.7, (1.9, .8), .42, i, up=.022)
tube("pipes", [((-30, 9.4 + .3 * i, .16), (-5.5, 9.4 + .3 * i, .16), .07) for i in range(3)] + [((-5.5, 9.4 + .3 * i, .16), (-5.5, EDGE, .16), .07) for i in range(3)], .07, metal, sides=10)
boxes("pipe feet", [(x, 9.7, 0, .1, .9, .12) for x in range(-29, -5, 3)], metal)
# a mast, with the red lights that keep aircraft away
lattice("mast", (-20.5, 20.5, 0), (-20.5, 20.5, 19), 1.3, .35, 15, metal, .035)
red = emit("red", (1, .10, .06), 30)
for z in (9.6, 19.2):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(-20.5, 20.5, z))
    bpy.context.object.data.materials.append(red)
tube("whips", [((x, 19.5, 3.6), (x + .1, 19.5, 3.6 + h)) for x, h in ((-20.6, 4.2), (-17.2, 3.0), (-16.6, 5.4))], .025, metal)
dish = asset("metal_trash_can", "can$|lid$")
for o in dish:
    inst(o, Vector((-14.4, 13.8, 0)) + o.location - dish[0].location, (0, 0, .4), 1.05)

# ---------------------------------------------------------------- the city
GROUND = -120
WARM, COLD, PINK = (1, .62, .30), (.50, .82, 1), (1, .34, .60)
walls = [windows(f"tower{k}", (.060, .062, .105), lit, st, wx, wz, (.2, .8), (.3, .7), (WARM, COLD, PINK), seed=k + 3)
         for k, (lit, st, wx, wz) in enumerate(((.30, 3.4, 1.6, 3.3), (.46, 2.6, 2.6, 3.6), (.16, 4.2, 1.4, 3.0), (.36, 3.0, 4.2, 3.5), (.24, 3.6, 1.8, 7.0)))]
towers, tops, bulbs, crowns = [[] for _ in walls], [], [], []


def tower(x, y, width, deep, high, turn, k=None):
    """`high` is how far it rises above this roof. Tall ones step in towards the top."""
    k = r.randrange(len(walls)) if k is None else k
    steps = 1 if high < 20 else r.choice((1, 2, 2, 3))
    low, z = GROUND, GROUND
    for i in range(steps):
        z = high - (steps - 1 - i) * R(.10, .2) * (high + 40)
        towers[k].append((x, y, low, width, deep, z - low, turn))
        if r.random() < .10:
            crowns.append((x, y, z - 1.4, width + .5, deep + .5, .6, turn, r.choice((0, 0, 1, 2))))
        low, width, deep = z, width * R(.62, .86), deep * R(.62, .86)
    tops.append((x + R(-.2, .2) * width, y, high, width * R(.3, .6), deep * R(.3, .6), R(2.5, 6), turn))
    if r.random() < (.5 if high > 20 else .14):
        tall = R(10, 30)
        tops.append((x, y, high, .5, .5, tall, turn))
        bulbs.append((x, y, high + tall))


# the near ones are placed by hand: they frame the beam, and leave the sky open around it
for x, y, width, deep, high, turn, k in (
    (-150, 172, 40, 40, 62, .22, 1), (-98, 214, 32, 34, 44, -.10, 0), (-58, 262, 34, 30, 70, .12, 4), (-16, 300, 30, 30, 34, -.2, 2),
    (148, 206, 36, 36, 58, -.16, 0), (196, 214, 40, 40, 96, .1, 1), (112, 330, 34, 34, 72, .25, 3), (-215, 236, 44, 44, 104, .3, 2), (258, 270, 44, 40, 70, 0, 4),
):
    tower(x, y, width, deep, high, turn, k)
for _ in range(980):
    y = 230 + 1500 * r.random() ** 1.25
    x = R(-1.15, 1.25) * y
    tall = R(-70, 2) + (R(10, 95) if r.random() < .36 else 0) * (.7 + .5 * min(1, y / 900))
    if abs(x / y - .27) < .10:
        tall = min(tall, .035 * y)  # the beam stands against the sky
    tower(x, y, R(20, 44), R(20, 44), tall, R(-.4, .4))
for material, list_ in zip(walls, towers):
    unlit(boxes("towers", list_, material))
roofs = M("tops", Roughness=.8)
roofs.b.inputs["Base Color"].default_value = (.016, .019, .03, 1)
boxes("tops", tops, roofs.m)
for k, colour in enumerate((COLD, PINK, (1, .46, .12))):
    unlit(boxes("crowns", [c[:7] for c in crowns if c[7] == k], emit(f"crown{k}", colour, 4)))
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1.0, location=(0, 0, -900))
bulb = unlit(bpy.context.object)
bulb.data.materials.append(red)
for at in bulbs:
    unlit(link(bulb.copy())).location = at

# the street's signs, small from up here
NEON = {
    "hardware": ("<br>".join("HARDWARE"), "#ff2d55", "#12030a", 220, 1300, 150, .98),
    "chips": ("<br>".join("CHIPS"), "#27e0ff", "#02141a", 260, 1080, 190, 1.0),
    "solder": ("<br>".join("SOLDER"), "#ff7a1a", "#160601", 220, 1000, 150, 1.0),
    "late": ("NIGHT<br>SHIFT", "#c06bff", "#0d0418", 640, 440, 170, 1.05),
}


def sign(name, x, y, z, high, turn, strength=8):
    text, colour, back, w, h, size, line = NEON[name]
    page = f'<div style="background:{back};width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:{size}px;line-height:{line};text-align:center;text-shadow:0 0 6px {colour},0 0 22px {colour},0 0 50px {colour}">{text}</div>'
    unlit(panel((x, y, z), (math.pi / 2, 0, turn), high * w / h, high, screen(f"neon-{name}", ui(page, f"sg_{name}", w, h), strength, .3)))


sign("hardware", -146, 150.5, 34, 40, .22, 6)
sign("late", -96, 196, 27, 17, -.10, 6)
sign("chips", 143, 187, 30, 34, -.16, 6)
sign("solder", 180, 194.5, 62, 44, .1, 6)
street = emit("street glow", (1, .42, .42), 1.4)
unlit(boxes("streets", [(R(-1, 1) * y, y, GROUND + 1, R(6, 12), R(60, 160), 1, R(-.5, .5)) for y in (R(180, 1100) for _ in range(60))], street))

# ---------------------------------------------------------------- the explorer, the sky and the haze
figure = film.walker("plain", (.030, .036, .044))
film.walk(args[1], figure, lambda y: film.STRAIGHT * y, lambda x, y: 0.0, opened=lambda i: 1.0)
lights = [lamp((-2.6, -3.0, 3.4), 250, (1, .52, .40), .8, look=(0, 0, 1)), lamp((2.6, -2.4, 3.0), 150, (.45, .82, 1), .7, look=(0, 0, 1))]
film.carry(figure, lights)
sky = world(f"{LIB}/hdri/qwantani_dusk_2_4k.hdr", 200, .05, .06, .75, (.40, .44, 1.05))
# first light, low over the city, where the walk is heading
nodes, links = sky.node_tree.nodes, sky.node_tree.links
way, apart = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeSeparateXYZ")
links.new(way.outputs["Generated"], apart.inputs[0])


def between(value, low, high, at_low, at_high):
    n = nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHERSTEP"
    links.new(value, n.inputs[0])
    for k, v in enumerate((low, high, at_low, at_high)):
        n.inputs[k + 1].default_value = v
    return n.outputs[0]


def times(a, b):
    n = nodes.new("ShaderNodeMath")
    n.operation = "MULTIPLY"
    for i, v in enumerate((a, b)):
        if hasattr(v, "node"):
            links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


end = next(n for n in nodes if n.type == "OUTPUT_WORLD")
for colour, high, strength in (((1, .30, .34), .42, .16), ((1, .52, .22), .15, .30)):
    dawn, add = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeAddShader")
    dawn.inputs[0].default_value = (*colour, 1)
    links.new(times(times(between(apart.outputs[2], 0, high, 1, 0), between(apart.outputs[1], .1, 1, 0, 1)), strength), dawn.inputs[1])
    links.new(end.inputs[0].links[0].from_socket, add.inputs[0])
    links.new(dawn.outputs[0], add.inputs[1])
    links.new(add.outputs[0], end.inputs[0])


def hazy(material, thick=.00105, colour=(.105, .046, .115)):
    """Distance fades things into the sky. Real haze would do it too, but it would also make the whole sky grainy."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    eye, fall, air, mix = (nodes.new(f"ShaderNode{kind}") for kind in ("CameraData", "Math", "Emission", "MixShader"))
    fall.operation = "MULTIPLY"
    fall.inputs[1].default_value = -thick
    power = nodes.new("ShaderNodeMath")
    power.operation = "EXPONENT"
    links.new(eye.outputs["View Distance"], fall.inputs[0])
    links.new(fall.outputs[0], power.inputs[0])
    air.inputs[0].default_value = (*colour, 1)
    links.new(power.outputs[0], mix.inputs[0])
    links.new(air.outputs[0], mix.inputs[1])
    links.new(out.inputs[0].links[0].from_socket, mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])


for m in {m for o in scene.objects if o.name.split(".")[0] in ("towers", "tops", "crowns", "streets") for m in o.data.materials}:
    hazy(m)
print("built", flush=True)
film.run("roof", args[1:], {"beam": (BEAM.x, BEAM.y, 0)}, .45)
