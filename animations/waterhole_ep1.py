"""The Waterhole, episode 1: "Last Drop".

A thirsty giraffe can't reach the water, does the splits to get there,
and an elephant drinks the whole waterhole a moment before she does.
Cel-shaded EEVEE cartoon, no dialogue; music and sound effects only.
"""
import math
import random

import bpy
from mathutils import Vector

from bvid import animals as A
from bvid import toon as T

SECONDS = 36.0

POND_R = 2.35      # rim radius of the waterhole bowl
POND_D = 1.5       # depth at the centre
POND_P = 1.6       # bowl profile exponent
WATER_TOP = -0.18  # water level when full

# "painterly" = soft golden-hour 3D like Blender's open movie Spring;
# "toon" = flat cel shading with outlines.
LOOK = "painterly"
# low golden-hour sun behind and to the right: rim light on the animals
SUN_DIR = Vector((0.24, 0.95, 0.2)).normalized()


def bowl_z(d):
    if d >= POND_R:
        return 0.0
    return -POND_D * (1 - (d / POND_R) ** 2) ** POND_P


def water_radius(z):
    """Radius where the water at height z meets the bowl."""
    f = min(max(-z / POND_D, 1e-6), 1.0)
    return POND_R * math.sqrt(max(1 - f ** (1 / POND_P), 0.0))


# --------------------------------------------------------------------- set

