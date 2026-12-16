"""Vegetable-garden cast and set for Wondoodle's "Gnome Alone".

Grumble the garden gnome, Dig the mole, a prize tomato, a tomato vine and
a sunny garden at golden hour.  Builders face +X with their root on the
ground (z = 0) and return a dict of parts to animate.
"""
import math

from animations import waterhole_ep1 as W
from bvid import toon as T

STAKE = (0.6, 0.3)          # the prize tomato hangs here...
TOMATO_Z = 0.55             # ...at this height
FENCE_Y = 3.0
HOLE_R = 0.22
HOLES = [(1.3, -0.2), (-0.2, -0.6), (1.6, 0.9), (0.0, 0.9), (-1.0, 0.2)]
PLANT_HOLE = (-2.2, 1.2)    # where the vine comes up
SOIL_Z = 0.004              # the dug bed sits a hair above the lawn
HOLE_Z = 0.01


# -------------------------------------------------------------------- gnome

def gnome(name="Grumble"):
    coat = T.toon(name + "Coat", (0.18, 0.35, 0.7))
    red = T.toon(name + "Hat", (0.8, 0.12, 0.1))
    beard_m = T.toon(name + "Beard", (0.97, 0.96, 0.93), rough=1.0, fuzz=0.4)
    skin = T.toon(name + "Skin", (0.95, 0.72, 0.6))
    blush = T.toon(name + "Blush", (0.98, 0.5, 0.48))
    boot = T.toon(name + "Boot", (0.36, 0.22, 0.13))
    belt = T.toon(name + "Belt", (0.22, 0.14, 0.09))
    gold = T.glossy(name + "Buckle", (1.0, 0.8, 0.3), rough=0.25, coat=0.5)
    wood = T.toon(name + "Wood", (0.6, 0.42, 0.24))
    steel = T.glossy(name + "Steel", (0.62, 0.64, 0.68), rough=0.3, coat=0.3)
    mouth_m = T.toon(name + "MouthIn", (0.4, 0.08, 0.1))

    root = T.pivot(name)
    feet = []
    for side, s in (("L", -1), ("R", 1)):
        f = T.pivot(name + "Foot" + side, root, loc=(0.02, 0.07 * s, 0.0))
        T.ellipsoid(name + "Boot", (0.085, 0.05, 0.04), boot, f,
                    loc=(0.03, 0, 0.04))
        feet.append(f)
    body = T.pivot(name + "Body", root, loc=(0, 0, 0.06))
    T.ellipsoid(name + "Coat", (0.16, 0.155, 0.2), coat, body, loc=(0, 0, 0.17))
    T.ellipsoid(name + "Belt", (0.158, 0.153, 0.03), belt, body,
                loc=(0, 0, 0.12), outline=False)
    T.ellipsoid(name + "Buckle", (0.02, 0.04, 0.032), gold, body,
                loc=(0.155, 0, 0.12), outline=False)

    head = T.pivot(name + "Head", body, loc=(0.02, 0, 0.42))
    T.ellipsoid(name + "Face", (0.11, 0.115, 0.11), skin, head)
    T.ellipsoid(name + "Nose", (0.05, 0.045, 0.045), skin, head,
                loc=(0.115, 0, -0.005))
    nose = head.children[-1]
    for s in (-1, 1):
        T.ellipsoid(name + "Cheek", (0.02, 0.03, 0.022), blush, head,
                    loc=(0.09, 0.06 * s, -0.025), outline=False)
        T.ellipsoid(name + "Ear", (0.02, 0.03, 0.04), skin, head,
                    loc=(0.0, 0.11 * s, 0.0))
    eyes = [T.eye(name + "Eye" + side, head, (0.085, 0.045 * s, 0.035), 0.028,
                  toward=(1, 0.35 * s, 0.05))
            for side, s in (("L", -1), ("R", 1))]
    brows = []
    for side, s in (("L", -1), ("R", 1)):
        b = T.pivot(name + "Brow" + side, head, loc=(0.1, 0.05 * s, 0.075))
        T.ellipsoid(name + "BrowTuft", (0.022, 0.035, 0.014), beard_m, b,
                    outline=False)
        brows.append(b)
    # the beard hangs off the jaw: dropping the jaw opens a dark mouth
    T.ellipsoid(name + "Mouth", (0.03, 0.05, 0.03), mouth_m, head,
                loc=(0.085, 0, -0.06), outline=False)
    for s in (-1, 1):
        T.ellipsoid(name + "Moustache", (0.035, 0.05, 0.022), beard_m, head,
                    loc=(0.105, 0.035 * s, -0.04), rot=(0.4 * s, 0, 0))
    jaw = T.pivot(name + "Jaw", head, loc=(0.04, 0, -0.05))
    beard = T.ellipsoid(name + "Beard", (0.09, 0.115, 0.13), beard_m, jaw,
                        loc=(0.03, 0, -0.08), rot=(0, 0.15, 0))
    T.ellipsoid(name + "BeardTip", (0.05, 0.06, 0.07), beard_m, jaw,
                loc=(0.06, 0, -0.18), rot=(0, 0.3, 0))

    hat = T.pivot(name + "HatBase", head, loc=(-0.01, 0, 0.06),
                  rot=(0, -0.18, 0))
    T.limb(name + "HatCone", 0.122, 0.012, 0.27, red, hat, axis="Z")
    hat_tip = T.pivot(name + "HatTip", hat, loc=(0, 0, 0.29))

    arms = []
    for side, s in (("L", -1), ("R", 1)):
        a = T.pivot(name + "Arm" + side, body, loc=(0.0, 0.15 * s, 0.28),
                    rot=(0.25 * s, 0, 0))
        T.limb(name + "Sleeve", 0.045, 0.035, 0.15, coat, a)
        T.ellipsoid(name + "Hand", (0.038, 0.038, 0.038), skin, a,
                    loc=(0, 0, -0.17))
        arms.append(a)
    # a tiny shovel gripped in the right hand, pointing forward
    shovel = T.pivot(name + "Shovel", arms[1], loc=(0.0, 0, -0.17),
                     rot=(0, -0.25, 0))
    T.limb(name + "Handle", 0.016, 0.016, 0.3, wood, shovel, axis="X",
           loc=(-0.06, 0, 0), outline=0.006)
    T.ellipsoid(name + "Blade", (0.09, 0.065, 0.014), steel, shovel,
                loc=(0.32, 0, 0), rot=(0, 0.1, 0))
    shovel_tip = T.pivot(name + "ShovelTip", shovel, loc=(0.41, 0, 0))
    return dict(root=root, body=body, head=head, hat=hat, hat_tip=hat_tip,
                beard=beard, nose=nose, jaw=jaw, arms=arms, shovel=shovel,
                shovel_tip=shovel_tip, feet=feet, eyes=eyes, brows=brows)


