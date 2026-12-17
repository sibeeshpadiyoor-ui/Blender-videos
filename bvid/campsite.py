"""Dusk campsite cast and set for Wondoodle's "Toasty".

Ember the baby dragon, his marshmallow stick, a log seat, a cold stone fire
pit, a tent and a pine tree (each with a burnt twin that starts hidden), a
few birds, and a forest clearing at dusk.  Builders face +X and return a
dict of parts to animate.
"""
import math

from animations import waterhole_ep1 as W
from bvid import toon as T

LOG_TOP = 0.32              # Ember sits here
SEAT = (0.0, 0.0)
PIT = (0.75, 0.0)           # the cold fire pit in front of him
TENT = (-1.3, 1.6)
PINE = (1.4, 2.0)
LOG_R = 0.16

ORANGE = (0.95, 0.5, 0.15)
CREAM = (1.0, 0.88, 0.62)
HORN = (0.98, 0.72, 0.3)
BURNT = (0.08, 0.07, 0.07)


def _bpy():
    import bpy
    return bpy


# ------------------------------------------------------------------- dragon

def glow_mat(name):
    """Belly glow: transparent at factor 0, hot orange light at factor 1.
    Animate the 'Glow' value node."""
    bpy = _bpy()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tr = N("ShaderNodeBsdfTransparent")
    em = N("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.62, 0.12, 1)
    em.inputs["Strength"].default_value = 6.0
    val = N("ShaderNodeValue")
    val.name = "Glow"
    val.outputs[0].default_value = 0.0
    mix = N("ShaderNodeMixShader")
    L(val.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[0], out.inputs[0])
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def dragon(name="Ember"):
    scale = T.toon(name + "Scales", ORANGE)
    belly_m = T.toon(name + "Belly", CREAM)
    horn = T.toon(name + "Horn", HORN)
    wing_m = T.toon(name + "Wing", (1.0, 0.66, 0.3))
    blush = T.toon(name + "Blush", (1.0, 0.42, 0.32))
    dark = T.toon(name + "Nostril", (0.35, 0.1, 0.05))
    mouth_m = T.toon(name + "MouthIn", (0.45, 0.08, 0.08))
    tooth = T.toon(name + "Tooth", (1.0, 0.98, 0.92))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root)
    T.ellipsoid(name + "Torso", (0.2, 0.19, 0.23), scale, body, loc=(0, 0, 0.21))
    belly = T.pivot(name + "BellyPivot", body, loc=(0.08, 0, 0.19))
    T.ellipsoid(name + "BellyPatch", (0.13, 0.15, 0.17), belly_m, belly,
                outline=False)
    glow = T.ellipsoid(name + "Glow", (0.145, 0.165, 0.185), glow_mat(name + "GlowM"),
                       belly, loc=(0.005, 0, 0), outline=False)

    # legs: stubby thighs, feet dangling over the front of the log
    feet = []
    for side, s in (("L", -1), ("R", 1)):
        T.ellipsoid(name + "Thigh", (0.11, 0.075, 0.07), scale, body,
                    loc=(0.1, 0.1 * s, 0.05))
        f = T.pivot(name + "Foot" + side, body, loc=(0.2, 0.11 * s, -0.04))
        T.ellipsoid(name + "Foot", (0.07, 0.055, 0.05), scale, f)
        for k in (-1, 0, 1):
            T.ellipsoid(name + "Toe", (0.015, 0.014, 0.014), tooth, f,
                        loc=(0.065, 0.025 * k, -0.01), outline=False)
        feet.append(f)

    head = T.pivot(name + "Head", body, loc=(0.06, 0, 0.5))
    T.ellipsoid(name + "Skull", (0.17, 0.165, 0.15), scale, head)
    snout = T.ellipsoid(name + "Snout", (0.12, 0.115, 0.08), scale, head,
                        loc=(0.14, 0, -0.045))
    nostrils = [T.ellipsoid(name + "Nostril" + side, (0.012, 0.016, 0.01), dark,
                            head, loc=(0.255, 0.04 * s, -0.025), outline=False)
                for side, s in (("L", -1), ("R", 1))]
    T.ellipsoid(name + "Mouth", (0.07, 0.085, 0.03), mouth_m, head,
                loc=(0.17, 0, -0.1), outline=False)
    for s in (-1, 1):
        T.ellipsoid(name + "Fang", (0.01, 0.01, 0.016), tooth, head,
                    loc=(0.22, 0.045 * s, -0.098), outline=False)
    jaw = T.pivot(name + "Jaw", head, loc=(0.02, 0, -0.08))
    T.ellipsoid(name + "Chin", (0.11, 0.085, 0.032), belly_m, jaw,
                loc=(0.13, 0, -0.025))
    cheeks = []
    for side, s in (("L", -1), ("R", 1)):
        c = T.pivot(name + "Cheek" + side, head, loc=(0.1, 0.12 * s, -0.06))
        T.ellipsoid(name + "CheekBall", (0.06, 0.05, 0.05), scale, c)
        T.ellipsoid(name + "Blush", (0.03, 0.012, 0.02), blush, c,
                    loc=(0.025, 0.04 * s, 0.01), outline=False)
        cheeks.append(c)
    eyes = [T.eye(name + "Eye" + side, head, (0.1, 0.08 * s, 0.05), 0.058,
                  toward=(1, 0.42 * s, 0.08), pupil=0.6)
            for side, s in (("L", -1), ("R", 1))]
    brows = []
    for side, s in (("L", -1), ("R", 1)):
        b = T.pivot(name + "Brow" + side, head, loc=(0.11, 0.075 * s, 0.1))
        T.ellipsoid(name + "BrowRidge", (0.02, 0.045, 0.014),
                    T.toon(name + "BrowM", (0.8, 0.36, 0.1)), b, outline=False)
        brows.append(b)
    horns = []
    for s in (-1, 1):
        h = T.limb(name + "Horn", 0.032, 0.01, 0.11, horn, head, axis="Z",
                   loc=(-0.03, 0.085 * s, 0.11), rot=(0.35 * s, -0.45, 0))
        horns.append(h)
    # a little row of back spikes
    for k in range(3):
        T.limb(name + "Spike", 0.025, 0.006, 0.06, horn, body, axis="Z",
               loc=(-0.17 + 0.03 * k, 0, 0.36 - 0.12 * k),
               rot=(0, -1.0 - 0.2 * k, 0), outline=0.008)

    wings = []
    for side, s in (("L", -1), ("R", 1)):
        w = T.pivot(name + "Wing" + side, body, loc=(-0.12, 0.12 * s, 0.36),
                    rot=(0.5 * s, 0, 0))
        for k, (x, z, r) in enumerate(((-0.05, 0.1, 0.1), (-0.12, 0.04, 0.08),
                                       (-0.15, -0.03, 0.06))):
            T.ellipsoid(name + "WingWeb", (r, 0.01, r * 0.85), wing_m, w,
                        loc=(x, 0, z), rot=(0, 0.3 * k, 0), outline=0.008)
        T.ellipsoid(name + "WingArm", (0.02, 0.02, 0.1), scale, w,
                    loc=(-0.02, 0, 0.1), rot=(0, -0.6, 0), outline=0.008)
        wings.append(w)

    arms = []
    hand_R = None
    for side, s in (("L", -1), ("R", 1)):
        a = T.pivot(name + "Arm" + side, body, loc=(0.08, 0.15 * s, 0.3),
                    rot=(0.2 * s, -1.0, 0))
        T.limb(name + "Arm", 0.04, 0.032, 0.13, scale, a)
        T.ellipsoid(name + "Paw", (0.038, 0.035, 0.035), scale, a,
                    loc=(0, 0, -0.15))
        if s == 1:
            hand_R = T.pivot(name + "HandR", a, loc=(0.0, 0, -0.16))
        arms.append(a)

    # tail: a chain of segments curling round the log towards the camera
    tail = []
    parent, loc = body, (-0.16, -0.05, 0.06)
    radii = (0.07, 0.058, 0.046, 0.034, 0.024)
    for k, r in enumerate(radii):
        seg = T.pivot(name + f"Tail{k}", parent, loc=loc,
                      rot=(0, 0, (math.pi + 0.6) if k == 0 else 0.45))
        T.limb(name + "TailSeg", r, radii[k + 1] if k + 1 < len(radii) else r * 0.7,
               0.12, scale, seg, axis="X")
        tail.append(seg)
        parent, loc = seg, (0.11, 0, 0)
    T.ellipsoid(name + "Spade", (0.05, 0.045, 0.012), horn, parent,
                loc=(0.15, 0, 0), rot=(math.pi / 2, 0, 0))
    tail_tip = T.pivot(name + "TailTip", parent, loc=(0.18, 0, 0.0))
    return dict(root=root, body=body, belly=belly, glow=glow, head=head,
                snout=snout, jaw=jaw, cheeks=cheeks, nostrils=nostrils,
                eyes=eyes, brows=brows, horns=horns, wings=wings, arms=arms,
                hand_R=hand_R, tail=tail, tail_tip=tail_tip, feet=feet)


