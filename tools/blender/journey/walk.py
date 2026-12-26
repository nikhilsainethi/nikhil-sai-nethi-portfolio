"""Make the fitted figure walk, and save it with one position cache per moving part.

    blender -b --factory-startup -P explorer.py -- walk-lantern     fit the clothes on a standing figure
    blender -b --factory-startup -P walk.py -- lantern [frames]     walk it (frames 0 to 96 by default)

Frame 0 has both feet down, and so does every 12th frame after it (see gait.py).
"""
import math, os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
import gait
from kit import ROOT

ARGS = sys.argv[sys.argv.index("--") + 1:]
HOLD, LAST = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 96
RUN_IN = 48  # frames of walking before frame 0, so the cloth has settled into the stride
OUT = f"{ROOT}/explorer/{HOLD}"
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/blend/explorer_walk-{HOLD}.blend")
S = bpy.context.scene
J = {k: tuple(v) for k, v in S["rest"].items()}
SIDES = "lr"

# ---------- bones: a frame of reference per part, at rest and at any moment
rest = {"pelvis": J["pel"], "waist": J["wst"], "chest": J["chs"], "neck": J["nk"], "head": J["hd"], "top": J["top"]}
for s in SIDES:
    ankle = J[f"a{s}"]
    rest.update({f"hip_{s}": J[f"h{s}"], f"knee_{s}": J[f"k{s}"], f"ankle_{s}": ankle, f"shoulder_{s}": J[f"s{s}"],
                 f"elbow_{s}": J[f"e{s}"], f"wrist_{s}": J[f"w{s}"], f"heel_{s}": gait.add(ankle, (0, *gait.HEEL)),
                 f"ball_{s}": gait.add(ankle, (0, *gait.BALL)), f"toe_{s}": gait.add(ankle, (0, gait.BALL[0] + gait.TOE, gait.BALL[1]))})


def frames(p):
    """Bone name -> 4x4 matrix, from joint positions."""
    v = {k: np.array(c, float) for k, c in p.items()}
    hips, shoulders, across = v["hip_r"] - v["hip_l"], v["shoulder_r"] - v["shoulder_l"], np.array([1.0, 0, 0])

    def basis(origin, direction, side):
        d = direction / np.linalg.norm(direction)
        x = side - d * side.dot(d)
        x /= np.linalg.norm(x)
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, np.cross(d, x), d, origin
        return m

    out = {"pelvis": basis(v["pelvis"], v["waist"] - v["pelvis"], hips),
           "waist": basis(v["waist"], v["chest"] - v["waist"], hips + shoulders),
           "chest": basis(v["chest"], v["neck"] - v["chest"], shoulders),
           "head": basis(v["neck"], v["top"] - v["neck"], across + shoulders)}
    for s in SIDES:
        out[f"thigh_{s}"] = basis(v[f"hip_{s}"], v[f"knee_{s}"] - v[f"hip_{s}"], hips)
        out[f"shin_{s}"] = basis(v[f"knee_{s}"], v[f"ankle_{s}"] - v[f"knee_{s}"], hips + across)
        out[f"foot_{s}"] = basis(v[f"ankle_{s}"], v[f"ball_{s}"] - v[f"heel_{s}"], across)
        out[f"toe_{s}"] = basis(v[f"ball_{s}"], v[f"toe_{s}"] - v[f"ball_{s}"], across)
        out[f"upper_{s}"] = basis(v[f"shoulder_{s}"], v[f"elbow_{s}"] - v[f"shoulder_{s}"], shoulders)
        out[f"lower_{s}"] = basis(v[f"elbow_{s}"], v[f"wrist_{s}"] - v[f"elbow_{s}"], shoulders)
    return out


BONES = {"pelvis": ("pelvis", "waist"), "waist": ("waist", "chest"), "chest": ("chest", "neck"), "head": ("neck", "top")}
for s in SIDES:
    BONES.update({f"thigh_{s}": (f"hip_{s}", f"knee_{s}"), f"shin_{s}": (f"knee_{s}", f"ankle_{s}"),
                  f"upper_{s}": (f"shoulder_{s}", f"elbow_{s}"), f"lower_{s}": (f"elbow_{s}", f"wrist_{s}")})
REST_INVERSE = {k: np.linalg.inv(m) for k, m in frames(rest).items()}
COUNT = RUN_IN + LAST + 1  # samples; sample i is walk frame i - RUN_IN
MOVES = [{k: m @ REST_INVERSE[k] for k, m in frames(gait.pose(i - RUN_IN, HOLD)).items()} for i in range(COUNT)]