# --------------------------------------------------------------------- mole

def mole(name="Dig"):
    fur = T.toon(name + "Fur", (0.25, 0.24, 0.27), rough=1.0, fuzz=0.5)
    belly_m = T.toon(name + "Belly", (0.42, 0.4, 0.44), rough=1.0, fuzz=0.4)
    pink = T.toon(name + "Pink", (0.95, 0.55, 0.6))
    mouth_m = T.toon(name + "MouthIn", (0.35, 0.06, 0.1))
    tooth = T.toon(name + "Tooth", (1.0, 0.98, 0.92))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root)
    T.ellipsoid(name + "Torso", (0.15, 0.15, 0.22), fur, body, loc=(0, 0, 0.2))
    T.ellipsoid(name + "BellyPatch", (0.1, 0.11, 0.15), belly_m, body,
                loc=(0.07, 0, 0.18), outline=False)
    head = T.pivot(name + "Head", body, loc=(0.03, 0, 0.34))
    T.ellipsoid(name + "Skull", (0.125, 0.12, 0.1), fur, head)
    T.ellipsoid(name + "Snout", (0.08, 0.06, 0.05), fur, head,
                loc=(0.09, 0, -0.02))
    nose = T.ellipsoid(name + "Nose", (0.035, 0.042, 0.032), pink, head,
                       loc=(0.17, 0, -0.01))
    eyes = [T.eye(name + "Eye" + side, head, (0.085, 0.055 * s, 0.035), 0.022,
                  toward=(1, 0.5 * s, 0.1), pupil=0.62)
            for side, s in (("L", -1), ("R", 1))]
    mouth = T.pivot(name + "Mouth", head, loc=(0.12, 0, -0.06))
    T.ellipsoid(name + "MouthHole", (0.025, 0.04, 0.018), mouth_m, mouth,
                outline=False)
    T.ellipsoid(name + "Tooth", (0.008, 0.014, 0.012), tooth, mouth,
                loc=(0.016, 0, 0.008), outline=False)
    tongue = T.ellipsoid(name + "Tongue", (0.03, 0.022, 0.008), pink, mouth,
                         loc=(0.0, 0, -0.008), outline=False)
    head_top = T.pivot(name + "HeadTop", head, loc=(0, 0, 0.1))
    paws = []
    for side, s in (("L", -1), ("R", 1)):
        # shoulder pivot; the broad palm faces forward, claws up
        p = T.pivot(name + "Paw" + side, body, loc=(0.06, 0.12 * s, 0.24))
        T.ellipsoid(name + "Arm", (0.04, 0.04, 0.05), fur, p,
                    loc=(0.03, 0.01 * s, -0.02))
        T.ellipsoid(name + "Palm", (0.022, 0.06, 0.065), pink, p,
                    loc=(0.08, 0.02 * s, 0.0))
        for k in range(4):
            T.ellipsoid(name + "Claw", (0.008, 0.009, 0.02), tooth, p,
                        loc=(0.09, 0.02 * s + (-0.036 + 0.024 * k), 0.07),
                        outline=False)
        paws.append(p)
    return dict(root=root, body=body, head=head, nose=nose, mouth=mouth,
                tongue=tongue, paws=paws, eyes=eyes, head_top=head_top)