# --------------------------------------------------------------------- stick

def _marsh(name, color, parent, loc):
    m = T.toon(name, color, rough=0.95, sheen=0.2, fuzz=0.2)
    prof = [(0.0, -0.045), (0.032, -0.045), (0.042, -0.035), (0.045, 0.0),
            (0.042, 0.035), (0.032, 0.045), (0.0, 0.045)]
    return T.solid(name, prof, m, parent, loc=loc, axis="X", outline=0.008)


def stick(name="Stick"):
    wood = T.toon(name + "Wood", (0.55, 0.38, 0.22))
    root = T.pivot(name)
    T.limb(name + "Rod", 0.012, 0.008, 0.62, wood, root, axis="X",
           loc=(-0.04, 0, 0), outline=0.005)
    tip = T.pivot(name + "Tip", root, loc=(0.54, 0, 0))
    marsh = _marsh(name + "Marsh", (0.97, 0.95, 0.9), tip, (0, 0, 0))
    gold = _marsh(name + "MarshGold", (0.85, 0.52, 0.18), tip, (0, 0, 0))
    gold.scale = (0, 0, 0)
    return dict(root=root, tip=tip, marsh=marsh, marsh_gold=gold)


# --------------------------------------------------------------------- birds

def birds(n=3):
    body_m = T.toon("BirdBody", (0.32, 0.42, 0.7))
    beak = T.toon("BirdBeak", (1.0, 0.7, 0.2))
    out = []
    for k in range(n):
        r = T.pivot(f"Bird{k}")
        T.ellipsoid("BirdBody", (0.06, 0.045, 0.045), body_m, r)
        T.ellipsoid("BirdHead", (0.035, 0.035, 0.035), body_m, r,
                    loc=(0.05, 0, 0.04))
        T.ellipsoid("BirdBeak", (0.018, 0.01, 0.008), beak, r,
                    loc=(0.088, 0, 0.04), outline=False)
        T.eye(f"Bird{k}Eye", r, (0.07, -0.02, 0.05), 0.012, toward=(1, -0.6, 0))
        for s in (-1, 1):
            w = T.pivot(f"Bird{k}Wing", r, loc=(0, 0.04 * s, 0.02))
            T.ellipsoid("BirdWing", (0.05, 0.035, 0.008), body_m, w,
                        loc=(-0.01, 0.025 * s, 0), outline=0.004)
        out.append(r)
    return out