def sky(scene):
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Generated"], sep.inputs[0])
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.9, 0.66, 1)
    e[1].position, e[1].color = 0.38, (0.34, 0.62, 0.94, 1)
    L(sep.outputs[2], ramp.inputs[0])
    bg = N("ShaderNodeBackground")
    L(ramp.outputs[0], bg.inputs[0])
    amb = N("ShaderNodeBackground")
    amb.inputs[0].default_value = (0.55, 0.6, 0.8, 1)
    amb.inputs[1].default_value = 0.12
    lp = N("ShaderNodeLightPath")
    mix = N("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L(amb.outputs[0], mix.inputs[1])
    L(bg.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputWorld")
    L(mix.outputs[0], out.inputs[0])


def sky_painterly(scene):
    """Golden-hour gradient for the camera; cool blue skylight for fill;
    a thin warm haze in the air."""
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Generated"], sep.inputs[0])
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.55, 0.22, 1)
    e[1].position, e[1].color = 0.34, (0.14, 0.27, 0.55, 1)
    mid = e.new(0.14)
    mid.color = (0.98, 0.7, 0.45, 1)
    L(sep.outputs[2], ramp.inputs[0])
    # glow around the sun
    dot = N("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = SUN_DIR
    L(tc.outputs["Generated"], dot.inputs[0])
    pw = N("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 90.0
    L(dot.outputs["Value"], pw.inputs[0])
    halo = N("ShaderNodeMix")
    halo.data_type = "RGBA"
    halo.blend_type = "ADD"
    halo.inputs[7].default_value = (1.0, 0.75, 0.45, 1)
    L(pw.outputs[0], halo.inputs["Factor"])
    L(ramp.outputs[0], halo.inputs[6])
    bg = N("ShaderNodeBackground")
    L(halo.outputs[2], bg.inputs[0])
    amb = N("ShaderNodeBackground")
    amb.inputs[0].default_value = (0.42, 0.55, 0.85, 1)
    amb.inputs[1].default_value = 0.55
    lp = N("ShaderNodeLightPath")
    mix = N("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L(amb.outputs[0], mix.inputs[1])
    L(bg.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputWorld")
    L(mix.outputs[0], out.inputs[0])
    # warm haze in a box around the set (a world volume would hide the sky)
    hm = bpy.data.materials.new("Haze")
    hm.use_nodes = True
    hn = hm.node_tree
    hn.nodes.clear()
    vol = hn.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (1.0, 0.84, 0.68, 1)
    vol.inputs["Density"].default_value = 0.014
    vol.inputs["Anisotropy"].default_value = 0.5
    ho = hn.nodes.new("ShaderNodeOutputMaterial")
    hn.links.new(vol.outputs[0], ho.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(location=(0, 45, 4))
    box = bpy.context.object
    box.name = "HazeBox"
    box.scale = (60, 38, 3.2)
    box.data.materials.append(hm)


def lights_painterly():
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = 5.5
    data.angle = math.radians(1.5)
    data.color = (1.0, 0.66, 0.38)
    obj = bpy.data.objects.new("Sun", data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()
    # soft cool fill from the camera side so faces don't go black
    fill = bpy.data.lights.new("Fill", "AREA")
    fill.energy = 600
    fill.size = 8
    fill.color = (0.55, 0.66, 1.0)
    fobj = bpy.data.objects.new("Fill", fill)
    bpy.context.scene.collection.objects.link(fobj)
    fobj.location = (-6, -10, 6)
    fobj.rotation_euler = (Vector((0, 0, 1)) - fobj.location).to_track_quat("-Z", "Y").to_euler()
    # warm low "bounce" from the right: golden side light on the faces
    warm = bpy.data.lights.new("Warm", "AREA")
    warm.energy = 1000
    warm.size = 6
    warm.color = (1.0, 0.62, 0.32)
    wobj = bpy.data.objects.new("Warm", warm)
    bpy.context.scene.collection.objects.link(wobj)
    wobj.location = (9, -5, 3.5)
    wobj.rotation_euler = (Vector((0, 0.5, 1.2)) - wobj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def setup_painterly(scene):
    ev = scene.eevee
    ev.taa_render_samples = 16
    for attr, val in (("use_raytracing", True), ("volumetric_end", 140.0),
                      ("volumetric_tile_size", "8"),
                      ("use_shadows", True), ("shadow_ray_count", 2),
                      ("use_volumetric_shadows", True)):
        if hasattr(ev, attr):
            setattr(ev, attr, val)
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "Medium High Contrast"
    except TypeError:
        pass
    scene.view_settings.exposure = -0.55
    # bloom on the sun and highlights
    scene.use_nodes = True
    tree = getattr(scene, "compositing_node_group", None)
    if tree is None and hasattr(scene, "node_tree") and scene.node_tree:
        tree = scene.node_tree
    if tree is None:
        tree = bpy.data.node_groups.new("Compositing", "CompositorNodeTree")
        scene.compositing_node_group = tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    for attr, val in (("glare_type", "BLOOM"), ("threshold", 0.9),
                      ("size", 7), ("mix", -0.75)):
        if hasattr(glare, attr):
            try:
                setattr(glare, attr, val)
            except (TypeError, ValueError):
                pass
    for nm, val in (("Type", "Bloom"), ("Threshold", 0.9), ("Strength", 0.35),
                    ("Size", 0.7)):
        if nm in glare.inputs:
            try:
                glare.inputs[nm].default_value = val
            except (TypeError, ValueError):
                pass
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    try:
        comp = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(glare.outputs[0], comp.inputs[0])
    except RuntimeError:
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT",
                                  socket_type="NodeSocketColor")
        tree.links.new(glare.outputs[0], out.inputs[0])


def sun():
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = 3.0
    data.angle = math.radians(0.3)
    data.color = (1.0, 0.97, 0.9)
    obj = bpy.data.objects.new("Sun", data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Vector((-0.7, -0.45, 0.9)).to_track_quat("Z", "Y").to_euler()
    return obj


def ground():
    if LOOK == "painterly":
        mat = T.toon("Ground", (0.85, 0.55, 0.26), radial=[
            (0.0, (0.2, 0.12, 0.07)),
            (POND_R * 0.95, (0.42, 0.26, 0.14)),
            (POND_R * 1.35, (0.85, 0.55, 0.26)),
            (60.0, (0.9, 0.6, 0.3)),
        ], rough=0.92, sheen=0.0, fuzz=0.35, wet=POND_R)
    else:
        mat = T.toon("Ground", (0.93, 0.76, 0.42), radial=[
            (0.0, (0.40, 0.29, 0.20)),
            (POND_R * 0.98, (0.62, 0.47, 0.30)),
            (POND_R * 1.22, (0.93, 0.76, 0.42)),
            (60.0, (0.93, 0.76, 0.42)),
        ])
    verts, faces = [], []
    # polar grid: fine near the bowl, coarse far away
    radii = [POND_R * i / 22 for i in range(1, 23)]
    r = POND_R
    while r < 60:
        r *= 1.12
        radii.append(r)
    segs = 72
    verts.append((0, 0, bowl_z(0)))
    for r in radii:
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((r * math.cos(a), r * math.sin(a), bowl_z(r)))
    for k in range(segs):
        faces.append((0, 1 + k, 1 + (k + 1) % segs))
    for i in range(len(radii) - 1):
        a0, b0 = 1 + i * segs, 1 + (i + 1) * segs
        for k in range(segs):
            k1 = (k + 1) % segs
            faces.append((a0 + k, b0 + k, b0 + k1, a0 + k1))
    return T.mesh_object("Ground", verts, faces, mat)


def disc(name, mat, r=1.0, inner=0.0, segs=64, z=0.0):
    verts, faces = [], []
    if inner <= 0:
        verts.append((0, 0, z))
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((r * math.cos(a), r * math.sin(a), z))
        faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]
    else:
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((r * math.cos(a), r * math.sin(a), z))
            verts.append((inner * math.cos(a), inner * math.sin(a), z))
        faces = [(2 * k, 2 * ((k + 1) % segs), 2 * ((k + 1) % segs) + 1,
                  2 * k + 1) for k in range(segs)]
    return T.mesh_object(name, verts, faces, mat, smooth=False)


def water():
    root = T.pivot("Water", loc=(0, 0, WATER_TOP))
    if LOOK == "painterly":
        wm = T.glossy("Water", (0.05, 0.16, 0.18), rough=0.03, coat=0.0)
        body = disc("WaterBody", wm)
        body.parent = root
        return root
    body = disc("WaterBody", T.flat("Water", (0.2, 0.6, 0.84)))
    body.parent = root
    ring = disc("WaterRing", T.flat("WaterRim", (0.62, 0.88, 0.97)),
                r=1.0, inner=0.9, z=0.002)
    ring.parent = root
    glints = []
    gm = T.flat("Glint", (0.85, 0.96, 1.0))
    for x, y, s in ((-0.45, -0.35, 0.22), (0.5, 0.25, 0.16), (-0.1, 0.45, 0.1)):
        g = T.ellipsoid("Glint", (s, s * 0.22, 0.002), gm, root,
                        loc=(x, y, 0.004), outline=False)
        glints.append(g)
    return root


def set_water(root, z):
    root.location.z = z
    r = water_radius(z) + 0.02
    root.scale = (r, r, 1.0)


def acacia(loc, s=1.0):
    bark = T.toon("Bark", (0.45, 0.3, 0.2))
    leaf = T.toon("Leaf", (0.36, 0.6, 0.26))
    root = T.pivot("Acacia", loc=loc)
    root.scale = (s, s, s)
    trunk = T.limb("Trunk", 0.22, 0.12, 2.6, bark, root, axis="Z",
                   rot=(0, -0.12, 0), outline=0.04)
    for ang, ln in ((0.7, 1.3), (-0.8, 1.5), (0.1, 0.9)):
        T.limb("Branch", 0.09, 0.05, ln, bark, trunk, loc=(0, 0, 2.3),
               rot=(0, ang, 0), axis="Z", outline=0.03)
    for x, y, z, rx in ((0, 0, 3.25, 2.1), (-1.1, 0.2, 3.05, 1.2),
                        (1.2, -0.2, 3.1, 1.3), (0.3, 0.4, 3.45, 1.3)):
        T.ellipsoid("Canopy", (rx, rx * 0.8, 0.34), leaf, root,
                    loc=(x, y, z), outline=0.04)
    return root


def grass(rng, count, area, avoid):
    mat = T.toon("Grass", (0.62, 0.66, 0.26))
    mat2 = T.toon("GrassDry", (0.86, 0.72, 0.34))
    for i in range(count):
        while True:
            x = rng.uniform(*area[0])
            y = rng.uniform(*area[1])
            if math.hypot(x, y) > avoid:
                break
        tuft = T.pivot("Tuft", loc=(x, y, 0))
        m = mat if rng.random() < 0.55 else mat2
        h = rng.uniform(0.25, 0.55)
        for k in range(5):
            a = (k - 2) * 0.28 + rng.uniform(-0.1, 0.1)
            T.solid("Blade", [(0.05, 0), (0.035, h * 0.5), (0, h)], m, tuft,
                    loc=(rng.uniform(-0.08, 0.08), rng.uniform(-0.05, 0.05), 0),
                    rot=(rng.uniform(-0.2, 0.2), a, 0), segs=6,
                    outline=0.012)


def rocks(rng, spots):
    mat = T.toon("Rock", (0.7, 0.64, 0.6))
    for x, y, s in spots:
        T.ellipsoid("Rock", (s, s * 0.8, s * 0.55), mat,
                    loc=(x, y, s * 0.15), rot=(0, 0, rng.uniform(0, 3)))


def backdrop():
    hill = T.toon("Hill", (0.82, 0.7, 0.62), shade=0.85)
    far = T.toon("FarHill", (0.72, 0.68, 0.8), shade=0.9)
    for x, y, rx, rz, m in ((-14, 45, 16, 4.5, far), (12, 50, 20, 6, far),
                            (-6, 30, 9, 2.2, hill), (11, 32, 10, 3.0, hill)):
        T.ellipsoid("Hill", (rx, 4, rz), m, loc=(x, y, 0), outline=0.08)
    if LOOK == "painterly":
        sun_disc = T.flat("SunDisc", (1.0, 0.86, 0.6), 6.0)
        d = SUN_DIR * 90
        T.ellipsoid("SunDisc", (2.2, 2.2, 2.2), sun_disc, loc=tuple(d),
                    outline=False)
    else:
        sun_disc = T.flat("SunDisc", (1.0, 0.95, 0.72), 1.0)
        T.ellipsoid("SunDisc", (3.2, 0.1, 3.2), sun_disc, loc=(9, 70, 24),
                    outline=False)
    cloud = T.toon("Cloud", (1.0, 1.0, 1.0), shade=0.88, highlight=1.0)
    if LOOK == "painterly":
        cloud = T.flat("Cloud", (1.0, 0.72, 0.6), 0.9)
    for cx, cz, s in ((-10, 20, 1.0), (13, 17, 0.8), (-2, 27, 0.7)):
        for dx, dz, r in ((0, 0, 2.2), (2.2, -0.4, 1.6), (-2.1, -0.5, 1.5),
                          (1.0, 0.9, 1.4)):
            T.ellipsoid("Cloud", (r * s, 0.6, r * 0.62 * s), cloud,
                        loc=(cx + dx * s, 60, cz + dz * s), outline=0.06)


def camera(scene, loc, aim, lens=32):
    data = bpy.data.cameras.new("Camera")
    data.lens = lens
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36
    data.clip_end = 400
    cam = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = loc
    cam.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


# ------------------------------------------------------------------- build

def build(scene, fmt, **_):
    T.STYLE["look"] = LOOK
    T.setup_eevee(scene)
    rng = random.Random(7)
    if LOOK == "painterly":
        setup_painterly(scene)
        sky_painterly(scene)
        lights_painterly()
    else:
        sky(scene)
        sun()
    ground()
    pond = water()
    set_water(pond, WATER_TOP)
    acacia((-5.5, 9.0, 0), 1.1)
    acacia((7.5, 16.0, 0), 0.8)
    grass(rng, 70, ((-9, 9), (-4, 14)), POND_R * 1.25)
    grass(rng, 10, ((-3.4, 3.4), (-4.2, -3.0)), POND_R * 1.25)
    rocks(rng, ((-1.9, -2.2, 0.35), (2.3, -1.9, 0.25), (-2.6, 1.6, 0.3),
                (1.2, 2.6, 0.45)))
    backdrop()

    g = A.giraffe()
    g["root"].location = (-2.75, 0.3, 0)
    h = A.hippo()
    h["root"].location = (H_X, H_Y, bowl_z(0.6) + 0.05)
    e = A.elephant()
    e["root"].location = (2.95, 0.6, 0)
    e["root"].rotation_euler = (0, 0, math.pi)

    cam = camera(scene, (0, -9.4, 2.9), (0, 0.5, 1.0), lens=30)
    animate(scene, fmt, g, h, e, pond, cam, rng)
    return dict(g=g, h=h, e=e, pond=pond)


# =============================================================== animation
#
# Every moving part is posed by a function of time and keyed on every
# frame.  Times are in seconds.
#
#  0.0  waterhole, hippo peeking          17.0  stomp stomp: elephant arrives
#  2.0  giraffe walks in                  20.2  SLURP: the waterhole drains
#  7.0  neck bends... stops short         22.9  hippo in the mud; giraffe stares
# 10.6  the splits, slip by slip          25.2  trunk up: SPRAY shower
# 14.5  tongue stretches for the water    29.9  the last drop arcs over...
#                                         31.0  ...onto her tongue. Bliss.
#                                         32.3  legs give way. Title.

def sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _interp(t, keys, ease):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            u = sm(u) if ease else min(max(u, 0.0), 1.0)
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def seq(t, keys):
    return _interp(t, keys, True)


def lin(t, keys):
    return _interp(t, keys, False)


def blink(t, times, dur=0.18):
    s = 1.0
    for b in times:
        d = abs(t - b)
        if d < dur / 2:
            s = min(s, 0.06 + 0.94 * (d / (dur / 2)) ** 2)
    return s


def during(t, t0, t1, fade=0.2):
    """1 inside [t0, t1], easing in and out over `fade` seconds."""
    return sm((t - t0) / fade) * sm((t1 - t) / fade)


def key_obj(obj, f, loc=None, rot=None, quat=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=f)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=f)
    if quat is not None:
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = quat
        obj.keyframe_insert("rotation_quaternion", frame=f)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert("scale", frame=f)


# ----------------------------------------------------------------- giraffe

G_X0, G_X1, G_Y = -6.6, -3.05, 0.3
H_X, H_Y = 0.55, 0.35
G_FREQ = 0.55            # pacing stride (Hz)
G_BLINKS = [3.4, 7.0, 10.1, 13.6, 19.2, 24.4, 25.9]


def giraffe_splits(t):
    a = seq(t, [(10.6, 0.0), (11.4, 0.3), (11.95, 0.3), (12.06, 0.6),
                (12.18, 0.54), (13.0, 0.54), (13.1, 0.84), (13.22, 0.78),
                (14.0, 0.78), (14.08, 0.94), (14.18, 0.9),
                (32.3, 0.9), (32.42, 1.5), (32.52, 1.38), (32.62, 1.43)])
    a += 0.018 * math.sin(31 * t) * during(t, 11.3, 16.5)
    return a


def giraffe_neck(t):
    walk = seq(t, [(1.8, 0), (2.3, 1), (5.6, 1), (6.1, 0)])
    b = seq(t, [(6.0, 0.0), (6.6, 0.25), (7.2, 0.25), (9.1, 1.6),
                (9.35, 1.52), (10.6, 1.52), (14.2, 1.85), (22.9, 1.85), (23.6, 0.5), (25.2, 0.5),
                (25.8, 0.4), (27.0, 0.75), (29.4, 0.75), (29.9, 0.4),
                (32.3, 0.4), (32.6, 0.95)])
    b += 0.05 * walk * math.sin(2 * math.tau * G_FREQ * t)
    b += 0.035 * math.sin(38 * t) * during(t, 9.35, 10.5, 0.1)
    return b


def giraffe_head(t):
    pitch = seq(t, [(0, 0.25), (6.0, 0.25), (6.6, 0.95), (7.2, 0.95),
                    (9.1, 1.25), (14.2, 1.05), (22.9, 1.05), (23.6, 0.1), (25.2, 0.1),
                    (25.8, 0.25), (27.0, 0.55), (29.4, 0.55), (29.9, -0.3),
                    (30.9, 0.2), (32.3, 0.2), (32.6, 0.55)])
    yaw = seq(t, [(0, 0.0), (23.5, 0.0), (23.85, -1.2), (25.0, -1.2),
                  (25.4, 0.0), (31.15, 0.0), (31.45, -0.95)])
    return pitch, yaw


def pose_giraffe(g, f, t):
    from mathutils import Quaternion
    walk = seq(t, [(1.8, 0), (2.3, 1), (5.6, 1), (6.1, 0)])
    ph = math.tau * G_FREQ * t
    swing = 0.26 * walk * math.sin(ph)
    a = giraffe_splits(t)
    x = seq(t, [(1.8, G_X0), (6.0, G_X1)])
    z = -A.GIRAFFE_LEG * (1 - math.cos(a)) \
        - A.GIRAFFE_LEG * (1 - math.cos(swing))
    z += -0.04 * sm((t - 32.42) / 0.1) * math.exp(-max(t - 32.5, 0) * 3)
    key_obj(g["root"], f, loc=(x, G_Y, z))
    key_obj(g["legs"]["FL"], f, rot=(0, swing - a, 0))
    key_obj(g["legs"]["BL"], f, rot=(0, swing + a, 0))
    key_obj(g["legs"]["FR"], f, rot=(0, -swing - a, 0))
    key_obj(g["legs"]["BR"], f, rot=(0, -swing + a, 0))
    b = giraffe_neck(t)
    for i, seg in enumerate(g["neck"]):
        key_obj(seg, f, rot=(0, (0.38 if i == 0 else 0.0) + b / 4, 0))
    pitch, yaw = giraffe_head(t)
    n = 0.38 + b + 0.12
    q = Quaternion((0, 1, 0), -n) @ Quaternion((0, 0, 1), yaw) \
        @ Quaternion((0, 1, 0), pitch)
    key_obj(g["head"], f, quat=q)
    key_obj(g["tail"], f, rot=(0.12 * math.sin(2.1 * t), 0.35
                               + 0.15 * math.sin(3.3 * t), 0))
    # eyes: blink, strain, shock, soaked, bliss
    sz = blink(t, G_BLINKS)
    sz = min(sz, 1 - 0.55 * during(t, 9.4, 10.5, 0.1))
    sz = min(sz, 1 - 0.55 * during(t, 26.9, 29.8))
    sz = min(sz, 1 - 0.85 * during(t, 31.15, 32.3, 0.1))
    sz = min(sz, 1 - 0.5 * during(t, 32.7, 40, 0.3))
    wide = 1 + 0.3 * during(t, 17.0, 18.9, 0.1)
    for eye in g["eyes"]:
        key_obj(eye, f, scale=(wide, wide, wide * sz))


def tongue_keys(reach):
    return [(6.15, 0.01), (6.35, 1.5), (6.65, 1.5), (6.85, 0.01),
            (14.5, 0.01), (16.3, reach), (23.0, reach), (23.5, 0.01),
            (30.15, 0.01), (30.55, 2.4), (31.05, 2.4), (31.15, 0.01)]


# ---------------------------------------------------------------- elephant

E_X0, E_X1, E_Y = 7.6, 2.95, 0.6
E_FREQ = 1.4
E_ARRIVE = (16.9, 19.4)


def stomp_times():
    t0, t1 = E_ARRIVE
    out, k = [], 1
    while True:
        t = t0 + k / (2 * E_FREQ)
        if t > t1 - 0.1:
            return out
        out.append(t)
        k += 1


def trunk_chain(phi, k, psi, base):
    """Tip of the trunk (root frame, x forward, z up) for joint angle phi,
    stretch k and head pitch psi."""
    x, z = base
    lens = list(A.TRUNK) + [0.12]
    for i, ln in enumerate(lens):
        th = psi + (i + 1) * phi if i < len(A.TRUNK) else psi + len(A.TRUNK) * phi
        x += -math.sin(th) * ln * k
        z += -math.cos(th) * ln * k
    return x, z


def trunk_base(psi):
    hx, hz = 0.95, A.ELEPHANT_LEG + 0.55 + 0.35
    bx, bz = 0.62, -0.05
    return (hx + bx * math.cos(psi) + bz * math.sin(psi),
            hz - bx * math.sin(psi) + bz * math.cos(psi))


def trunk_ik(target, psi):
    base = trunk_base(psi)
    best = None
    for ki in range(0, 61):
        k = 0.8 + ki * 0.025
        for pi_ in range(0, 181):
            phi = -0.75 + pi_ * 0.005
            x, z = trunk_chain(phi, k, psi, base)
            d = (x - target[0]) ** 2 + (z - target[1]) ** 2 + 0.002 * (k - 1) ** 2
            if best is None or d < best[0]:
                best = (d, phi, k)
    return best[1], best[2]


def water_level(t):
    lv = seq(t, [(20.2, WATER_TOP), (22.8, -1.42), (26.5, -1.42),
                 (29.5, -1.12)])
    return lv


def pose_elephant(e, f, t, ik_cache):
    t0, t1 = E_ARRIVE
    walk = seq(t, [(t0, 1), (t1 - 0.25, 1), (t1, 0)])
    ph = math.tau * E_FREQ * (t - t0)
    swing = 0.33 * walk * math.sin(ph)
    x = seq(t, [(t0, E_X0), (t1, E_X1)])
    z = -A.ELEPHANT_LEG * (1 - math.cos(swing)) * 0.6
    key_obj(e["root"], f, loc=(x, E_Y, z), rot=(0, 0, math.pi))
    key_obj(e["legs"]["FL"], f, rot=(0, swing, 0))
    key_obj(e["legs"]["BR"], f, rot=(0, swing, 0))
    key_obj(e["legs"]["FR"], f, rot=(0, -swing, 0))
    key_obj(e["legs"]["BL"], f, rot=(0, -swing, 0))
    psi = seq(t, [(0, 0.05), (25.0, 0.05), (25.8, -0.22), (30.2, -0.22),
                  (31.0, 0.05), (32.6, 0.05), (32.8, -0.15), (34, 0.05)])
    psi += 0.05 * walk * math.sin(2 * ph)
    key_obj(e["head"], f, rot=(0, psi, 0))
    for i, ear in enumerate(e["ears"]):
        s = -1 if i == 0 else 1
        flap = 0.12 * math.sin(2.2 * t + i) + 0.25 * walk * math.sin(2 * ph) \
            + 0.3 * during(t, 26.3, 29.3) * math.sin(9 * t)
        key_obj(ear, f, rot=(0, 0, -0.5 * s + flap * s))
    key_obj(e["tail"], f, rot=(0.15 * math.sin(2.7 * t), 0.3, 0))

    # trunk: hanging, dipping, slurping, raised to spray
    lv = water_level(t)
    hang = (None, (-0.035, 1.0))
    mode = None
    if 19.5 <= t < 23.4:
        dip = sm((t - 19.5) / 0.7)
        back = sm((t - 22.8) / 0.6)
        tgt = (1.72, max(lv, -0.85) - 0.06)
        mode = ("ik", tgt, dip * (1 - back))
    elif 25.2 <= t < 31.0:
        up = sm((t - 25.2) / 1.0) * (1 - sm((t - 30.2) / 0.8))
        wig = 0.12 * math.sin(7 * t) * during(t, 26.3, 29.3)
        mode = ("ik", (2.05 + wig, 3.35), up)
    phi, k = hang[1]
    phi += 0.06 * walk * math.sin(ph + 1)
    if mode:
        key_ = (round(mode[1][0], 2), round(mode[1][1], 2), round(psi, 2))
        if key_ not in ik_cache:
            ik_cache[key_] = trunk_ik(mode[1], psi)
        tphi, tk = ik_cache[key_]
        w = mode[2]
        phi, k = phi + (tphi - phi) * w, k + (tk - k) * w
    slurp = during(t, 20.2, 22.8, 0.1)
    for i, seg in enumerate(e["trunk"]):
        skin = next(c for c in seg.children if "Skin" in c.name)
        u = (t * 2.6 + i / 8.0) % 1.0
        bulge = 1 + 0.5 * slurp * math.exp(-((u - 0.5) / 0.1) ** 2)
        key_obj(seg, f, rot=(0, phi, 0))
        key_obj(skin, f, scale=(bulge, bulge, k))
        if i > 0:
            key_obj(seg, f, loc=(0, 0, -A.TRUNK[i - 1] * k))
    key_obj(e["tip"], f, loc=(0, 0, -0.12 * k))
    puff = seq(t, [(20.3, 0.01), (22.8, 1.55), (26.3, 1.55), (29.3, 0.01)])
    puff *= 1 + 0.04 * math.sin(12 * t) * slurp
    for c in e["cheeks"]:
        key_obj(c, f, scale=(puff, puff, puff))
    sz = blink(t, [19.9, 23.3, 31.6])
    sz = min(sz, 1 - 0.7 * during(t, 22.9, 25.1))
    sz = min(sz, 1 - 0.8 * during(t, 26.4, 29.3))
    sz = min(sz, 1 - 0.75 * during(t, 32.6, 40, 0.2))
    for eye in e["eyes"]:
        key_obj(eye, f, scale=(1, 1, sz))


# ------------------------------------------------------------------- hippo

def pose_hippo(h, base_z, f, t):
    from mathutils import Vector as V
    look = seq(t, [(0, (0.0, -1.0, 0.15)), (2.6, (0.0, -1.0, 0.15)),
                   (3.1, (-0.9, -0.5, 0.3)), (9.5, (-0.75, -0.6, 0.35)),
                   (12.0, (-0.6, -0.7, 0.5)), (16.9, (-0.6, -0.7, 0.5)),
                   (17.3, (0.9, -0.45, 0.3)), (22.9, (0.9, -0.45, 0.3)),
                   (23.1, (0.05, -1.0, 0.05)), (24.0, (0.05, -1.0, 0.05)),
                   (24.3, (0.75, -0.4, 0.7)), (26.4, (0.4, -0.8, 0.5)),
                   (30.2, (0.0, -1.0, 0.4)), (30.6, (-0.8, -0.6, 0.5)),
                   (33.0, (-0.6, -0.8, 0.2))])
    q = V(look).normalized().to_track_quat("X", "Z")
    sz = blink(t, [1.2, 4.9, 8.4, 15.6, 22.95, 23.25])
    sz = min(sz, 1 - 0.8 * during(t, 26.6, 29.6))
    sz = min(sz, 1 - 0.75 * during(t, 32.6, 40, 0.2))
    wide = 1 + 0.35 * during(t, 17.0, 19.0, 0.1) + 0.2 * during(t, 22.9, 23.9)
    for i, eye in enumerate(h["eyes"]):
        key_obj(eye, f, quat=q, scale=(wide, wide, wide * sz))
    afloat = 1 - sm((t - 20.2) / 1.0)
    bob = 0.03 * math.sin(2.1 * t) * afloat
    laugh = during(t, 32.6, 35.0, 0.1) * 0.05 * abs(math.sin(16 * t))
    key_obj(h["root"], f, loc=(H_X, H_Y, base_z + bob + laugh))
    roll = 0.16 * math.sin(8 * t) * during(t, 26.6, 29.6)
    pitch = -0.12 * during(t, 24.1, 26.4) + 0.1 * during(t, 32.6, 35)
    key_obj(h["head"], f, rot=(pitch, 0, roll))


# ------------------------------------------------------------------ camera

WIDE = ((0, -9.4, 2.9), (0, 0.5, 1.0))



def shake(t, events):
    dx = dz = 0.0
    for ts, amp in events:
        if t >= ts:
            k = amp * math.exp(-(t - ts) / 0.13)
            dx += k * math.sin(55 * (t - ts))
            dz += k * math.cos(47 * (t - ts))
    return dx, dz


# ---------------------------------------------------------------- the build

def ground_z(x, y):
    return bowl_z(math.hypot(x, y))


def animate(scene, fmt, g, h, e, pond, cam, rng):
    from mathutils import Vector as V
    fps = fmt.fps
    frames = range(scene.frame_start, scene.frame_end + 1)
    tt = lambda f: (f - 1) / fps
    hippo_z = h["root"].location.z
    ik_cache = {}
    for f in frames:
        t = tt(f)
        pose_giraffe(g, f, t)
        pose_elephant(e, f, t, ik_cache)
        pose_hippo(h, hippo_z, f, t)
        lv = water_level(t)
        lv += 0.012 * sum(math.exp(-(t - s) / 0.2) * math.sin(30 * (t - s))
                          for s in stomp_times() if t >= s)
        set_water(pond, lv)
        pond.keyframe_insert("location", frame=f)
        pond.keyframe_insert("scale", frame=f)

    def at(t, obj, local=(0, 0, 0)):
        scene.frame_set(1 + round(t * fps))
        return obj.matrix_world @ V(local)

    # tongue: long enough to stop a hair above the water
    tongue = g["tongue"]
    tongue.scale = (1, 1, 1)
    scene.frame_set(1 + round(16.3 * fps))
    base = tongue.matrix_world @ V((0, 0, 0))
    tipdir = (tongue.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
    drop = base.z - (WATER_TOP + 0.04)
    reach = max(min(drop / max(-tipdir.z, 0.2) / 0.27, 4.0), 0.5)
    print(f"giraffe mouth z at the reach: {base.z:.2f}, tongue x{reach:.2f}")
    for f in frames:
        t = tt(f)
        s = seq(t, tongue_keys(reach))
        s *= 1 + 0.04 * math.sin(40 * t) * during(t, 16.3, 20.0)
        key_obj(tongue, f, scale=(1, 1, s))

    spray(scene, fmt, e, g, rng, at)
    dust(scene, fmt, g, at)
    shoot(scene, fmt, cam, g, h, at)
    title(scene, fmt)
    scene.frame_set(1)


def drop_mat():
    if T.painterly():
        m = T.glossy("Drop", (0.55, 0.78, 0.95), rough=0.05, coat=0.0)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (0.6, 0.85, 1.0, 1)
        b.inputs["Emission Strength"].default_value = 0.35
        return m
    return T.flat("Drop", (0.7, 0.9, 1.0))


def fly(obj, fps, start, p0, v, grav, stop, scene, last=None):
    """Key a ballistic flight from `start` (s) until `stop(p)` is true."""
    f0 = 1 + round(start * fps)
    key_obj(obj, f0 - 1, loc=tuple(p0), scale=(0, 0, 0))
    f, p = f0, list(p0)
    r = obj.get("r", 1.0)
    while f <= scene.frame_end:
        dt = (f - f0) / fps
        p = [p0[0] + v[0] * dt, p0[1] + v[1] * dt,
             p0[2] + v[2] * dt - 0.5 * grav * dt * dt]
        vz = v[2] - grav * dt
        sp = math.sqrt(v[0] ** 2 + v[1] ** 2 + vz ** 2)
        stretch = 1 + min(sp * 0.06, 0.8)
        key_obj(obj, f, loc=tuple(p), scale=(r, r, r * stretch))
        if stop(p, dt) or (last and f >= last):
            break
        f += 1
    key_obj(obj, f + 1, scale=(0, 0, 0))


def spray(scene, fmt, e, g, rng, at):
    fps = fmt.fps
    mat = drop_mat()
    grav = 7.5
    for i in range(170):
        tb = 26.35 + (29.2 - 26.35) * i / 170 + rng.uniform(0, 0.02)
        p0 = at(tb, e["tip"])
        v = (rng.uniform(-3.0, 1.6), rng.uniform(-1.4, 1.0), rng.uniform(3.6, 5.6))
        r = rng.uniform(0.045, 0.085)
        d = T._object("Spray", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat,
                      outline=False)
        d["r"] = r
        fly(d, fps, tb, p0, v, grav,
            lambda p, dt: dt > 0.15 and p[2] < ground_z(p[0], p[1]) + 0.03,
            scene)
    # the last drop: an arc from the trunk straight onto the tongue
    t0, t1 = 29.95, 31.0
    p0 = at(t0, e["tip"])
    tongue = g["tongue"]
    p1 = at(t1, tongue, (0, 0, 0.25))
    T_ = t1 - t0
    v = ((p1.x - p0.x) / T_, (p1.y - p0.y) / T_,
         (p1.z - p0.z + 0.5 * grav * T_ * T_) / T_)
    d = T._object("LastDrop", T.ellipsoid_bm(1, 1, 1, segs=14, rings=8), mat,
                  outline=False)
    d["r"] = 0.1
    fly(d, fps, t0, p0, v, grav, lambda p, dt: False, scene,
        last=1 + round(t1 * fps))


def dust(scene, fmt, g, at):
    fps = fmt.fps
    mat = T.toon("Dust", (0.92, 0.72, 0.48), rough=1.0, sheen=0.0, fuzz=0)
    c = at(32.5, g["body"])
    for i in range(12):
        a = math.tau * i / 12
        dirv = (math.cos(a), math.sin(a) * 0.6)
        puff = T._object("Dust", T.ellipsoid_bm(1, 1, 1, segs=12, rings=8),
                         mat, outline=False)
        for f in range(1, scene.frame_end + 1):
            t = (f - 1) / fps
            u = (t - 32.45) / 1.1
            if u < 0 or u > 1:
                key_obj(puff, f, loc=(c.x, c.y, 0.1), scale=(0, 0, 0))
                continue
            rad = 0.5 + 1.1 * (1 - (1 - u) ** 3)
            sc = 0.28 * math.sin(math.pi * min(u * 1.4, 1)) + 0.02
            key_obj(puff, f, loc=(c.x + dirv[0] * rad, c.y + dirv[1] * rad,
                                  0.12 + 0.25 * u),
                    scale=(sc, sc, sc * 0.8))


def shoot(scene, fmt, cam, g, h, at):
    """Camera: shots and cuts, plus a shake on every stomp."""
    from mathutils import Vector as V
    fps = fmt.fps
    mouth = at(16.0, g["tongue"])
    hip = at(23.3, h["head"])
    gface = at(24.4, g["head"])
    gjoy = at(31.7, g["head"])
    events = [(s, 0.05) for s in stomp_times()] + [(32.45, 0.05),
                                                    (20.25, 0.015)]
    shots = [
        (0.0, lambda t: (lin(t, [(0, (0.0, -12.0, 3.7)), (2.4, WIDE[0])]),
                         lin(t, [(0, (0.0, 0.5, 1.5)), (2.4, WIDE[1])]))),
        (2.4, lambda t: (lin(t, [(2.4, WIDE[0]), (14.6, (-0.5, -9.0, 2.8))]),
                         lin(t, [(2.4, WIDE[1]), (14.6, (-0.6, 0.5, 0.9))]))),
        (14.6, lambda t: (tuple(mouth + V((0.95 - 0.1 * (t - 14.6),
                                           -2.7 + 0.15 * (t - 14.6), 0.2))),
                          tuple(mouth + V((0.1, 0, -0.25))))),
        (16.9, lambda t: (WIDE[0], WIDE[1])),
        (20.1, lambda t: (lin(t, [(20.1, (0.5, -7.4, 3.6)),
                                  (22.9, (0.4, -6.8, 3.2))]),
                          (0.4, 0.3, -0.4))),
        (22.9, lambda t: (tuple(hip + V((0.15, -2.5, 1.25 - 0.05 * (t - 22.9)))),
                          tuple(hip + V((0, 0, 0.05))))),
        (23.9, lambda t: (tuple(gface + V((0.25, -2.3 + 0.1 * (t - 23.9), 0.1))),
                          tuple(gface + V((0, 0, 0.02))))),
        (25.3, lambda t: ((0.0, -10.6, 3.3), (0.0, 0.5, 1.7))),
        (31.05, lambda t: (tuple(gjoy + V((0.3, -2.4 + 0.08 * (t - 31.05), 0.15))),
                           tuple(gjoy + V((0, 0, 0.05))))),
        (32.25, lambda t: (lin(t, [(32.25, (0.0, -9.0, 2.6)),
                                   (36.0, (0.0, -10.4, 3.1))]),
                           (-0.6, 0.5, 1.0))),
    ]
    cam.rotation_mode = "XYZ"
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        fn = [s for s in shots if s[0] <= t + 1e-6][-1][1]
        loc, aim = fn(t)
        dx, dz = shake(t, events)
        loc = V(loc) + V((dx, 0, dz))
        rot = (V(aim) - V(loc) + V((dx * 0.5, 0, dz * 0.5))).to_track_quat("-Z", "Y").to_euler()
        key_obj(cam, f, loc=tuple(loc), rot=tuple(rot))


def title(scene, fmt):
    from bvid.captions import screen_text
    from bvid import scene as S
    main = screen_text(scene, fmt, "THE WATERHOLE", 0, 0.58, 0.13,
                       (1.6, 1.25, 0.75))
    sub = screen_text(scene, fmt, "Ep. 1  ·  Last Drop", 0, 0.45, 0.07,
                      (1.4, 1.35, 1.25))
    S.show(main, 33.0, None, fmt.fps)
    S.show(sub, 33.4, None, fmt.fps)
