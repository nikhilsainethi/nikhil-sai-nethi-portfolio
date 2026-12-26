"""What the core and the roof share, because a lift joins them: the beam, and hoops around it."""
import math

import bpy
from mathutils import Vector

from kit import emit, lamp, link, tube

# Where the beam is, seen from the explorer when the lift starts and when it arrives. It never moves on screen.
BEAM_AHEAD = Vector((4.4, 12.0))


def hoop(middle, radius, thick, z, tall, material, gap=None, segments=192):
    """A square-edged ring around `middle`. `gap` is a direction and half a width, in radians, to leave open."""
    points, faces = [], []
    for i in range(segments + 1):
        a = 2 * math.pi * i / segments if gap is None else gap[0] + gap[1] + (2 * math.pi - 2 * gap[1]) * i / segments
        for r, up in ((radius, z), (radius + thick, z), (radius + thick, z + tall), (radius, z + tall)):
            points.append((middle.x + math.sin(a) * r, middle.y + math.cos(a) * r, up))
    for i in range(segments):
        a, b = i * 4, i * 4 + 4
        faces += [(a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k) for k in range(4)]
    if gap:
        faces += [(3, 2, 1, 0), tuple(segments * 4 + k for k in range(4))]
    mesh = bpy.data.meshes.new("hoop")
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    return link(bpy.data.objects.new("hoop", mesh))


def unlit(o):
    """Seen, and seen in reflections, but it lights nothing: a thousand small lights would only make the haze noisy."""
    o.visible_diffuse = o.visible_volume_scatter = False
    for material in o.data.materials:
        material.cycles.emission_sampling = "NONE"
    return o


def beam(middle, height, lights):
    """The beam and the rings it rises from. `lights` are (height, power): lamps do the lighting, so it stays clean."""
    ring = emit("beam ring", (.40, .86, 1), 9)
    for radius in (1.5, 2.2):
        unlit(hoop(middle, radius, .06, 0, .03, ring))
    foot = Vector((middle.x, middle.y, .02))
    unlit(tube("beam", [(foot, foot + Vector((0, 0, height)), .13)], .13, emit("beam", (.62, .92, 1), 14), sides=32))
    glow = bpy.data.materials.new("glow")
    glow.use_nodes = True
    nodes, links = glow.node_tree.nodes, glow.node_tree.links
    nodes.clear()
    out, air = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeEmission")
    where, flat, away = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeVectorMath"), nodes.new("ShaderNodeVectorMath")
    flat.operation, away.operation = "MULTIPLY", "DISTANCE"
    flat.inputs[1].default_value = (1, 1, 0)
    away.inputs[1].default_value = (middle.x, middle.y, 0)
    fall = nodes.new("ShaderNodeMapRange")
    fall.interpolation_type = "SMOOTHERSTEP"
    for k, v in ((1, 0), (2, 1.0), (3, 1), (4, 0)):
        fall.inputs[k].default_value = v
    power = nodes.new("ShaderNodeMath")
    power.operation = "POWER"
    power.inputs[1].default_value = 2.6
    strength = nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = .85
    air.inputs[0].default_value = (.16, .62, 1, 1)
    links.new(where.outputs["Position"], flat.inputs[0])
    links.new(flat.outputs[0], away.inputs[0])
    links.new(away.outputs["Value"], fall.inputs[0])
    links.new(fall.outputs[0], power.inputs[0])
    links.new(power.outputs[0], strength.inputs[0])
    links.new(strength.outputs[0], air.inputs[1])
    links.new(air.outputs[0], out.inputs["Volume"])
    unlit(tube("beam glow", [(foot, foot + Vector((0, 0, height)), 1.0)], 1.0, glow, sides=40))
    for z, watts in lights:
        lamp((middle.x, middle.y, z), watts, (.42, .82, 1), .5).visible_glossy = False