# ---------- weights: how much each vertex follows each bone
def heat_weights(objects):
    """Blender's own automatic weights, from a throwaway armature at the rest pose."""
    data = bpy.data.armatures.new("rig")
    rig = bpy.data.objects.new("rig", data)
    S.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (a, b) in BONES.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = rest[a], rest[b]
    bpy.ops.object.mode_set(mode="OBJECT")
    result = {}
    for o in objects:
        o.vertex_groups.clear()
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        names = [g.name for g in o.vertex_groups]
        w = np.zeros((len(o.data.vertices), len(names)))
        for v in o.data.vertices:
            for g in v.groups:
                w[v.index, g.group] = g.weight
        missing = w.sum(1) < 1e-4
        if missing.any():  # copy from the nearest vertex that has weights
            co = positions(o)
            good = np.where(~missing)[0]
            for i in np.where(missing)[0]:
                w[i] = w[good[np.argmin(((co[good] - co[i]) ** 2).sum(1))]]
        print("weights", o.name, len(w), "filled in", int(missing.sum()), flush=True)
        result[o.name] = (names, w / w.sum(1, keepdims=True))
        o.modifiers.remove(next(m for m in o.modifiers if m.type == "ARMATURE"))
        o.parent = None
        o.vertex_groups.clear()
    bpy.data.objects.remove(rig)
    return result


def positions(o, mesh=None):
    mesh = mesh or o.data
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def follow(co, names, weights):
    """Every vertex at every sample: blended bone movements, easing in from the rest pose."""
    h = np.c_[co, np.ones(len(co))]
    out = np.empty((COUNT, len(co), 3), np.float32)
    for i, move in enumerate(MOVES):
        m = np.einsum("vb,bij->vij", weights, np.stack([move[n] for n in names]))
        p = np.einsum("vij,vj->vi", m, h)[:, :3]
        out[i] = co + (p - co) * gait.smooth(i / 14)
    return out


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def save(name, samples):
    with open(f"{OUT}/{name}.pc2", "wb") as f:
        f.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, samples.shape[1], 0.0, 1.0, samples.shape[0]))
        f.write(np.ascontiguousarray(samples, np.float32).tobytes())


def play(o, name, start=0):
    m = o.modifiers.new("walk", "MESH_CACHE")
    m.cache_format, m.filepath, m.frame_start, m.interpolation = "PC2", f"{OUT}/{name}.pc2", start, "LINEAR"
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return m


# put every mesh in world space so one set of positions means one thing
for o in [o for o in S.objects if o.type == "MESH"]:
    if o.data.users > 1:
        o.data = o.data.copy()
bpy.context.view_layer.update()
by_name = {o.name: o for o in S.objects}
body, coat, trousers = by_name["body"], by_name["coat"], by_name["trousers"]
tails = [by_name["scarftail0"], by_name["scarftail1"]]
boots = [by_name["boot_l"], by_name["boot_r"]]
for o in [body, coat, trousers, *tails, *boots]:
    w = o.matrix_world.copy()
    o.parent = None
    o.data.transform(w)
    o.matrix_world = Matrix()

W = heat_weights([body, coat, trousers])

# below the waist the coat hangs from the hips; the simulation does the rest
names, w = W["coat"]
co = positions(coat)
sleeve = sum(w[:, names.index(f"{b}_{s}")] for b in ("upper", "lower") for s in SIDES if f"{b}_{s}" in names)
hang = ramp(-co[:, 2], -1.06, -0.96) * (sleeve < 0.5)
w = w * (1 - hang)[:, None]
w[:, names.index("pelvis")] += hang
W["coat"] = (names, w)

moving = {}
for o in (body, coat, trousers):
    moving[o.name] = follow(positions(o), *W[o.name])
for o, s in zip(boots, SIDES):
    bend = ramp(positions(o)[:, 1] - rest[f"ankle_{s}"][1], gait.BALL[0] - 0.03, gait.BALL[0] + 0.03)
    shaft = ramp(positions(o)[:, 2], 0.09, 0.17)
    moving[o.name] = follow(positions(o), [f"foot_{s}", f"toe_{s}", f"shin_{s}"], np.c_[(1 - bend) * (1 - shaft), bend * (1 - shaft), shaft])


# ---------- the scarf's tails: ribbons streaming off the left shoulder, a wave running down each
ACROSS = 13  # vertices across a tail