def hole(name, xy):
    """A molehill hole: dark middle and a ring of turned-up dirt."""
    dark = _shared("HoleDark", lambda: T.toon("HoleDark", (0.06, 0.035, 0.02),
                                              rough=1.0, sheen=0, fuzz=0))
    dirt = _shared("Dirt", lambda: T.toon("Dirt", (0.4, 0.26, 0.15), rough=1.0,
                                          sheen=0, fuzz=0.4))
    root = T.pivot(name, loc=(xy[0], xy[1], HOLE_Z))
    T.ellipsoid(name + "Pit", (HOLE_R, HOLE_R, 0.006), dark, root,
                outline=False)
    for k in range(11):
        a = math.tau * k / 11
        T.ellipsoid(name + "Clod", (0.08, 0.06, 0.05), dirt, root,
                    loc=((HOLE_R + 0.03) * math.cos(a),
                         (HOLE_R + 0.03) * math.sin(a), 0.0),
                    rot=(0, 0, a + math.pi / 2))
    return root


_mats = {}


def _shared(key, make):
    m = _mats.get(key)
    if m is None or m.name not in _bpy().data.materials:
        m = _mats[key] = make()
    return m


def _bpy():
    import bpy
    return bpy


# ------------------------------------------------------------------ tomatoes

def tomato(name="Tomato", r=0.22):
    red = T.glossy(name + "Skin", (0.86, 0.1, 0.06), rough=0.25, coat=0.8)
    green = T.toon(name + "Calyx", (0.25, 0.5, 0.16))
    body = T.ellipsoid(name, (r, r, r * 0.84), red)
    for k in range(5):
        a = math.tau * k / 5
        T.ellipsoid(name + "Sepal", (r * 0.32, r * 0.1, r * 0.04), green, body,
                    loc=(r * 0.22 * math.cos(a), r * 0.22 * math.sin(a), r * 0.82),
                    rot=(0, 0.25, a), outline=False)
    T.limb(name + "Stalk", r * 0.06, r * 0.05, r * 0.22, green, body,
           loc=(0, 0, r * 0.8), axis="Z", outline=False)
    return body


def cherry():
    return tomato("Cherry", r=0.06)


