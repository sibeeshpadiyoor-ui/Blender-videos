"""Short 1: why do distant mountains look blue? (aerial perspective)

Script: scripts/shorts/01-why-distant-mountains-look-blue.md
A cinematic mountain view: golden low sun, pines framing the shot, mist in
the valleys and ridges fading into blue haze. The haze is built the way the
physics works: every object fades toward the colour of sunlit air by
1 - exp(-distance x density), so turning the density to zero shows the
mountains without air between them.

    python render.py blue_mountains --format reels --quality preview --fps 24
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from bvid import scene as S
from bvid.captions import screen_text

NARRATION = [
    "Why do distant mountains look blue?",                                # 0
    "Take the air away, and they are the same grey rock as the ones "
    "nearby.",                                                            # 1
    "The blue is in the air between us.",                                 # 2
    "Sunlight is a mix of every colour.",                                 # 3
    "Air molecules scatter blue light far more than red.",                # 4
    "So every kilometre of air adds a faint blue glow, and hides a "
    "little more of the rock behind it.",                                 # 5
    "The farther the ridge, the more air, and the bluer and paler it "
    "looks.",                                                             # 6
    "Painters call it aerial perspective. Your brain uses it to judge "
    "distance.",                                                          # 7
    ("Next: if air scatters blue, why are sunsets red?", 0.4),            # 8
]

UNIT = 100.0                 # 1 Blender unit = 100 m of landscape
DENSITY = 0.0055             # haze per unit of distance (about 18 km to 1/e)
HAZE = (0.50, 0.63, 0.82)    # sunlit air
HAZE_GLOW = 1.05
WHITE, YELLOW = (1.0, 1.0, 1.0), (1.0, 0.70, 0.18)

# Ridges: (distance in units, peak height, seed, snow line or None, label)
RIDGES = [
    (12, 5.0, 3, None, "1 km"),
    (32, 13.0, 7, None, "3 km"),
    (80, 34.0, 11, 26.0, "8 km"),
    (180, 85.0, 19, 58.0, "18 km"),
    (400, 210.0, 23, 135.0, "40 km"),
]


# --- Materials -----------------------------------------------------------------

HAZE_NODES = []      # every haze density value, keyed together


def hazed(mat):
    """Fade `mat` toward sunlit air with distance from the camera."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    surface = out.inputs["Surface"].links[0].from_socket
    cam = nodes.new("ShaderNodeCameraData")
    density = nodes.new("ShaderNodeValue")
    density.outputs[0].default_value = DENSITY
    HAZE_NODES.append(density)
    mul = nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    links.new(cam.outputs["View Distance"], mul.inputs[0])
    links.new(density.outputs[0], mul.inputs[1])
    neg = nodes.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    links.new(mul.outputs[0], neg.inputs[0])
    exp = nodes.new("ShaderNodeMath")
    exp.operation = "EXPONENT"
    links.new(neg.outputs[0], exp.inputs[0])
    fac = nodes.new("ShaderNodeMath")
    fac.operation = "SUBTRACT"
    fac.inputs[0].default_value = 1.0
    links.new(exp.outputs[0], fac.inputs[1])
    air = nodes.new("ShaderNodeEmission")
    air.inputs["Color"].default_value = (*HAZE, 1)
    air.inputs["Strength"].default_value = HAZE_GLOW
    mix = nodes.new("ShaderNodeMixShader")
    links.new(fac.outputs[0], mix.inputs["Fac"])
    links.new(surface, mix.inputs[1])
    links.new(air.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def ground(name, rock, top, snow_line=None, grass=None, grass_line=0.0):
    """Rock with optional grass low down and snow high up, broken by noise."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.9
    scale = top / 10
    geo = nodes.new("ShaderNodeNewGeometry")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geo.outputs["Position"], xyz.inputs[0])
    tex = nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 0.6 / scale
    tex.inputs["Detail"].default_value = 6.0
    links.new(geo.outputs["Position"], tex.inputs["Vector"])
    # Height, wobbled by noise, decides grass / rock / snow.
    wob = nodes.new("ShaderNodeMath")
    wob.operation = "MULTIPLY_ADD"
    links.new(tex.outputs["Fac"], wob.inputs[0])
    wob.inputs[1].default_value = 0.35 * scale * 10
    links.new(xyz.outputs["Z"], wob.inputs[2])
    color = nodes.new("ShaderNodeValToRGB")
    ramp = color.color_ramp
    ramp.elements[0].color = (*rock, 1)
    ramp.elements[1].color = (*rock, 1)
    links.new(wob.outputs[0], color.inputs["Fac"])
    span = top * 1.25
    ramp.elements[1].position = 1.0
    if grass is not None:
        ramp.elements[0].color = (*grass, 1)
        e = ramp.elements.new(min(grass_line / span, 0.95))
        e.color = (*rock, 1)
    if snow_line is not None:
        e = ramp.elements.new(min(snow_line / span, 0.98))
        e.color = (*rock, 1)
        ramp.elements[-1].color = (0.92, 0.93, 0.95, 1)
    norm = nodes.new("ShaderNodeMath")
    norm.operation = "DIVIDE"
    norm.inputs[1].default_value = span
    links.new(wob.outputs[0], norm.inputs[0])
    links.new(norm.outputs[0], color.inputs["Fac"])
    # A little light/dark variation so the slopes are not flat colour.
    vary = nodes.new("ShaderNodeMix")
    vary.data_type = "RGBA"
    vary.blend_type = "MULTIPLY"
    vary.inputs["Factor"].default_value = 0.45
    links.new(color.outputs["Color"], vary.inputs["A"])
    links.new(tex.outputs["Color"], vary.inputs["B"])
    links.new(vary.outputs["Result"], bsdf.inputs["Base Color"])
    return hazed(mat)


def plain(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return hazed(mat)


# --- Landscape ----------------------------------------------------------------

def mesh_from(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    return obj


def grid(name, x0, x1, y0, y1, nx, ny, height, mat):
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            verts.append((x, y, height(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_from(name, verts, faces, mat)


def fbm(x, y, seed, octaves=5):
    total, amp, freq = 0.0, 1.0, 1.0
    for k in range(octaves):
        total += amp * noise.noise(Vector((x * freq + seed * 17.3,
                                           y * freq - seed * 9.1, seed + k)))
        amp *= 0.5
        freq *= 2.1
    return total


def ridge(dist, peak, seed, snow, mat):
    """A mountain range across the view at `dist`, `peak` units high."""
    half = dist * 0.75 + 20
    depth = dist * 0.35 + 6

    def ridged(x, y, octaves=6):
        """Sharp crests: folded noise, so peaks come to points."""
        total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
        for k in range(octaves):
            n = noise.noise(Vector((x * freq + seed * 13.1,
                                    y * freq - seed * 7.7, seed + k * 3.3)))
            total += amp * (1.0 - abs(n)) ** 2
            norm += amp
            amp *= 0.5
            freq *= 2.0
        return total / norm

    def height(x, y):
        u = (y - dist) / depth                    # 0 at the front foot
        if u <= 0 or u >= 1:
            return -1.0
        across = 0.45 + 0.55 * (0.5 + 0.5 * fbm(x / (peak * 3.0), 0.0, seed, 3))
        crest = ridged(x / (peak * 1.1), u * 1.5)
        body = math.sin(math.pi * u) ** 0.7
        return peak * across * body * (0.25 + 0.9 * crest) - 1.0

    return grid(f"Ridge{dist}", -half, half, dist, dist + depth,
                220, 60, height, mat)


def hill_height(x, y):
    """The hilltop we stand on, dropping away into the valley."""
    drop = 1.6 * math.exp(-((y + 1.5) / 2.6) ** 2)
    sides = 0.25 * (x / 6.0) ** 2
    return drop + sides + 0.08 * fbm(x * 0.4, y * 0.4, 5) - 0.25


def pine_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.035,
                          radius2=0.03, depth=0.25,
                          matrix=Matrix.Translation((0, 0, 0.125)))
    tiers = 7
    for i in range(tiers):
        k = i / (tiers - 1)
        r, z, h = 0.34 * (1 - 0.82 * k), 0.22 + 1.05 * k, 0.42 - 0.12 * k
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r,
                              radius2=0.0, depth=h,
                              matrix=Matrix.Translation((0, 0, z + h / 2)))
    me = bpy.data.meshes.new("Pine")
    bm.to_mesh(me)
    bm.free()
    return me


def forest(mat):
    me = pine_mesh()
    me.materials.append(mat)
    rng = random.Random(4)
    spots = []
    for _ in range(420):
        y = rng.uniform(1.0, 9.0)
        side = rng.choice((-1, 1))
        # Thick on both edges of the frame, open in the middle.
        x = side * rng.uniform(0.6 + 0.30 * y, 4.5 + 0.6 * y)
        spots.append((x, y))
    for _ in range(40):
        spots.append((rng.uniform(-6, 6), rng.uniform(4.5, 8.0)))
    # Big pines right beside the camera frame the shot in silhouette.
    heroes = [(-1.55, 0.2, 1.5), (-1.75, 1.0, 1.3), (1.5, 0.5, 1.6),
              (1.8, 1.5, 1.25), (-1.35, 1.9, 1.05), (1.3, 2.3, 1.0)]
    for x, y, size in heroes:
        spots.append((x, y, size))
    for spot in spots:
        x, y = spot[:2]
        tree = bpy.data.objects.new("Pine", me)
        bpy.context.scene.collection.objects.link(tree)
        s = spot[2] if len(spot) == 3 else \
            rng.uniform(0.45, 1.35) * (1.0 if y < 3 else 0.75)
        tree.location = (x, y, hill_height(x, y) - 0.03)
        tree.scale = (s, s, s * rng.uniform(0.9, 1.3))
        tree.rotation_euler = (rng.uniform(-0.04, 0.04), 0, rng.uniform(0, 6.3))


def mist(y, z, width, depth, strength, seed):
    """A thin sheet of valley mist: soft noise, see-through, glowing."""
    mat = bpy.data.materials.new(f"Mist{seed}")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    tex = nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3.0
    tex.inputs["Detail"].default_value = 4.0
    tex.noise_dimensions = "4D"
    tex.inputs["W"].default_value = seed
    links.new(coord.outputs["Generated"], tex.inputs["Vector"])
    # Fade to nothing at the sheet's edges.
    grad = nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0)
    sub = nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    links.new(coord.outputs["Generated"], sub.inputs[0])
    scale = nodes.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (2.0, 2.0, 0.0)
    links.new(sub.outputs[0], scale.inputs[0])
    links.new(scale.outputs[0], grad.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.75
    links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    amount = nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    links.new(ramp.outputs["Color"], amount.inputs[0])
    links.new(grad.outputs["Fac"], amount.inputs[1])
    amount2 = nodes.new("ShaderNodeMath")
    amount2.operation = "MULTIPLY"
    amount2.inputs[1].default_value = strength
    links.new(amount.outputs[0], amount2.inputs[0])
    glow = nodes.new("ShaderNodeEmission")
    glow.inputs["Color"].default_value = (0.85, 0.88, 0.95, 1)
    glow.inputs["Strength"].default_value = 1.3
    clear = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(amount2.outputs[0], mix.inputs["Fac"])
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(glow.outputs[0], mix.inputs[2])
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(mix.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y + depth / 2, z))
    sheet = bpy.context.object
    sheet.name = "Mist"
    sheet.scale = (width, depth, 1)
    sheet.data.materials.append(mat)
    sheet.visible_shadow = False
    return sheet


# --- Sky and sun ---------------------------------------------------------------

SUN_DIR = Vector((-0.80, 0.42, 0.43)).normalized()   # towards the sun


def sky(scene):
    """Gradient sky with a warm glow around the low sun."""
    world = scene.world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], xyz.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*[c * 1.08 for c in HAZE], 1)
    els[1].position, els[1].color = 0.55, (0.10, 0.25, 0.60, 1)
    links.new(xyz.outputs["Z"], ramp.inputs["Fac"])
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = tuple(SUN_DIR)
    links.new(coord.outputs["Generated"], dot.inputs[0])
    clamp = nodes.new("ShaderNodeMath")
    clamp.operation = "MAXIMUM"
    clamp.inputs[1].default_value = 0.0
    links.new(dot.outputs["Value"], clamp.inputs[0])
    halo = nodes.new("ShaderNodeMath")
    halo.operation = "POWER"
    halo.inputs[1].default_value = 5.0
    links.new(clamp.outputs[0], halo.inputs[0])
    core = nodes.new("ShaderNodeMath")
    core.operation = "POWER"
    core.inputs[1].default_value = 900.0
    links.new(clamp.outputs[0], core.inputs[0])
    both = nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY_ADD"
    both.inputs[1].default_value = 25.0
    links.new(core.outputs[0], both.inputs[0])
    links.new(halo.outputs[0], both.inputs[2])
    warm = nodes.new("ShaderNodeMix")
    warm.data_type = "RGBA"
    warm.blend_type = "ADD"
    warm.inputs["B"].default_value = (1.0, 0.62, 0.30, 1)
    links.new(both.outputs[0], warm.inputs["Factor"])
    links.new(ramp.outputs["Color"], warm.inputs["A"])
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    links.new(warm.outputs["Result"], bg.inputs["Color"])
    out = nodes.new("ShaderNodeOutputWorld")
    links.new(bg.outputs[0], out.inputs["Surface"])
    return bg.inputs["Strength"], warm.inputs["B"]


def sun_light():
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = 6.0
    data.color = (1.0, 0.72, 0.45)
    data.angle = math.radians(1.5)
    sun = bpy.data.objects.new("Sun", data)
    bpy.context.scene.collection.objects.link(sun)
    sun.rotation_euler = (-SUN_DIR).to_track_quat("-Z", "Y").to_euler()
    return sun


# --- On-screen physics -----------------------------------------------------------

def glow_mat(name, color, strength):
    mat = S.emissive(name, color, strength)
    return mat, mat.node_tree.nodes["Emission"].inputs["Strength"]


def world_label(scene, text, location, size, color):
    """Outlined text standing in the landscape, facing the camera."""
    bpy.ops.object.text_add(location=location, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = "Label"
    obj.data.body = text
    obj.data.font = S.maths_font() or obj.data.font
    obj.data.align_x = obj.data.align_y = "CENTER"
    obj.data.size = size
    obj.data.materials.append(S.emissive("LabelInk", color, 1.0))
    dark = S.emissive("LabelEdge", (0.005, 0.006, 0.01))
    data = obj.data.copy()
    data.materials.clear()
    data.materials.append(dark)
    for i in range(8):
        a = math.tau * i / 8
        edge = bpy.data.objects.new("LabelEdge", data)
        scene.collection.objects.link(edge)
        edge.parent = obj
        edge.location = (0.05 * size * math.cos(a), 0.05 * size * math.sin(a),
                         -0.02 * size)
    for part in [obj] + list(obj.children):
        part.visible_shadow = part.visible_diffuse = part.visible_glossy = False
    return obj


def ball(name, location, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location,
                                         segments=12, ring_count=6)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.visible_shadow = False
    return obj


# --- Build ---------------------------------------------------------------------

def build(scene, fmt, timeline):
    fps, tl = fmt.fps, timeline
    last = scene.frame_end
    s, e = tl.start, tl.end

    def frame(t):
        return 1 + round(t * fps)

    scene.cycles.samples = min(scene.cycles.samples, 16)
    scene.cycles.max_bounces = 4
    scene.cycles.transparent_max_bounces = 16
    scene.render.use_persistent_data = True

    sky_strength, sky_warm = sky(scene)
    sun = sun_light()

    rock = (0.24, 0.21, 0.18)
    for dist, peak, seed, snow, _ in RIDGES:
        grass = (0.06, 0.13, 0.03) if dist < 100 else None
        ridge(dist, peak, seed, snow,
              ground(f"Rock{dist}", rock, peak, snow, grass, peak * 0.35))
    grid("Valley", -300, 300, 4, 420, 60, 60,
         lambda x, y: -1.0 + 0.3 * fbm(x / 20, y / 20, 2, 3),
         plain("ValleyFloor", (0.05, 0.10, 0.03), 0.95))
    grid("Hill", -7, 7, -4, 9, 90, 80, hill_height,
         ground("HillGround", (0.20, 0.16, 0.11), 3.0, None,
                (0.05, 0.13, 0.025), 1.6))
    forest(plain("PineNeedles", (0.025, 0.06, 0.035), 0.85))
    # Mist lies in the valleys between the ridges.
    for y, z, w, d, k, seed in ((21, 2.0, 60, 14, 0.85, 1.0),
                                (48, 5.5, 160, 36, 0.8, 2.0),
                                (112, 14.0, 360, 80, 0.7, 3.0),
                                (250, 32.0, 760, 170, 0.6, 4.0)):
        mist(y, z, w, d, k, seed)

    # --- Camera: a slow, rising push out over the valley ---------------------
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.lens = 30
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 36
    cam_data.clip_start = 0.05
    cam_data.clip_end = 3000
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.rotation_mode = "QUATERNION"
    eye0, eye1 = Vector((0.1, -1.0, 2.05)), Vector((-0.1, 2.2, 2.45))
    aim0, aim1 = Vector((0.0, 120, 16.0)), Vector((-2.0, 120, 14.0))
    for f in range(1, last + 2):
        u = S.smoothstep((f - 1) / max(last, 1))
        eye, aim = eye0.lerp(eye1, u), aim0.lerp(aim1, u)
        S.key(cam, f, location=eye,
              rotation_quaternion=(aim - eye).to_track_quat("-Z", "Y"))

    # --- The haze: off while we "take the air away", then back ------------------
    off0, off1 = s(1) + 0.4, s(1) + 1.6
    on0, on1 = s(2) + 0.1, s(2) + 1.6
    for node in HAZE_NODES:
        value = node.outputs[0]
        for t, v in ((0, DENSITY), (off0, DENSITY), (off1, 0.0), (on0, 0.0),
                     (on1, DENSITY)):
            value.default_value = v
            value.keyframe_insert("default_value", frame=frame(t))

    # --- Sunlight splitting on air molecules -----------------------------------
    # A beam crosses the valley; grey molecules sit in it; blue light leaves
    # them in every direction while the rest of the beam carries on, warmer.
    beam_mat = bpy.data.materials.new("Beam")
    beam_mat.use_nodes = True
    nodes, links = beam_mat.node_tree.nodes, beam_mat.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Generated"], xyz.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1.0, 0.97, 0.92, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.55, 0.20, 1)
    links.new(xyz.outputs["Z"], ramp.inputs["Fac"])
    em = nodes.new("ShaderNodeEmission")
    links.new(ramp.outputs["Color"], em.inputs["Color"])
    beam_strength = em.inputs["Strength"]
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(em.outputs[0], out.inputs["Surface"])

    start, end = Vector((-2.6, 9.0, 5.6)), Vector((2.6, 9.0, 3.2))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=(end - start).length,
                                        vertices=16)
    beam = bpy.context.object
    beam.name = "Sunbeam"
    beam.data.materials.append(beam_mat)
    beam.visible_shadow = False
    beam.location = (start + end) / 2
    beam.rotation_euler = (end - start).to_track_quat("Z", "Y").to_euler()
    # Generated Z runs 0 -> 1 from the start (white) to the end (warm).

    grey, _ = glow_mat("Molecule", (0.55, 0.58, 0.62), 1.2)
    blue, blue_strength = glow_mat("ScatteredBlue", (0.08, 0.32, 1.0), 2.5)
    rng = random.Random(9)
    molecules = [ball("Molecule", start.lerp(end, (i + 0.5) / 7)
                      + Vector((0, 0, rng.uniform(-0.05, 0.05))), 0.07, grey)
                 for i in range(7)]
    show0, show1 = s(3) - 0.2, s(5) + 0.6
    beam_on = [(0, 0.0), (show0, 0.0), (show0 + 0.8, 2.2), (show1 - 0.6, 2.2),
               (show1, 0.0)]
    for t, v in beam_on:
        beam_strength.default_value = v
        beam_strength.keyframe_insert("default_value", frame=frame(t))
    S.show(beam, show0, show1, fps)
    for m in molecules:
        S.show(m, s(3) + 0.6, show1, fps)

    # Blue photons leave the molecules, over and over, in all directions.
    prefs = bpy.context.preferences.edit
    interp, prefs.keyframe_new_interpolation_type = \
        prefs.keyframe_new_interpolation_type, "LINEAR"
    sparks = []
    for k in range(70):
        mol = molecules[k % len(molecules)]
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 0.4),
                    rng.uniform(-0.7, 1))).normalized()
        spark = ball("Photon", mol.location, 0.06, blue)
        t0 = s(4) + 0.1 + rng.uniform(0, 3.0)
        cycle = 1.6
        f = frame(s(4) - 0.1)
        S.key(spark, 1, scale=(0, 0, 0), location=mol.location)
        S.key(spark, f, scale=(0, 0, 0), location=mol.location)
        t = t0
        while t < show1 - 0.2:
            S.key(spark, frame(t), scale=(0, 0, 0), location=mol.location)
            S.key(spark, frame(t) + 1, scale=(1, 1, 1),
                  location=mol.location + d * 0.05)
            S.key(spark, frame(t + cycle) - 1, scale=(0.6, 0.6, 0.6),
                  location=mol.location + d * 1.8)
            S.key(spark, frame(t + cycle), scale=(0, 0, 0),
                  location=mol.location + d * 1.85)
            t += cycle + rng.uniform(0.0, 0.6)
        sparks.append(spark)
    prefs.keyframe_new_interpolation_type = interp

    # --- Distance labels on each ridge ----------------------------------------
    labels = []
    for i, (dist, peak, _, _, text) in enumerate(RIDGES):
        x = (-0.18 + 0.09 * i) * dist
        z = peak * 0.95
        size = 0.075 * dist + 0.4
        lab = world_label(scene, text, (x, dist - 1, z), size, WHITE)
        t_in = s(5) + 0.6 + i * 0.55
        S.show(lab, t_in, s(8), fps)
        labels.append(lab)

    # --- Teaser: the sun sinks and warms ---------------------------------------
    t0, t1 = s(8), tl.total
    sun_data = sun.data
    for t, energy, col, warm in ((0, 6.0, (1.0, 0.72, 0.45), (1.0, 0.62, 0.30)),
                                 (t0, 6.0, (1.0, 0.72, 0.45), (1.0, 0.62, 0.30)),
                                 (t1, 2.6, (1.0, 0.52, 0.25), (1.0, 0.38, 0.12))):
        sun_data.energy, sun_data.color = energy, col
        sun_data.keyframe_insert("energy", frame=frame(t))
        sun_data.keyframe_insert("color", frame=frame(t))
        sky_warm.default_value = (*warm, 1)
        sky_warm.keyframe_insert("default_value", frame=frame(t))

    # --- Captions ---------------------------------------------------------------
    def caption(text, t_in, t_out, color=WHITE, y=-0.42, size=0.085):
        S.show(screen_text(scene, fmt, text, 0, y, size, color), t_in, t_out, fps)

    caption("Why are distant\nmountains blue?", 0.3, s(1), YELLOW, y=0.6,
            size=0.11)
    caption("Without air:\nthe same grey rock", off1, s(2))
    caption("The blue is in the air", s(2), s(3))
    caption("Sunlight: every colour", s(3), s(4))
    caption("Air scatters blue\nabout 5x more than red", s(4), s(5))
    caption("More air = more blue glow", s(5), s(6))
    caption("Farther = bluer, paler", s(6), s(7))
    caption("Aerial perspective", s(7), s(8), YELLOW, size=0.1)
    caption("Next: why are\nsunsets red?", s(8), None, YELLOW, y=0.6, size=0.11)