def ribbon(co, k):
    """Drawn rather than simulated, so it never blows into the pack. Repeats every 96 frames."""
    rows = co.reshape(-1, ACROSS, 3)
    centre = rows.mean(1)
    length = np.linalg.norm(np.diff(centre, axis=0), axis=1).sum()
    s = np.linspace(0, 1, len(rows))
    across = np.linspace(-0.5, 0.5, ACROSS)
    tau, grow = 2 * math.pi, 0.15 + 0.85 * s
    out = np.empty((LAST + 1, len(co), 3), np.float32)
    for f in range(LAST + 1):
        step, slow = f / gait.STEP_FRAMES, f / 48
        wave = np.sin(tau * (step - 1.15 * s + 0.31 * k))
        drift = np.sin(tau * (slow - 0.55 * s + 0.23 * k))
        pitch = np.radians(-(30 - 9 * k) - 16 * np.sin(math.pi * s) + (20 * wave + 13 * drift) * grow)
        back = np.radians(4 + (30 + 12 * k) * s + (16 * np.cos(tau * (step - 1.0 * s + 0.4 * k)) + 12 * drift) * grow)
        along = np.c_[-np.cos(pitch) * np.cos(back), -np.cos(pitch) * np.sin(back), np.sin(pitch)]
        path = np.vstack([np.zeros(3), np.cumsum((along[1:] + along[:-1]) / 2 * length / (len(s) - 1), axis=0)])
        # the far end follows the shoulder a little late
        late = f - 5 * s
        early, share = np.floor(late).astype(int) + RUN_IN, (late % 1)[:, None]
        root = np.stack([(m["chest"] @ np.r_[centre[0], 1])[:3] for m in MOVES])
        path += root[early] * (1 - share) + root[np.minimum(early + 1, COUNT - 1)] * share
        # turn the width about the ribbon as it goes, and ruffle it
        side = np.cross(along, np.cross((0.0, 0.0, 1.0), along))
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        face = np.cross(side, along)
        roll = 0.35 + 0.9 * s * np.sin(tau * (step / 2 - 0.8 * s + 0.2 * k)) + 0.5 * k * s
        wide = side * np.cos(roll)[:, None] + face * np.sin(roll)[:, None]
        flat = np.cross(wide, along)
        width = 0.088 * (0.72 + 0.28 * s)
        ruffle = 0.011 * np.sin(tau * (1.4 * across[None, :] + 1.7 * s[:, None] - step / 2 + 0.3 * k)) * (0.4 + 0.6 * s[:, None])
        drawn = path[:, None] + wide[:, None] * (across[None, :] * width[:, None])[..., None] + flat[:, None] * ruffle[..., None]
        fixed = np.einsum("ij,rcj->rci", MOVES[f + RUN_IN]["chest"], np.concatenate([rows, np.ones((*rows.shape[:2], 1))], 2))[..., :3]
        leave = ramp(s, 0.03, 0.2)[:, None, None]  # from the knot into the wave
        out[f] = (fixed * (1 - leave) + drawn * leave).reshape(-1, 3)
    return out


streamers = {o.name: ribbon(positions(o), k) for k, o in enumerate(tails)}

# ---------- cloth: the coat's skirt
for o in (coat, trousers):
    for m in o.modifiers:
        m.show_viewport = False
for o in (body, coat, trousers):
    save(f"in-{o.name}", moving[o.name])
    play(o, f"in-{o.name}", start=1)
S.frame_start, S.frame_end = 1, COUNT
S.gravity = (0, 0, -9.81)


def collide(o, outer):
    o.modifiers.new("c", "COLLISION")
    o.collision.thickness_outer, o.collision.cloth_friction, o.collision.damping = outer, 8, 0.5


collide(trousers, 0.010)
collide(body, 0.004)


co = positions(coat)
pin = coat.vertex_groups.new(name="pin")
for i, p in enumerate(np.maximum(1 - ramp(-co[:, 2], -1.0, -0.88), (sleeve > 0.4) * 1.0)):
    pin.add([i], float(p), "REPLACE")
cloth = coat.modifiers.new("cloth", "CLOTH")
c, k = cloth.settings, cloth.collision_settings
c.vertex_group_mass, c.pin_stiffness, c.quality = "pin", 1, 8
c.mass, c.bending_stiffness, c.air_damping = 0.45, 1.6, 1.6
c.tension_stiffness = c.compression_stiffness = 22
c.shear_stiffness, c.tension_damping, c.compression_damping = 11, 14, 14
k.distance_min, k.collision_quality, k.use_self_collision, k.self_distance_min = 0.006, 4, True, 0.005
cloth.point_cache.frame_start, cloth.point_cache.frame_end = 1, COUNT
coat.modifiers.move(len(coat.modifiers) - 1, 1)  # straight after the walk


def wind(kind, strength, noise=0, **where):
    bpy.ops.object.effector_add(type=kind, **where)
    o = bpy.context.object
    o.field.strength, o.field.noise = strength, noise


wind("WIND", 7.6, 0.24, location=(2, 0, 1.4), rotation=(0, math.radians(-90), 0))  # from the right
wind("WIND", 0.56, 0.08, location=(0, 3, 1.2), rotation=(math.radians(90), 0, 0))  # the air walked into
wind("TURBULENCE", 1.8, location=(0, 0, 1.4))
bpy.context.object.field.size = 0.4

