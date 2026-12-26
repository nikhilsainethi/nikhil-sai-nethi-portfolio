"""Inside the data center: an aisle of servers opens onto the core, a silo of them around a beam of light.

    blender -b --factory-startup -P core.py -- film wide 0,48,96 24 50

The floor is a lift. At the end of this film it starts to rise, and the page takes over: it slides the walls
down past the explorer until the roof arrives (components/journey/passages/lift.ts). That works because the
walls are a true cylinder with floors exactly `TIER` apart, so keep BEAM, RADIUS and TIER the same in both.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
from datacenter import BEAM_AHEAD, beam, hoop, unlit
from kit import M, boxes, crowd, emit, fog, lamp, link, reset, screen, steel, tube, ui

args = sys.argv[sys.argv.index("--") + 1:]
scene = reset()
r = random.Random(12)

LIFTS = film.PLACE_LAST - film.SHARED
START = Vector((film.STRAIGHT * film.SPEED * LIFTS * math.cos(math.atan(film.STRAIGHT)), film.SPEED * LIFTS * math.cos(math.atan(film.STRAIGHT))))
BEAM = START + BEAM_AHEAD
RADIUS, TIER, TIERS = 18.4, 3.0, 13
DOOR_Y = -2.3  # where the aisle ends: behind the camera's view by the time the lift starts
AISLE, CEILING = 1.6, 2.95

frame_metal = steel("rack-metal", (.05, .056, .066), .4, 0)
dark = M("rack-dark", Roughness=.55, Metallic=.6)
dark.b.inputs["Base Color"].default_value = (.014, .016, .021, 1)
LEDS = [("cyan", (.06, .62, 1)), ("white", (.55, .82, 1)), ("green", (.10, 1, .50)), ("amber", (1, .42, .06)), ("pink", (1, .12, .42))]


def led_materials(strength):
    made = [emit(f"led-{name}", colour, strength) for name, colour in LEDS]
    for m in made:
        m.cycles.emission_sampling = "NONE"  # thousands of them: they are seen, but do not light the room
    return made


def rack(seed, width, height, depth, units, light, rows, materials):
    """One cabinet, front facing -Y, origin at the middle of its foot. Its lamps are `light` big, in `rows` columns."""
    q = random.Random(seed)
    parts = [[] for _ in range(2 + len(LEDS))]
    half, post = width / 2, .035 * width / .6
    solid = lambda k, x0, x1, z0, z1, y0, y1: parts[k].append((x0, x1, z0, z1, y0, y1))
    for side in (-1, 1):
        solid(0, *sorted((side * half, side * (half - post))), 0, height, -.03, depth)
    solid(0, -half, half, 0, .06, -.03, depth)
    solid(0, -half, half, height - .07, height, -.03, depth)
    solid(1, -half + post, half - post, .06, height - .07, .06, depth - .05)
    unit = (height - .14) / units
    inside = width - 2 * post - .06
    columns = [(q.random() * .16, 2)] + [(q.uniform(.22, .92), q.choices((0, 1, 3, 4), (.62, .26, .07, .05))[0]) for _ in range(rows - 1)]
    busy = q.uniform(.45, .85)
    for i in range(units):
        z = .07 + i * unit
        solid(q.choice((0, 1, 1)), -half + post + .01, half - post - .01, z + .005, z + unit - .008, .002 + q.random() * .02, .07)
        for across, colour in columns:
            if q.random() > busy:
                continue
            x = -half + post + .03 + across * (inside - light[0])
            up = z + unit * .42
            solid(2 + colour, x, x + light[0] * (3 if colour == 1 and q.random() < .3 else 1), up, up + light[1], -.004, .012)
    points, faces, slots = [], [], []
    for k, boxes_ in enumerate(parts):
        for x0, x1, z0, z1, y0, y1 in boxes_:
            n = len(points)
            points += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            faces += [(n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7), (n + 4, n + 5, n + 6, n + 7)]
            slots += [k] * 5
    mesh = bpy.data.meshes.new("rack")
    mesh.from_pydata(points, [], faces)
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", slots)
    return mesh


def put(mesh, x, y, z, turn):
    o = link(bpy.data.objects.new("rack", mesh))
    o.location, o.rotation_euler = (x, y, z), (0, 0, turn)
    o.visible_volume_scatter = False
    return o


# ---------------------------------------------------------------- the aisle
near = [rack(s, .74, 2.68, 1.05, 22, (.012, .010), 5, [frame_metal, dark.m, *led_materials(20)]) for s in range(6)]
count = 17
for i in range(count):
    y = DOOR_Y - .42 - i * .76
    for side in (-1, 1):
        put(r.choice(near), side * AISLE, y, 0, math.pi / 2 * -side)
ceiling = steel("ceiling", (.06, .066, .075), .45, 0)
length = count * .76 + .2
boxes("ceiling", [(0, DOOR_Y - length / 2, CEILING, 5.6, length, .12)], ceiling)
boxes("aisle lights", [(0, DOOR_Y - .9 - i * 1.9, CEILING - .05, 1.05, .30, .04) for i in range(7)], emit("aisle light", (.62, .88, 1), 6))
boxes("tray", [(s * 1.12, DOOR_Y - length / 2, CEILING - .30, .30, length, .05) for s in (-1, 1)], ceiling)
cables = [M(f"cable{i}", Roughness=.5) for i in range(3)]
for m, colour in zip(cables, ((.02, .20, .42), (.42, .05, .16), (.03, .035, .04))):
    m.b.inputs["Base Color"].default_value = (*colour, 1)
for i in range(18):
    x = (-1 if i % 2 else 1) * (1.0 + .014 * i)
    at = lambda y: (x + .025 * math.sin(y * .9 + i), y, CEILING - .235 + .018 * math.sin(y * 1.7 + i))
    ys = [DOOR_Y - .1 - .6 * k for k in range(int(length / .6))]
    tube("cables", [(at(a), at(b)) for a, b in zip(ys, ys[1:])], .013, cables[i % 3].m)

# ---------------------------------------------------------------- the silo
# Over the way in the wall is open to the top, or the first floor would hide the rest of them from the explorer.
SLOT = (math.atan2(0 - BEAM.x, DOOR_Y - BEAM.y), math.radians(19))  # clockwise from +Y, and half its width
over_door = lambda angle: abs((angle - SLOT[0] + math.pi) % (2 * math.pi) - math.pi) < SLOT[1]
round_ = lambda angle, radius, z=0.0: (BEAM.x + math.sin(angle) * radius, BEAM.y + math.cos(angle) * radius, z)
far = [rack(40 + s, .80, 2.52, .7, 14, (.055, .036), 4, [frame_metal, dark.m, *led_materials(9)]) for s in range(8)]
AROUND, RIB = 128, 16  # one place in sixteen is a pillar
CHARTS = {
    "a": ("#ff5aa8", "#2a0a24"),
    "b": ("#7df4ff", "#06202c"),
    "c": ("#a98bff", "#130c30"),
}


def chart(name, colour, back, seed):
    q = random.Random(seed)
    bars = "".join(f'<i style="height:{q.randint(12, 96)}%"></i>' for _ in range(9))
    lines = "".join(f'<b style="width:{q.randint(30, 100)}%"></b>' for _ in range(7))
    page = f"""<style>body{{background:{back};color:{colour};padding:26px;display:flex;flex-direction:column;gap:22px}}
    .bars{{display:flex;align-items:flex-end;gap:9px;height:300px}} i{{flex:1;background:{colour}}} b{{display:block;height:15px;margin:0 0 17px;background:{colour};opacity:.62}}
    svg{{width:100%;height:190px}}</style>
    <svg viewBox="0 0 100 50" preserveAspectRatio="none"><polyline fill="none" stroke="{colour}" stroke-width="2.6" points="{" ".join(f"{k * 10},{q.randint(6, 44)}" for k in range(11))}"/></svg>
    <div class="bars">{bars}</div><div>{lines}</div>"""
    return screen(f"chart-{name}", ui(page, f"core-{name}", 320, 900), 3.2)


charts = [chart(name, *look, i) for i, (name, look) in enumerate(CHARTS.items())]
board = bpy.data.meshes.new("board")
board.from_pydata([(-.37, -.02, .10), (.37, -.02, .10), (.37, -.02, 2.42), (-.37, -.02, 2.42)], [], [(0, 1, 2, 3)])
board.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
boards = []
for m in charts:
    b = board.copy()
    b.materials.append(m)
    boards.append(b)

for tier in range(TIERS):
    for i in range(AROUND):
        angle = 2 * math.pi * i / AROUND
        x, y, _ = round_(angle, RADIUS)
        if tier == 0 and y < BEAM.y and abs(x) < 2.5:
            continue  # the way in
        if i % RIB == 0 or (tier and over_door(angle)):
            continue
        turn = -angle
        put(r.choice(far), x, y, tier * TIER + .14, turn)
        if tier and r.random() < .035:
            put(r.choice(boards), *round_(angle, RADIUS - .03)[:2], tier * TIER + .14, turn)


deck = steel("deck", (.075, .084, .097), .42, 0)
light = emit("ring light", (.34, .80, 1), 5.5)
soft = emit("ring light under", (.40, .80, 1), 3)
for tier in range(1, TIERS + 1):
    z = tier * TIER
    hoop(BEAM, RADIUS - 1.05, 2.1, z - .16, .16, deck, SLOT)
    hoop(BEAM, RADIUS - 1.09, .04, z - .12, .06, light, SLOT).visible_volume_scatter = False
    hoop(BEAM, RADIUS - .42, .10, z - .185, .02, soft, SLOT).visible_volume_scatter = False  # shines down the fronts
    for up in (.52, 1.02):
        hoop(BEAM, RADIUS - 1.02, .035, z + up, .035, deck, SLOT)
posts = []
for tier in range(1, TIERS + 1):
    for i in range(72):
        a = 2 * math.pi * i / 72
        if over_door(a):
            continue
        posts.append((round_(a, RADIUS - 1.0, tier * TIER), round_(a, RADIUS - 1.0, tier * TIER + 1.03)))
tube("posts", posts, .018, deck, sides=5)
pillars, pipes, lines = [], [], []
for i in range(0, AROUND, RIB):
    a = 2 * math.pi * i / AROUND
    if over_door(a):
        continue
    x, y, _ = round_(a, RADIUS + .15)
    pillars.append((x, y, 0, .62, .75, TIERS * TIER, -a))
    for side in (-.45, .45):
        px, py, _ = round_(a + side / RADIUS, RADIUS - .16)
        pipes.append(((px, py, 0), (px, py, TIERS * TIER), .055))
    lines.append((*round_(a, RADIUS - .25)[:2], 0, .08, .05, TIERS * TIER, -a))
boxes("pillars", pillars, deck)
tube("pipes", pipes, .055, frame_metal, sides=8)
boxes("pillar lights", lines, emit("pillar light", (1, .16, .50), 5))
shell = M("shell", Roughness=.8)
shell.b.inputs["Base Color"].default_value = (.012, .014, .02, 1)
hoop(BEAM, RADIUS + .95, .2, 0, TIERS * TIER, shell.m, SLOT)
boxes("around the door", [(s * 3.3, DOOR_Y - .5, 0, 3.0, .5, TIER) for s in (-1, 1)], shell.m)

# the way out of the aisle: a frame of light like the ones in the city
edge = emit("door light", (.42, .86, 1), 6)
half, top = AISLE + .16, CEILING - .06
boxes("door frame", [(s * half, DOOR_Y, 0, .10, .14, top) for s in (-1, 1)] + [(0, DOOR_Y, top - .04, 2 * half + .1, .05, .04)], edge)

# ---------------------------------------------------------------- the floor, polished and a little wet
floor = M("floor")
colour, rough, normal, _ = floor.tex("concrete_wall_006", .33, box=True, coord="Object", hsv=(.5, .4, .12), normal=.12)
where = floor.n("ShaderNodeNewGeometry")
noise = floor.n("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = .5, 5
floor.lk(where.outputs["Position"], noise.inputs["Vector"])
wet = floor.n("ShaderNodeMapRange")
for k, v in ((1, .42), (2, .66), (3, .03), (4, .13)):
    wet.inputs[k].default_value = v
floor.lk(noise.outputs[0], wet.inputs[0])
floor.lk(wet.outputs[0], floor.b.inputs["Roughness"])
floor.lk(colour, floor.b.inputs["Base Color"])
floor.lk(normal, floor.b.inputs["Normal"])
floor.b.inputs["Specular IOR Level"].default_value = .75
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=RADIUS - .25, depth=.2, location=(BEAM.x, BEAM.y, -.1))
bpy.context.object.data.materials.append(floor.m)
boxes("aisle floor", [(0, DOOR_Y - length / 2 + .3, -.2, 5.4, length + 1.6, .2)], floor.m)
seam = M("seam", Roughness=.5, Metallic=.6)
seam.b.inputs["Base Color"].default_value = (.01, .011, .014, 1)
boxes("seams", [(0, DOOR_Y - i * .6, 0, 3.0, .006, .0015) for i in range(1, 22)], seam.m)
for radius in (5.2, 8.4, 11.6, 14.8):
    hoop(BEAM, radius, .012, 0, .0015, seam.m)
boxes("seams", [(BEAM.x + math.sin(a) * 10.4, BEAM.y + math.cos(a) * 10.4, 0, .012, 11.0, .0015, -a) for a in (2 * math.pi * (i + .5) / 24 for i in range(24))], seam.m)
hoop(BEAM, RADIUS - .33, .07, -.02, .03, light, SLOT)  # the gap round the lift

beam(BEAM, 400, ((1.6, 260), (7, 420), (16, 700), (28, 900)))

# people at work, for size
people = [(*round_(math.radians(a), RADIUS - 1.45 + .2 * (i % 2))[:2], tier * TIER, -math.radians(a) + turn, .97 + .02 * (i % 3))
          for i, (a, tier, turn) in enumerate(((-24, 1, .3), (-21, 1, -2.6), (4, 1, .1), (31, 2, 3.0), (47, 1, .4), (-41, 2, 2.9), (14, 3, 3.1), (62, 2, .2)))]
people += [(*round_(math.radians(a), d)[:2], 0, turn, 1) for a, d, turn in ((38, 9.5, 2.3), (43, 9.9, -1.0), (-8, 13.2, .4), (72, 12.0, 1.9))]
crowd(people, 0)

# ---------------------------------------------------------------- the explorer, and the light on them
COAT = (.030, .036, .044)
figure = film.walker("plain", COAT)
film.walk(args[1], figure, lambda y: film.STRAIGHT * y, lambda x, y: 0.0, opened=lambda i: film.smooth((i - film.SHARED) / 46))
lights = [lamp((-1.3, -2.6, 2.55), 190, (1, .50, .36), .5, look=(0, 0, 1.1)), lamp((1.35, -2.2, 2.5), 210, (.42, .84, 1), .5, look=(0, 0, 1.1))]
film.carry(figure, lights)
black = bpy.data.worlds.new("black")
black.use_nodes = True
next(n for n in black.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.0006, .0009, .002, 1)
scene.world = black
fog((RADIUS * 2, RADIUS * 2, TIERS * TIER), (BEAM.x, BEAM.y, TIERS * TIER / 2), .0042, (.55, .78, 1), .45)
fog((2.9, length, CEILING), (0, DOOR_Y - length / 2, CEILING / 2), .006, (.60, .84, 1), .5)
print("built", flush=True)
film.run("core", args[1:], {"beam": (BEAM.x, BEAM.y, 0)}, .15)