def vine(name="Vine"):
    green = T.toon(name + "Stem", (0.3, 0.55, 0.2))
    leaf = T.toon(name + "Leaf", (0.36, 0.64, 0.24))
    root = T.pivot(name)
    T.limb(name + "Trunk", 0.06, 0.035, 1.2, green, root, axis="Z")
    for k, (z, a) in enumerate(((0.25, 0.3), (0.45, 2.4), (0.65, 4.2),
                                (0.85, 1.2), (1.0, 3.3), (1.12, 5.4))):
        T.ellipsoid(name + "Leaf", (0.18, 0.08, 0.02), leaf, root,
                    loc=(0.14 * math.cos(a), 0.14 * math.sin(a), z),
                    rot=(0, -0.35, a))
    fruits = []
    for k, (z, a, r) in enumerate(((0.35, 1.0, 0.085), (0.55, 3.6, 0.095),
                                   (0.75, 5.6, 0.08), (0.92, 2.3, 0.09),
                                   (0.5, 0.0, 0.075))):
        t = tomato(f"{name}Tomato{k}", r)
        t.parent = root
        t.location = (0.16 * math.cos(a), 0.16 * math.sin(a), z)
        fruits.append(t)
    top = T.pivot(name + "Top", root, loc=(0, 0, 1.24))
    T.ellipsoid(name + "Crown", (0.24, 0.24, 0.05), leaf, root, loc=(0, 0, 1.2))
    return dict(root=root, top=top, fruits=fruits)


# ---------------------------------------------------------------------- set

def _patch(name, mat, cx, cy, rx, ry, z, segs=48):
    verts = [(cx, cy, z)]
    for k in range(segs):
        a = math.tau * k / segs
        wob = 1 + 0.05 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)
        verts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a), z))
    faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]
    return T.mesh_object(name, verts, faces, mat, smooth=False)


def _carrot(mat_top, mat_root, loc, rng):
    root = T.pivot("Carrot", loc=loc)
    T.ellipsoid("CarrotTop", (0.035, 0.035, 0.02), mat_root, root,
                loc=(0, 0, 0.01), outline=False)
    for k in range(3):
        a = rng.uniform(0, math.tau)
        T.ellipsoid("CarrotLeaf", (0.02, 0.012, 0.09), mat_top, root,
                    loc=(0.02 * math.cos(a), 0.02 * math.sin(a), 0.08),
                    rot=(0.35 * math.sin(a), 0.35 * math.cos(a), a),
                    outline=False)
    return root


def _tree(loc, s, bark, leaf):
    root = T.pivot("Tree", loc=loc)
    root.scale = (s, s, s)
    T.limb("TreeTrunk", 0.2, 0.13, 2.2, bark, root, axis="Z", outline=0.04)
    for x, y, z, r in ((0, 0, 2.6, 1.3), (-0.7, 0.2, 2.2, 0.9),
                       (0.75, -0.1, 2.25, 0.95), (0.2, 0.3, 3.2, 0.9)):
        T.ellipsoid("Canopy", (r, r * 0.9, r * 0.85), leaf, root,
                    loc=(x, y, z), outline=0.04)
    return root