# ----------------------------------------------------------------------- set

def _patch(name, mat, cx, cy, rx, ry, z, segs=48):
    verts = [(cx, cy, z)]
    for k in range(segs):
        a = math.tau * k / segs
        wob = 1 + 0.06 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)
        verts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a), z))
    faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]
    return T.mesh_object(name, verts, faces, mat, smooth=False)


def _pine(name, loc, s, trunk_m, needle_m):
    root = T.pivot(name, loc=loc)
    root.scale = (s, s, s)
    T.limb(name + "Trunk", 0.1, 0.06, 0.6, trunk_m, root, axis="Z", outline=0.02)
    for k, (z, r, h) in enumerate(((0.35, 0.75, 0.9), (0.85, 0.58, 0.8),
                                   (1.3, 0.4, 0.7))):
        T.solid(name + "Tier", [(0.0, 0.0), (r, 0.0), (r * 0.9, 0.08),
                                (0.0, h)], needle_m, root, loc=(0, 0, z),
                outline=0.025)
    return root


def _burnt_pine(name, loc, s, mat, ember_m):
    root = T.pivot(name, loc=loc)
    root.scale = (s, s, s)
    T.limb(name + "Trunk", 0.09, 0.025, 1.9, mat, root, axis="Z", outline=0.015)
    for z, a, l in ((0.7, 0.4, 0.35), (1.0, 3.0, 0.3), (1.35, 1.5, 0.22),
                    (0.55, 4.4, 0.28)):
        T.limb(name + "Branch", 0.03, 0.012, l, mat, root, axis="X",
               loc=(0, 0, z), rot=(0, -0.5, a), outline=0.01)
    for z in (0.4, 0.9, 1.25):
        T.ellipsoid(name + "Ember", (0.03, 0.03, 0.02), ember_m, root,
                    loc=(0.07, -0.03, z), outline=False)
    return root


