"""Icy-shore cast and set for Wondoodle's "The Last Fish".

Pip the penguin, Gulliver the seagull and Bruno the walrus, plus a small
fish and a frozen shoreline at golden hour.  Each builder faces +X with
its root on the ground (z = 0) and returns a dict of parts to animate.
"""
import math

from animations import waterhole_ep1 as W
from bvid import toon as T

SHELF_EDGE_Y = 3.0      # the ice ends here; open sea beyond (towards the sun)
HOLE = (-1.2, 0.0)      # Pip's fishing hole
HOLE_R = 0.35
SEA_Z = -0.35


def shelf_edge(x):
    """y of the ice edge at x (gently wobbly)."""
    return SHELF_EDGE_Y + 0.22 * math.sin(x * 0.7) + 0.09 * math.sin(x * 1.9 + 1)


def _flipper(name, size, mat, parent, loc, offset, rot=(0, 0, 0)):
    p = T.pivot(name, parent, loc=loc, rot=rot)
    T.ellipsoid(name + "Blade", size, mat, p, loc=offset)
    return p


def _beak(name, mat, parent, loc, length, r_top, r_bot, gap):
    """Two cone halves along +X that open by rotating the lower one about
    Y.  Returns (top, bottom, grip)."""
    top = T.pivot(name + "Top", parent, loc=loc)
    T.limb(name + "TopCone", r_top, 0.008, length, mat, top, axis="X",
           outline=0.01)
    bot = T.pivot(name + "Bot", parent, loc=(loc[0], loc[1], loc[2] - gap))
    T.limb(name + "BotCone", r_bot, 0.006, length * 0.85, mat, bot,
           axis="X", outline=0.01)
    grip = T.pivot(name + "Grip", parent,
                   loc=(loc[0] + length * 0.5, loc[1], loc[2] - gap * 0.5))
    return top, bot, grip


# ------------------------------------------------------------------ penguin

def penguin(name="Pip"):
    navy = T.toon(name + "Navy", (0.12, 0.15, 0.28))
    cream = T.toon(name + "Cream", (1.0, 0.95, 0.84))
    orange = T.toon(name + "Orange", (1.0, 0.52, 0.12))
    blush = T.toon(name + "Blush", (1.0, 0.55, 0.6))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root, loc=(0, 0, 0.06))
    T.ellipsoid(name + "Torso", (0.25, 0.24, 0.3), navy, body, loc=(0, 0, 0.3))
    belly = T.ellipsoid(name + "Belly", (0.19, 0.2, 0.25), cream, body,
                        loc=(0.08, 0, 0.27), outline=False)
    head = T.pivot(name + "Head", body, loc=(0.02, 0, 0.5))
    T.ellipsoid(name + "Skull", (0.17, 0.17, 0.16), navy, head,
                loc=(0, 0, 0.06))
    head_top = T.pivot(name + "HeadTop", head, loc=(0, 0, 0.22))
    T.ellipsoid(name + "Face", (0.1, 0.13, 0.1), cream, head,
                loc=(0.09, 0, 0.04), outline=False)
    for s in (-1, 1):
        T.ellipsoid(name + "Cheek", (0.02, 0.035, 0.022), blush, head,
                    loc=(0.15, 0.085 * s, -0.01), outline=False)
        T.ellipsoid(name + "Tuft", (0.03, 0.02, 0.06), navy, head,
                    loc=(-0.02, 0.025 * s, 0.22), rot=(0.4 * s, -0.3, 0))
    eyes = [T.eye(name + "Eye" + side, head, (0.13, 0.065 * s, 0.09), 0.05,
                  toward=(1, 0.45 * s, 0.1))
            for side, s in (("L", -1), ("R", 1))]
    top, bot, grip = _beak(name + "Beak", orange, head, (0.155, 0, 0.02),
                           0.11, 0.042, 0.032, 0.03)
    flippers = [_flipper(name + "Flipper" + side, (0.05, 0.028, 0.16), navy,
                         body, (0.0, 0.23 * s, 0.44), (0, 0.01 * s, -0.14),
                         rot=(0.18 * s, 0, 0))
                for side, s in (("L", -1), ("R", 1))]
    feet = []
    for side, s in (("L", -1), ("R", 1)):
        f = T.pivot(name + "Foot" + side, root, loc=(0.04, 0.09 * s, 0.0))
        T.ellipsoid(name + "Toes", (0.1, 0.06, 0.028), orange, f,
                    loc=(0.05, 0, 0.028))
        feet.append(f)
    T.ellipsoid(name + "Tail", (0.07, 0.07, 0.03), navy, body,
                loc=(-0.24, 0, 0.06), rot=(0, 0.5, 0))
    return dict(root=root, body=body, head=head, beak_top=top, beak_bot=bot,
                grip=grip, flippers=flippers, feet=feet, eyes=eyes,
                belly=belly, head_top=head_top)


