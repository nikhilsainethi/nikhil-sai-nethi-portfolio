"""The city's crowd, walking. Everyone uses the explorer's own walk, in other clothes and out of step."""
import math
import random

import bpy
from mathutils import Vector

import film
from kit import M, ROOT, link, steel

CLOTHES = ((.010, .011, .014), (.030, .026, .022), (.012, .022, .034), (.055, .050, .045), (.045, .012, .012))
UMBRELLAS = ((.012, .012, .014), (.02, .03, .05), (.30, .02, .02), (.25, .27, .28))
PHASES = (0, 7, 13, 18)
LOOP = 96  # the walk's saved positions repeat after this many frames


def curves(o):
    bags = [bag for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags]
    return [c for bag in bags for c in bag.fcurves]


def figures(first, last):
    """One walking figure for each colour and phase, hidden, to be placed many times."""
    with bpy.data.libraries.load(f"{ROOT}/explorer/plain/walker.blend") as (a, b):
        b.objects = list(a.objects)
    parts = {o.name.split(".")[0]: o for o in b.objects if o.name.split(".")[0] in ("coat", "trousers", "boot_l", "boot_r")}
    hands = [o for o in b.objects if o.name.startswith("hand_")]
    span = range(first - 2, last + 3)
    made = []
    for colour in CLOTHES:
        material = None
        for phase in PHASES:
            group = bpy.data.collections.new("figure")
            for name, source in parts.items():
                o = source.copy()
                o.animation_data_clear()
                o.parent = None
                if name == "coat":
                    if not material:
                        material = source.data.materials[0].copy()
                        for n in material.node_tree.nodes:
                            if n.label == "tint":
                                n.inputs[7].default_value = (*colour, 1)
                    o.material_slots[0].link = "OBJECT"
                    o.material_slots[0].material = material
                for m in list(o.modifiers):
                    if m.type == "SUBSURF":
                        o.modifiers.remove(m)  # nobody is close enough for it to show
                walk = next(m for m in o.modifiers if m.type == "MESH_CACHE")
                walk.play_mode = "CUSTOM"
                for f in span:
                    walk.eval_frame = (f + phase) % LOOP
                    walk.keyframe_insert("eval_frame", frame=f)
                group.objects.link(o)
            for source in hands:
                hand = bpy.data.objects.new("hand", None)
                hand.rotation_mode = "QUATERNION"
                group.objects.link(hand)
                for f in span:
                    for c in curves(source):
                        getattr(hand, c.data_path)[c.array_index] = c.evaluate((f + phase) % LOOP)
                    hand.keyframe_insert("location", frame=f)
                    hand.keyframe_insert("rotation_quaternion", frame=f)
                for glove in source.children:
                    o = glove.copy()
                    o.parent = hand
                    group.objects.link(o)
            made.append(group)
    return made


def umbrella(colour):
    m = M("umb", Roughness=.35)
    m.b.inputs["Base Color"].default_value = (*colour, 1)
    ribs, rings = 8, 5
    around = ribs * 4
    points, faces = [(0, 0, .26)], []
    for j in range(1, rings + 1):
        t = j / rings
        for i in range(around):
            a = 2 * math.pi * i / around
            r = .56 * t * (1 - .07 * abs(math.sin(a * ribs / 2)) * t)
            points.append((math.cos(a) * r, math.sin(a) * r, .26 * (1 - t**2.1) - .02 * t * abs(math.cos(a * ribs / 2))))
    faces += [(0, 1 + i, 1 + (i + 1) % around) for i in range(around)]
    for j in range(rings - 1):
        for i in range(around):
            a, b = 1 + j * around + i, 1 + j * around + (i + 1) % around
            faces.append((a, a + around, b + around, b))
    me = bpy.data.meshes.new("umb")
    me.from_pydata(points, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.materials.append(m.m)
    return me


def beside(p, a, b):
    """Distance from p to the line between a and b, on the ground."""
    ab, ap = b - a, p - a
    t = min(1, max(0, ap.dot(ab) / max(ab.dot(ab), 1e-6)))
    return (ap - ab * t).length


def crowd(count, places, first, last, keep, umbrellas=.55, seed=33):
    """People on the road and pavements. Nobody walks through the explorer, the camera, each other, or the view of `keep`."""
    r = random.Random(seed)
    moments = range(0, last + 1, 6)
    flat = lambda v: Vector((v[0], v[1]))
    explorer = [flat(places[i]) for i in moments]
    camera = [e + flat(film.CAMERA) for e in explorer]
    people = []
    for _ in range(count * 40):
        if len(people) == count:
            break
        y, x = r.uniform(-3, 58), r.uniform(-5.6, 5.6)
        kerb = abs(x) > 4.9
        size = r.uniform(.92, 1.06)
        turn = (0 if r.random() < .6 else math.pi) + (0 if kerb else r.uniform(-.1, .1))
        step = Vector((-math.sin(turn), math.cos(turn))) * film.SPEED * size
        path = [Vector((x, y)) + step * i for i in moments]
        if not kerb and max(abs(p.x) for p in path) > 4.75:
            continue
        if any((p - e).length < 1.25 or (p - c).length < 3.0 or beside(p, c, e) < 1.05 or any(beside(p, c, k) < .95 for k in keep) for p, e, c in zip(path, explorer, camera)):
            continue
        if any((p - q).length < .66 for other in people for p, q in zip(path, other[0])):
            continue
        people.append((path, step, turn, size, .16 if kerb else 0.0))
    crowd_figures, covers = figures(first, last), [umbrella(c) for c in UMBRELLAS]
    metal = steel("ustick", (.4, .4, .42), .3, .0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=.009, depth=1)
    stick = bpy.context.object
    stick.data.materials.append(metal)
    bpy.context.scene.collection.objects.unlink(stick)
    for path, step, turn, size, z in people:
        e = link(bpy.data.objects.new("person", None))
        e.rotation_euler, e.scale = (0, 0, turn), (size,) * 3
        e.instance_type, e.instance_collection = "COLLECTION", r.choice(crowd_figures)
        film.key(e, "location", [(*(path[0] + step * i), z) for i in range(-2, last + 3)], first - 2)
        if r.random() < umbrellas:
            u = link(bpy.data.objects.new("umb", r.choice(covers)))
            u.parent, u.location, u.rotation_euler = e, (.10, .06, 1.92), (r.uniform(-.18, .18), r.uniform(-.18, .18), r.uniform(0, 3))
            s = link(stick.copy())
            a, b = Vector((.10, .06, 2.17)), Vector((.16, .10, 1.15))
            s.parent, s.location, s.rotation_euler, s.scale = e, (a + b) / 2, (b - a).to_track_quat("Z", "Y").to_euler(), (1, 1, (b - a).length)
    print("crowd", len(people), flush=True)