final = {"coat": np.empty((LAST + 1, len(coat.data.vertices), 3), np.float32)}
for i in range(COUNT):
    S.frame_set(i + 1)
    if i >= RUN_IN:
        e = coat.evaluated_get(bpy.context.evaluated_depsgraph_get())
        final["coat"][i - RUN_IN] = positions(coat, e.to_mesh())
        e.to_mesh_clear()
    if i % 24 == 0:
        print("cloth", i, f"{time.time() - t0:.0f}s", flush=True)

# ---------- what the film uses
for name in ("trousers", "boot_l", "boot_r"):
    final[name] = moving[name][RUN_IN:]
final.update(streamers)
for o in [o for o in S.objects if o.type == "EMPTY" and o.field and o.field.type != "NONE"]:
    bpy.data.objects.remove(o)
bpy.data.objects.remove(body)
# the coat hides the top of the trousers, so leave it out rather than let it show through
mesh, hidden = bmesh.new(), positions(trousers)[:, 2] > 0.68
mesh.from_mesh(trousers.data)
bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if hidden[v.index]], context="VERTS")
mesh.to_mesh(trousers.data)
mesh.free()
final["trousers"] = final["trousers"][:, ~hidden]
for name, samples in final.items():
    o = by_name[name]
    for m in list(o.modifiers):
        if m.type in ("CLOTH", "COLLISION", "MESH_CACHE"):
            o.modifiers.remove(m)
        else:
            m.show_viewport = True
    save(name, samples)
    play(o, name)
for f in os.listdir(OUT):
    if f.startswith("in-"):
        os.remove(f"{OUT}/{f}")

S.frame_start, S.frame_end = 0, LAST
walker = bpy.data.objects.new("walker", None)
S.collection.objects.link(walker)
for name in final:
    by_name[name].parent = walker


def rigid(name, objects, matrices):
    """Parts that do not bend follow one keyed empty."""
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.parent, e.rotation_mode = walker, "QUATERNION"
    before = None
    for i, m in enumerate(matrices):
        loc, rot, _ = m.decompose()
        if before:
            rot.make_compatible(before)
        before = rot
        e.location, e.rotation_quaternion = loc, rot
        e.keyframe_insert("location", frame=i)
        e.keyframe_insert("rotation_quaternion", frame=i)
    for o in objects:
        w = o.matrix_world.copy()
        o.parent, o.matrix_parent_inverse = e, Matrix()
        o.matrix_basis = w
    return e


def bone(name, i):
    return Matrix(MOVES[i + RUN_IN][name].tolist())


def bounce(i):
    """The pack drops a little after each step lands."""
    a = 2 * math.pi * gait.phase_of(i, "l")
    return Matrix.Translation((0, 0, -0.005 * math.cos(2 * a - 1.5)))


every = range(LAST + 1)
loose = [o for o in S.objects if o.type == "MESH" and not o.parent]
rigid("on-back", [o for o in loose if o.name.startswith(("bag", "strap", "buckle"))], [bounce(i) @ bone("chest", i) @ Matrix.Translation((0, 0.03, 0)) for i in every])
rigid("on-neck", [o for o in loose if o.name == "scarf"], [bone("chest", i) for i in every])
gloves = [o for o in loose if o.name.startswith("glove")]
for s, sign in (("l", -1), ("r", 1)):
    rigid(f"hand_{s}", [o for o in gloves if np.sign((o.matrix_world @ Vector(o.data.vertices[0].co)).x) == sign], [bone(f"lower_{s}", i) for i in every])
items = [o for o in S.objects if o.name.startswith("item_") and not (o.parent and o.parent.name.startswith("item_"))]
if HOLD == "lantern":
    wr, el = Vector(J["wr"]), Vector(J["er"])
    grip = wr + (wr - el).normalized() * 0.10 + Vector((-0.03, 0, 0))

    def hang_from_hand(i):
        """Upright, swinging a little behind the hand."""
        a = 2 * math.pi * gait.phase_of(i, "l")
        there = bone("lower_r", i) @ grip
        swing = Matrix.Rotation(math.radians(5) * math.sin(a - 0.9) + math.radians(2) * math.sin(2 * a), 4, "X")
        return Matrix.Translation(there) @ swing @ Matrix.Rotation(math.radians(2) * math.cos(a), 4, "Y") @ Matrix.Translation(-grip)

    rigid("in-hand", items, [hang_from_hand(i) for i in every])
elif items:
    rigid("in-hand", items, [bone("lower_r", i) for i in every])

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/walker.blend")
print("saved", len(S.objects), "objects", f"{time.time() - t0:.0f}s", [o.name for o in S.objects if o.type == "MESH" and not o.parent])