# ------------------------------------------------------------------ seagull

def seagull(name="Gulliver"):
    white = T.toon(name + "White", (0.97, 0.96, 0.94))
    grey = T.toon(name + "Grey", (0.6, 0.64, 0.72))
    black = T.toon(name + "Tip", (0.12, 0.12, 0.15))
    yellow = T.toon(name + "Yellow", (1.0, 0.8, 0.18))
    red = T.toon(name + "Red", (0.9, 0.15, 0.1))

    root = T.pivot(name)
    legs = []
    for side, s in (("L", -1), ("R", 1)):
        leg = T.pivot(name + "Leg" + side, root, loc=(0.0, 0.05 * s, 0.22))
        T.limb(name + "Shin", 0.014, 0.012, 0.2, yellow, leg, outline=0.008)
        T.ellipsoid(name + "Webs", (0.06, 0.04, 0.014), yellow, leg,
                    loc=(0.03, 0, -0.206))
        legs.append(leg)
    body = T.pivot(name + "Body", root, loc=(0, 0, 0.31))
    T.ellipsoid(name + "Torso", (0.24, 0.13, 0.13), white, body,
                rot=(0, -0.15, 0))
    T.ellipsoid(name + "TailFan", (0.12, 0.07, 0.025), grey, body,
                loc=(-0.24, 0, 0.04), rot=(0, -0.25, 0))
    head = T.pivot(name + "Head", body, loc=(0.17, 0, 0.12))
    T.ellipsoid(name + "Skull", (0.1, 0.09, 0.095), white, head,
                loc=(0, 0, 0.03))
    eyes = [T.eye(name + "Eye" + side, head, (0.055, 0.06 * s, 0.06), 0.04,
                  toward=(1, 0.6 * s, 0.1), pupil=0.4)
            for side, s in (("L", -1), ("R", 1))]
    for s in (-1, 1):
        # one cocky low brow
        T.ellipsoid(name + "Brow", (0.035, 0.012, 0.01), grey, head,
                    loc=(0.07, 0.065 * s, 0.1), rot=(0, 0.25, 0.3 * s),
                    outline=False)
    top, bot, grip = _beak(name + "Beak", yellow, head, (0.08, 0, 0.015),
                           0.14, 0.028, 0.022, 0.02)
    T.ellipsoid(name + "Spot", (0.018, 0.018, 0.016), red, bot,
                loc=(0.09, 0, -0.008), outline=False)
    wings = []
    for side, s in (("L", -1), ("R", 1)):
        inner = T.pivot(name + "WingIn" + side, body, loc=(0.03, 0.12 * s, 0.07))
        T.ellipsoid(name + "WingInBlade", (0.14, 0.21, 0.02), grey, inner,
                    loc=(-0.03, 0.19 * s, 0))
        outer = T.pivot(name + "WingOut" + side, inner, loc=(-0.02, 0.38 * s, 0))
        T.ellipsoid(name + "WingOutBlade", (0.11, 0.2, 0.016), grey, outer,
                    loc=(-0.05, 0.17 * s, 0))
        T.ellipsoid(name + "WingTip", (0.06, 0.07, 0.014), black, outer,
                    loc=(-0.08, 0.32 * s, 0))
        wings.append(dict(inner=inner, outer=outer))
    return dict(root=root, body=body, head=head, beak_top=top, beak_bot=bot,
                grip=grip, wings=wings, legs=legs, eyes=eyes)


# ------------------------------------------------------------------- walrus

