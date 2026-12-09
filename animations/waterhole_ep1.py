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
    ev.taa_render_samples = 32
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
    h["root"].location = (0.0, 0.25, bowl_z(0) + 0.05)
    e = A.elephant()
    e["root"].location = (2.95, 0.6, 0)
    e["root"].rotation_euler = (0, 0, math.pi)

    camera(scene, (0, -9.4, 2.9), (0, 0.5, 1.0), lens=30)
    return dict(g=g, h=h, e=e, pond=pond)