def garden_set(scene, rng):
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    W.sky_painterly(scene)
    W.lights_painterly()
    _mats.clear()

    grass = T.toon("Lawn", (0.42, 0.62, 0.28), rough=0.95, sheen=0.1, fuzz=0.45)
    soil = T.toon("Soil", (0.42, 0.28, 0.17), rough=1.0, sheen=0.0, fuzz=0.45)
    ground = W.disc("Lawn", grass, r=120.0)
    _patch("Bed", soil, -0.3, 0.45, 3.3, 1.75, SOIL_Z)

    # the prize: a stake with a rosette, the tomato tied in front of it
    wood = T.toon("Stake", (0.62, 0.46, 0.28))
    stake = T.limb("Stake", 0.025, 0.02, 0.85, wood,
                   loc=(STAKE[0], STAKE[1] + 0.26, 0.0), axis="Z", outline=0.01)
    leafm = T.toon("PlantLeaf", (0.3, 0.58, 0.22))
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        T.ellipsoid("PlantLeaf", (0.16, 0.06, 0.02), leafm,
                    loc=(STAKE[0] + 0.12 * math.cos(a),
                         STAKE[1] + 0.26 + 0.12 * math.sin(a), 0.05),
                    rot=(0, -0.4, a))
    T.limb("Twine", 0.012, 0.012, 0.3, leafm, stake, loc=(0, -0.02, 0.55),
           rot=(0, 0, -math.pi / 2), axis="X", outline=False)
    blue = T.toon("Rosette", (0.15, 0.32, 0.85))
    goldm = T.glossy("RosetteGold", (1.0, 0.8, 0.25), rough=0.25, coat=0.6)
    ros = T.pivot("RosetteRoot", stake, loc=(0.0, -0.04, 0.74),
                  rot=(math.pi / 2, 0, 0))
    T.ellipsoid("RosetteFrill", (0.09, 0.09, 0.012), blue, ros)
    T.ellipsoid("RosetteMid", (0.05, 0.05, 0.016), goldm, ros, loc=(0, 0, 0.012),
                outline=False)
    for s in (-1, 1):
        T.ellipsoid("RosetteTail", (0.025, 0.1, 0.006), blue, ros,
                    loc=(0.03 * s, -0.11, 0.0), rot=(0, 0, 0.3 * s))

    # carrot rows along the back of the bed, clear of the holes
    top = T.toon("CarrotLeaves", (0.3, 0.62, 0.2))
    orange = T.toon("CarrotRoot", (1.0, 0.5, 0.1))
    for row_y in (1.65, 1.95):
        x = -3.2
        while x < 2.6:
            _carrot(top, orange, (x + rng.uniform(-0.04, 0.04), row_y, SOIL_Z), rng)
            x += 0.3

    # white picket fence behind the bed
    white = T.toon("Fence", (0.95, 0.93, 0.88))
    for k in range(-24, 25):
        x = k * 0.32
        T.solid("Picket", [(0, 0), (0.06, 0), (0.06, 0.62), (0, 0.72)], white,
                loc=(x, FENCE_Y, 0), segs=4).scale = (1.0, 0.25, 1.0)
    for z in (0.2, 0.5):
        T.ellipsoid("Rail", (8.0, 0.02, 0.025), white, loc=(0, FENCE_Y + 0.04, z),
                    outline=False)

    # hedges, trees and hills behind the fence; flowers along it
    hedge = T.toon("Hedge", (0.24, 0.45, 0.2), rough=1.0, fuzz=0.5)
    for x in (-7.0, -4.2, -1.2, 1.9, 4.8, 7.6):
        T.ellipsoid("Hedge", (1.6, 0.6, 0.75), hedge, loc=(x, FENCE_Y + 0.9, 0.3),
                    outline=0.04)
    bark = T.toon("Bark", (0.42, 0.29, 0.2))
    leaf = T.toon("TreeLeaf", (0.34, 0.56, 0.25))
    for x, y, s in ((-6.5, 7.5, 1.3), (5.5, 8.5, 1.5), (-1.0, 11.0, 1.1),
                    (10.0, 12.0, 1.7), (-11.0, 10.0, 1.6)):
        _tree((x, y, 0), s, bark, leaf)
    petals = [T.toon("Petal", c) for c in ((1.0, 0.55, 0.7), (1.0, 0.85, 0.3),
                                            (0.75, 0.6, 1.0))]
    for k in range(26):
        x = -7.5 + k * 0.6 + rng.uniform(-0.1, 0.1)
        if -3.4 < x < 2.8:
            continue
        T.ellipsoid("Flower", (0.06, 0.06, 0.04), petals[k % 3],
                    loc=(x, FENCE_Y - 0.25, 0.25 + rng.uniform(0, 0.1)),
                    outline=False)
    near = T.toon("NearHill", (0.5, 0.66, 0.34), shade=0.85)
    far = T.toon("FarHill", (0.62, 0.66, 0.6), shade=0.9)
    for x, y, rx, rz, m in ((-16, 48, 18, 5.5, far), (14, 52, 20, 7.0, far),
                            (-7, 30, 10, 2.6, near), (12, 32, 11, 3.4, near)):
        T.ellipsoid("Hill", (rx, 4, rz), m, loc=(x, y, 0), outline=0.08)
    sun_disc = T.flat("SunDisc", (1.0, 0.86, 0.6), 6.0)
    T.ellipsoid("SunDisc", (2.2, 2.2, 2.2), sun_disc,
                loc=tuple(W.SUN_DIR * 90), outline=False)
    cloud = T.flat("Cloud", (1.0, 0.82, 0.68), 0.9)
    for cx, cz, s in ((-10, 20, 1.0), (13, 17, 0.8), (-2, 27, 0.7)):
        for dx, dz, r in ((0, 0, 2.2), (2.2, -0.4, 1.6), (-2.1, -0.5, 1.5),
                          (1.0, 0.9, 1.4)):
            T.ellipsoid("Cloud", (r * s, 0.6, r * 0.62 * s), cloud,
                        loc=(cx + dx * s, 60, cz + dz * s), outline=0.06)
    return dict(stake=stake, ground=ground)