def walrus(name="Bruno"):
    skin = T.toon(name + "Skin", (0.55, 0.36, 0.26))
    pad = T.toon(name + "Pad", (0.72, 0.52, 0.4))
    tusk = T.toon(name + "Tusk", (0.98, 0.94, 0.82))
    dark = T.toon(name + "Dark", (0.18, 0.1, 0.08))
    mouth_m = T.toon(name + "MouthIn", (0.55, 0.12, 0.14))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root)
    T.ellipsoid(name + "Belly", (1.0, 0.72, 0.52), skin, body,
                loc=(-0.3, 0, 0.52))
    T.ellipsoid(name + "Chest", (0.6, 0.66, 0.55), skin, body,
                loc=(0.38, 0, 0.58))
    # a wide flat underside so his weight sits on the ice
    T.ellipsoid(name + "Base", (1.05, 0.66, 0.16), skin, body,
                loc=(-0.15, 0, 0.16))
    head = T.pivot(name + "Head", body, loc=(0.78, 0, 0.92))
    T.ellipsoid(name + "Skull", (0.36, 0.38, 0.3), skin, head,
                loc=(0, 0, 0.02))
    for s in (-1, 1):
        T.ellipsoid(name + "Pad", (0.17, 0.16, 0.13), pad, head,
                    loc=(0.3, 0.12 * s, -0.08))
        for k in range(3):
            T.ellipsoid(name + "Dot", (0.012, 0.012, 0.012), dark, head,
                        loc=(0.44, (0.07 + 0.06 * k) * s, -0.06 + 0.035 * (k % 2)),
                        outline=False)
    T.ellipsoid(name + "Nose", (0.07, 0.09, 0.05), dark, head,
                loc=(0.43, 0, 0.04), outline=False)
    jaw = T.pivot(name + "Jaw", head, loc=(0.12, 0, -0.14))
    T.ellipsoid(name + "Chin", (0.24, 0.24, 0.1), skin, jaw, loc=(0.12, 0, -0.06))
    T.ellipsoid(name + "Tongue", (0.17, 0.15, 0.05), mouth_m, jaw,
                loc=(0.12, 0, -0.0), outline=False)
    T.ellipsoid(name + "Throat", (0.17, 0.2, 0.1), mouth_m, head,
                loc=(0.18, 0, -0.14), outline=False)
    mouth = T.pivot(name + "Mouth", head, loc=(0.26, 0, -0.18))
    tusks = [T.limb(name + "Tusk", 0.04, 0.015, 0.38, tusk, head,
                    loc=(0.32, 0.09 * s, -0.17), rot=(0.08 * s, 0.12, 0),
                    outline=0.01)
             for s in (-1, 1)]
    eyes, lids = [], []
    for side, s in (("L", -1), ("R", 1)):
        loc = (0.2, 0.2 * s, 0.16)
        eyes.append(T.eye(name + "Eye" + side, head, loc, 0.065,
                          toward=(1, 0.7 * s, 0.1)))
        lid = T.pivot(name + "Lid" + side, head, loc=loc)
        T.ellipsoid(name + "LidCap", (0.075, 0.075, 0.04), skin, lid,
                    loc=(0, 0, 0.03))
        lids.append(lid)
    flippers = [_flipper(name + "Flipper" + key, (0.3, 0.13, 0.05), skin, body,
                         (0.45, 0.55 * s, 0.25), (0.14, 0.1 * s, -0.2))
                for key, s in (("FL", -1), ("FR", 1))]
    tail = T.pivot(name + "Tail", body, loc=(-1.22, 0, 0.2))
    for s in (-1, 1):
        T.ellipsoid(name + "TailFin", (0.22, 0.13, 0.04), skin, tail,
                    loc=(-0.14, 0.13 * s, -0.15), rot=(0, 0, 0.35 * s))
    return dict(root=root, body=body, head=head, jaw=jaw, lids=lids,
                flippers=flippers, tail=tail, tusks=tusks, eyes=eyes,
                mouth=mouth)


# --------------------------------------------------------------------- fish

def fish(name="Fish"):
    m = T.glossy(name + "Scales", (1.0, 0.55, 0.16), rough=0.3, coat=0.6)
    fin = T.toon(name + "Fin", (1.0, 0.75, 0.3))
    body = T.ellipsoid(name, (0.08, 0.028, 0.045), m)
    T.solid(name + "Tail", [(0.0, 0.0), (0.045, 0.06), (0.0, 0.07)], fin,
            body, loc=(-0.07, 0, 0), rot=(0, math.pi / 2 * -1, 0), segs=4)
    T.eye(name + "Eye", body, (0.045, 0, 0.012), 0.018, toward=(0.3, 1, 0))
    return body


# --------------------------------------------------------------------- set

def _ice_slab(mat):
    xs = [x * 0.5 for x in range(-80, 81)]
    ys_front = -30.0
    verts, faces = [], []
    n = len(xs)
    # top surface: two rows per column (front and edge) plus a lip
    for x in xs:
        e = shelf_edge(x)
        verts += [(x, ys_front, 0.0), (x, e - 0.6, 0.0), (x, e, -0.04),
                  (x, e + 0.05, -0.7)]
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        for k in range(3):
            faces.append((a + k, b + k, b + k + 1, a + k + 1))
    return T.mesh_object("IceShelf", verts, faces, mat)