def _tent(name, loc, cloth, dark):
    """A-frame tent, ridge along X, door facing -Y-ish toward the camera."""
    root = T.pivot(name, loc=loc, rot=(0, 0, -0.8))
    w, d, h = 0.55, 0.65, 0.75
    v = [(-d, -w, 0), (d, -w, 0), (d, w, 0), (-d, w, 0), (-d, 0, h), (d, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    tent = T.mesh_object(name + "Cloth", v, f, cloth, smooth=False)
    tent.parent = root
    door = T.mesh_object(name + "Door",
                         [(d + 0.005, -0.26, 0), (d + 0.005, 0.26, 0),
                          (d + 0.005, 0, 0.6)], [(0, 1, 2)], dark, smooth=False)
    door.parent = root
    for x in (-d, d):
        T.limb(name + "Pole", 0.012, 0.012, h + 0.08, dark, root, axis="Z",
               loc=(x * 1.02, 0, 0), outline=False)
    return root


def _burnt_tent(name, loc, mat, rag):
    root = T.pivot(name, loc=loc, rot=(0, 0, -0.8))
    d, w, h = 0.65, 0.55, 0.75
    lean = math.atan2(w, h)
    for x in (-d, d):
        for s in (-1, 1):
            T.limb(name + "Pole", 0.018, 0.014, math.hypot(w, h), mat, root,
                   axis="Z", loc=(x, w * s, 0), rot=(lean * s, 0, 0), outline=0.008)
    T.limb(name + "Ridge", 0.016, 0.016, 2 * d, mat, root, axis="X",
           loc=(-d, 0, h), outline=0.008)
    for x, z, s in ((-0.3, 0.55, 1), (0.25, 0.45, -1), (0.45, 0.6, 1)):
        T.ellipsoid(name + "Rag", (0.12, 0.01, 0.1), rag, root,
                    loc=(x, 0.2 * s, z), rot=(0.6 * s, 0, 0.2), outline=0.005)
    return root


def _dusk_sky(scene):
    """Recolour the painterly sky ramp for dusk: hot horizon, violet top."""
    nt = scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    e = ramp.color_ramp.elements
    e[0].color = (1.0, 0.42, 0.18, 1)
    e[1].color = (0.98, 0.55, 0.42, 1)
    e[2].color = (0.2, 0.16, 0.42, 1)
    for n in nt.nodes:
        if n.type == "BACKGROUND" and not n.inputs[0].is_linked:
            n.inputs[0].default_value = (0.45, 0.4, 0.75, 1)
            n.inputs[1].default_value = 0.45


def campsite_set(scene, rng):
    bpy = _bpy()
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    W.sky_painterly(scene)
    sun = W.lights_painterly()
    _dusk_sky(scene)
    sun.data.energy = 3.2
    sun.data.color = (1.0, 0.55, 0.4)

    grass = T.toon("Meadow", (0.36, 0.52, 0.27), rough=0.95, sheen=0.1, fuzz=0.45)
    dirt = T.toon("Clearing", (0.5, 0.38, 0.26), rough=1.0, sheen=0.0, fuzz=0.45)
    ground = W.disc("Meadow", grass, r=120.0)
    _patch("Clearing", dirt, 0.2, 0.6, 2.6, 1.9, 0.004)

    # log seat across Y
    bark = T.toon("LogBark", (0.33, 0.21, 0.13))
    ring = T.toon("LogRing", (0.85, 0.68, 0.45))
    T.limb("Log", LOG_R, LOG_R, 1.0, bark, loc=(SEAT[0] - 0.02, SEAT[1] - 0.5,
                                              LOG_TOP - LOG_R), axis="X",
           rot=(0, 0, math.pi / 2), outline=0.015)
    for y in (-0.52, 0.52):
        T.ellipsoid("LogEnd", (LOG_R * 0.92, 0.012, LOG_R * 0.92), ring,
                    loc=(SEAT[0] - 0.02, y, LOG_TOP - LOG_R), outline=False)

    # the cold fire pit: a ring of stones and a few unlit sticks
    stone = T.toon("PitStone", (0.55, 0.53, 0.52))
    for k in range(9):
        a = math.tau * k / 9
        T.ellipsoid("PitStone", (0.075, 0.06, 0.05), stone,
                    loc=(PIT[0] + 0.24 * math.cos(a), PIT[1] + 0.24 * math.sin(a),
                         0.03), rot=(0, 0, a + rng.uniform(-0.3, 0.3)))
    twig = T.toon("Twig", (0.5, 0.34, 0.2))
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        T.limb("Twig", 0.018, 0.014, 0.3, twig,
               loc=(PIT[0] - 0.13 * math.cos(a), PIT[1] - 0.13 * math.sin(a), 0.04),
               axis="X", rot=(0, -0.35, a), outline=0.006)

    cloth = T.toon("TentCloth", (0.15, 0.55, 0.55))
    shadow = T.toon("TentDark", (0.08, 0.12, 0.14))
    burnt = T.toon("Burnt", BURNT, rough=1.0, sheen=0.0, fuzz=0.2)
    ember_m = T.flat("GlowEmber", (1.0, 0.45, 0.1), 4.0)
    tent = _tent("Tent", (TENT[0], TENT[1], 0), cloth, shadow)
    tent_burnt = _burnt_tent("TentBurnt", (TENT[0], TENT[1], 0), burnt, burnt)
    tent_burnt.scale = (0, 0, 0)

    trunk = T.toon("PineTrunk", (0.4, 0.27, 0.18))
    needles = T.toon("PineNeedles", (0.18, 0.42, 0.3), rough=1.0, fuzz=0.4)
    pine = _pine("Pine", (PINE[0], PINE[1], 0), 1.0, trunk, needles)
    pine_burnt = _burnt_pine("PineBurnt", (PINE[0], PINE[1], 0), 1.0, burnt, ember_m)
    pine_burnt.scale = (0, 0, 0)

    # the forest edge and hills behind
    far_needles = T.toon("FarPine", (0.2, 0.36, 0.33), rough=1.0, fuzz=0.4,
                         shade=0.8)
    for k in range(22):
        a = math.radians(30 + 120 * k / 21)
        r = rng.uniform(6.5, 9.5)
        x, y = r * math.cos(a), r * math.sin(a)
        _pine("BackPine", (x, y, 0), rng.uniform(0.9, 1.5), trunk, far_needles)
    for x, y, s in ((-3.4, 3.6, 1.0), (3.6, 4.0, 1.1), (-2.8, -1.2, 0.9)):
        _pine("SidePine", (x, y, 0), s, trunk, needles)
    near = T.toon("NearHill", (0.32, 0.38, 0.4), shade=0.85)
    far = T.toon("FarHill", (0.42, 0.38, 0.55), shade=0.9)
    for x, y, rx, rz, m in ((-16, 48, 18, 6.0, far), (14, 52, 20, 7.5, far),
                            (-7, 30, 10, 3.0, near), (12, 32, 11, 3.6, near)):
        T.ellipsoid("Hill", (rx, 4, rz), m, loc=(x, y, 0), outline=0.08)
    sun_disc = T.flat("SunDisc", (1.0, 0.6, 0.35), 5.0)
    T.ellipsoid("SunDisc", (2.6, 2.6, 2.6), sun_disc,
                loc=tuple(W.SUN_DIR * 90 - W.SUN_DIR.__class__((0, 0, 12))),
                outline=False)
    cloud = T.flat("Cloud", (0.95, 0.55, 0.55), 0.8)
    for cx, cz, s in ((-10, 20, 1.0), (13, 17, 0.8), (-2, 27, 0.7)):
        for dx, dz, r in ((0, 0, 2.2), (2.2, -0.4, 1.6), (-2.1, -0.5, 1.5),
                          (1.0, 0.9, 1.4)):
            T.ellipsoid("Cloud", (r * s, 0.6, r * 0.5 * s), cloud,
                        loc=(cx + dx * s, 60, cz + dz * s), outline=0.06)
    star = T.flat("Star", (1.0, 0.97, 0.85), 3.0)
    for k in range(18):
        T.ellipsoid("Star", (0.12, 0.12, 0.12), star,
                    loc=(rng.uniform(-30, 30), 70, rng.uniform(22, 40)),
                    outline=False)

    fl = bpy.data.lights.new("Firelight", "POINT")
    fl.energy = 0.0
    fl.color = (1.0, 0.55, 0.2)
    fl.shadow_soft_size = 0.4
    firelight = bpy.data.objects.new("Firelight", fl)
    scene.collection.objects.link(firelight)
    firelight.location = (PIT[0], PIT[1], 0.4)
    return dict(tent=tent, tent_burnt=tent_burnt, pine=pine,
                pine_burnt=pine_burnt, firelight=firelight, ground=ground)