def _floe(name, mat, loc, r, rot):
    prof = [(0, -0.25), (r * 0.92, -0.25), (r, 0.0), (r * 0.9, 0.08), (0, 0.08)]
    o = T.solid(name, prof, mat, loc=loc, rot=(0, 0, rot), segs=9)
    o.scale = (1.0, 0.7, 1.0)
    return o


def ice_set(scene, rng):
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    W.sky_painterly(scene)
    sun = W.lights_painterly()
    # a low sun on a glossy sea makes one blinding blob; keep its glint soft
    sun.data.specular_factor = 0.25

    ice = T.toon("Ice", (0.7, 0.8, 0.94), rough=0.7, sheen=0.3, fuzz=0.25)
    snow = T.toon("Snow", (0.98, 0.97, 1.0), rough=0.9, sheen=0.2, fuzz=0.3)
    _ice_slab(ice)

    sea_m = T.glossy("Sea", (0.04, 0.12, 0.2), rough=0.22, coat=0.0)
    sea = W.disc("Sea", sea_m, r=220.0, z=SEA_Z)

    # the fishing hole: dark water ringed with a lip of snow
    hole_m = T.glossy("HoleWater", (0.02, 0.07, 0.12), rough=0.04, coat=0.0)
    T.ellipsoid("HoleWater", (HOLE_R, HOLE_R, 0.004), hole_m,
                loc=(HOLE[0], HOLE[1], 0.002), outline=False)
    for k in range(14):
        a = 2 * math.pi * k / 14
        T.ellipsoid("HoleLip", (0.11, 0.08, 0.05), snow,
                    loc=(HOLE[0] + (HOLE_R + 0.04) * math.cos(a),
                         HOLE[1] + (HOLE_R + 0.04) * math.sin(a), 0.0),
                    rot=(0, 0, a + math.pi / 2))

    # snow mounds on the shelf, kept clear of the action
    for x, y, s in ((-6.5, 1.5, 1.3), (-4.6, 4.0 - 1.6, 0.7), (6.0, -0.5, 1.0),
                    (7.6, 1.8, 1.6), (-8.5, -3.0, 0.9), (4.6, -4.2, 0.6),
                    (-3.6, -5.0, 0.5)):
        T.ellipsoid("SnowMound", (s * 1.3, s, s * 0.45), snow, loc=(x, y, -0.05),
                    rot=(0, 0, rng.uniform(0, 3)))
    # floes drifting in the bay
    for i, (x, y, r) in enumerate(((-5.5, 8.0, 1.2), (4.5, 7.0, 0.8),
                                   (9.0, 13.0, 1.6), (-11.0, 15.0, 2.0),
                                   (1.5, 18.0, 1.0), (-2.5, 11.0, 0.55))):
        _floe(f"Floe{i}", ice, (x, y, SEA_Z - 0.02), r, rng.uniform(0, 3))

    # snowy hills across the bay, sun disc, clouds
    hill = T.toon("SnowHill", (0.96, 0.9, 0.92), shade=0.85, sheen=0.2)
    far = T.toon("FarHill", (0.78, 0.76, 0.9), shade=0.9)
    for x, y, rx, rz, m in ((-16, 48, 18, 5.5, far), (14, 52, 20, 7.0, far),
                            (-7, 34, 10, 2.6, hill), (12, 36, 11, 3.4, hill)):
        T.ellipsoid("Hill", (rx, 4, rz), m, loc=(x, y, SEA_Z), outline=0.08)
    sun_disc = T.flat("SunDisc", (1.0, 0.86, 0.6), 6.0)
    disc = T.ellipsoid("SunDisc", (2.2, 2.2, 2.2), sun_disc,
                       loc=tuple(W.SUN_DIR * 90), outline=False)
    disc.visible_glossy = False     # no blinding blob of sun on the sea
    cloud = T.flat("Cloud", (1.0, 0.72, 0.6), 0.9)
    for cx, cz, s in ((-10, 20, 1.0), (13, 17, 0.8), (-2, 27, 0.7)):
        for dx, dz, r in ((0, 0, 2.2), (2.2, -0.4, 1.6), (-2.1, -0.5, 1.5),
                          (1.0, 0.9, 1.4)):
            T.ellipsoid("Cloud", (r * s, 0.6, r * 0.62 * s), cloud,
                        loc=(cx + dx * s, 60, cz + dz * s), outline=0.06)
    return dict(shelf_edge_y=SHELF_EDGE_Y, hole=HOLE, sea=sea)

