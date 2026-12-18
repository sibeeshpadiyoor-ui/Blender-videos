"""Sunny jungle cast and set for Wondoodle's "Tiny Roar".

Stripe the tiger cub, Pip the parrot, and a jungle clearing by a river:
a hollow log, Pip's tree, the tree Stripe ends up on, and broad-leaf trees
whose leaves are separate objects so the roar can blow them away.  Builders
face +X and return a dict of parts to animate.
"""
import math

from animations import waterhole_ep1 as W
from bvid import toon as T

START = (0.0, 0.0)               # where Stripe plants his paws
RIVER_X = 0.9                    # the river runs from here to the right
LOG = (-1.0, 0.15)               # hollow log, open end facing +X
LOG_LEN = 0.7
LOG_R = 0.2
PERCH = (0.55, 0.65, 1.15)       # top of Pip's branch (Pip's feet)
CLIMB = (-1.6, 1.4, 2.1)         # Stripe clinging to the bare tree
PIP_TREE = (0.85, 0.95)
CLIMB_TREE = (-1.6, 1.56)

ORANGE = (0.98, 0.52, 0.12)
CREAM = (1.0, 0.92, 0.78)
STRIPE = (0.08, 0.06, 0.05)
PINK = (0.95, 0.5, 0.55)
GREEN = (0.2, 0.75, 0.3)
YELLOW = (1.0, 0.85, 0.2)
BEAK = (1.0, 0.55, 0.1)
FLUFF = (1.0, 0.82, 0.8)


def _bpy():
    import bpy
    return bpy


def _two_sided(mat):
    mat.use_backface_culling = False
    return mat


def _stripe(name, parent, r, center, phi0, phi1, z, width, mat, n=14,
            lift=1.02, tilt=0.0):
    """A painted stripe: a tapered ribbon lying on the surface of the
    ellipsoid r=(rx, ry, rz) at `center`, running round it from azimuth
    phi0 to phi1 at height z (ellipsoid-local), `tilt` slants it."""
    rx, ry, rz = r
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        phi = phi0 + (phi1 - phi0) * t
        w = width * (0.15 + 0.85 * math.sin(math.pi * t))
        for dz in (-w, w):
            zz = z + dz + tilt * (t - 0.5)
            h = max(-0.98, min(0.98, zz / rz))
            c = math.sqrt(1 - h * h) * lift
            verts.append((center[0] + rx * c * math.cos(phi),
                          center[1] + ry * c * math.sin(phi),
                          center[2] + zz * lift))
        if i:
            a = 2 * (i - 1)
            faces.append((a, a + 2, a + 3, a + 1))
    o = T.mesh_object(name, verts, faces, mat, smooth=True)
    o.parent = parent
    return o


# -------------------------------------------------------------------- tiger

def tiger(name="Stripe"):
    fur = T.toon(name + "Fur", ORANGE)
    cream = T.toon(name + "Cream", CREAM)
    dark = _two_sided(T.toon(name + "Stripes", STRIPE, rough=1.0, sheen=0.1))
    pink = T.toon(name + "Pink", PINK)
    mouth_m = T.toon(name + "MouthIn", (0.42, 0.08, 0.1))
    tongue = T.toon(name + "Tongue", (1.0, 0.45, 0.5))
    tooth = T.toon(name + "Tooth", (1.0, 0.98, 0.94))
    whisk = T.toon(name + "Whisker", (0.98, 0.96, 0.9))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root)

    # hind legs and big round feet
    legs, paws = [], []
    for side, s in (("BL", -1), ("BR", 1)):
        lg = T.pivot(name + "Leg" + side, body, loc=(0.0, 0.09 * s, 0.15))
        T.limb(name + "Thigh", 0.065, 0.05, 0.1, fur, lg)
        p = T.ellipsoid(name + "Foot" + side, (0.075, 0.055, 0.035), cream, lg,
                        loc=(0.035, 0.005 * s, -0.115))
        legs.append(lg)
        paws.append(p)

    # chest: the whole torso, so it can puff up like a balloon
    chest = T.pivot(name + "Chest", body, loc=(0.0, 0, 0.3))
    torso_r = (0.165, 0.165, 0.2)
    T.ellipsoid(name + "Torso", torso_r, fur, chest)
    T.ellipsoid(name + "Belly", (0.1, 0.12, 0.15), cream, chest,
                loc=(0.085, 0, -0.02), outline=False)
    for k, (z, w) in enumerate(((0.1, 0.018), (0.02, 0.02), (-0.06, 0.018))):
        for s in (-1, 1):
            _stripe(name + "BodyStripe", chest, torso_r, (0, 0, 0),
                    math.radians(90 * s + 15 * s), math.radians(180 * s - 10 * s),
                    z, w, dark, tilt=0.05 * s)

    # front legs as stubby arms
    for side, s in (("FL", -1), ("FR", 1)):
        a = T.pivot(name + "Arm" + side, body, loc=(0.05, 0.135 * s, 0.4),
                    rot=(0.15 * s, -0.25, 0))
        T.limb(name + "Arm", 0.045, 0.04, 0.15, fur, a)
        p = T.ellipsoid(name + "Paw" + side, (0.045, 0.042, 0.04), cream, a,
                        loc=(0.005, 0, -0.17))
        _stripe(name + "ArmStripe", a, (0.046, 0.046, 0.1), (0, 0, -0.07),
                math.radians(110 * s), math.radians(250 * s), 0.0, 0.01, dark)
        legs.insert(0 if s < 0 else 1, a)
        paws.append(p)

    # head
    head = T.pivot(name + "Head", body, loc=(0.03, 0, 0.55))
    skull_r = (0.17, 0.19, 0.155)
    T.ellipsoid(name + "Skull", skull_r, fur, head, loc=(0, 0, 0.03))
    for s in (-1, 1):       # cheek fluff
        T.ellipsoid(name + "Cheek", (0.07, 0.06, 0.055), cream, head,
                    loc=(0.07, 0.14 * s, -0.04), outline=0.008)
        _stripe(name + "CheekStripe", head, (0.17, 0.19, 0.155), (0, 0, 0.03),
                math.radians(55 * s), math.radians(100 * s), -0.01, 0.012, dark)
    for z, a in ((0.12, 0.28), (0.09, 0.42)):         # forehead marks
        for s in (-1, 1):
            _stripe(name + "HeadStripe", head, skull_r, (0, 0, 0.03),
                    math.radians(a * 57.3 * s * 0.6), math.radians(a * 57.3 * s * 1.6),
                    z, 0.012, dark)
    _stripe(name + "HeadStripe", head, skull_r, (0, 0, 0.03),
            math.radians(-12), math.radians(12), 0.14, 0.011, dark)
    for s in (-1, 1):
        _stripe(name + "BackHead", head, skull_r, (0, 0, 0.03),
                math.radians(130 * s), math.radians(175 * s), 0.06, 0.016, dark)

    muzzle = T.ellipsoid(name + "Muzzle", (0.085, 0.115, 0.06), cream, head,
                         loc=(0.135, 0, -0.035))
    nose = T.ellipsoid(name + "Nose", (0.03, 0.042, 0.024), pink, head,
                       loc=(0.215, 0, 0.0), outline=0.006)
    T.ellipsoid(name + "MouthIn", (0.06, 0.075, 0.04), mouth_m, head,
                loc=(0.14, 0, -0.08), outline=False)
    T.ellipsoid(name + "Tongue", (0.045, 0.05, 0.018), tongue, head,
                loc=(0.15, 0, -0.105), outline=False)
    for s in (-1, 1):
        T.limb(name + "Fang", 0.008, 0.002, 0.022, tooth, head, axis="-Z",
               loc=(0.2, 0.03 * s, -0.06), outline=False)
    jaw = T.pivot(name + "Jaw", head, loc=(0.06, 0, -0.07))
    T.ellipsoid(name + "Chin", (0.08, 0.08, 0.03), cream, jaw,
                loc=(0.065, 0, -0.018))
    whiskers = T.pivot(name + "Whiskers", head, loc=(0.18, 0, -0.03))
    for s in (-1, 1):
        for k in (-1, 0, 1):
            T.limb(name + "Whisker", 0.0035, 0.0015, 0.13, whisk, whiskers,
                   axis="X", loc=(0, 0.07 * s, 0.0),
                   rot=(0, 0.12 * k, (1.25 + 0.15 * k) * s), outline=False)

    eyes = [T.eye(name + "Eye" + side, head, (0.11, 0.08 * s, 0.065), 0.066,
                  toward=(1, 0.4 * s, 0.05), pupil=0.62)
            for side, s in (("L", -1), ("R", 1))]
    brows = []
    for side, s in (("L", -1), ("R", 1)):
        b = T.pivot(name + "Brow" + side, head, loc=(0.13, 0.085 * s, 0.145))
        T.ellipsoid(name + "BrowMark", (0.02, 0.045, 0.012), dark, b,
                    outline=False)
        brows.append(b)
    ears = []
    for side, s in (("L", -1), ("R", 1)):
        e = T.pivot(name + "Ear" + side, head, loc=(-0.02, 0.12 * s, 0.14),
                    rot=(0.35 * s, 0, 0))
        T.ellipsoid(name + "Ear", (0.035, 0.065, 0.068), fur, e,
                    loc=(0, 0, 0.05))
        T.ellipsoid(name + "EarIn", (0.012, 0.04, 0.042), pink, e,
                    loc=(0.025, 0, 0.045), outline=False)
        T.ellipsoid(name + "EarTip", (0.036, 0.04, 0.02), dark, e,
                    loc=(-0.002, 0, 0.1), outline=False)
        ears.append(e)

    # tail: curls up behind him, dark rings, a black tip that can puff
    tail = []
    parent, loc = body, (-0.14, 0, 0.14)
    radii = (0.042, 0.038, 0.034, 0.03, 0.027)
    for k, r in enumerate(radii):
        seg = T.pivot(name + f"Tail{k}", parent, loc=loc,
                      rot=(0, 0, math.pi) if k == 0 else (0, -0.38, 0))
        T.limb(name + "TailSeg", r, radii[k + 1] if k + 1 < len(radii) else r,
               0.1, fur, seg, axis="X", outline=0.006)
        T.ellipsoid(name + "TailRing", (0.014, r * 1.08, r * 1.08), dark, seg,
                    loc=(0.06, 0, 0), outline=False)
        tail.append(seg)
        parent, loc = seg, (0.1, 0, 0)
    tail_fluff = T.pivot(name + "TailFluff", parent, loc=(0.11, 0, 0))
    T.ellipsoid(name + "TailTip", (0.05, 0.036, 0.036), dark, tail_fluff,
                outline=0.006)
    return dict(root=root, body=body, chest=chest, head=head, muzzle=muzzle,
                jaw=jaw, ears=ears, eyes=eyes, brows=brows, nose=nose,
                whiskers=whiskers, legs=legs, paws=paws, tail=tail,
                tail_fluff=tail_fluff)


# ------------------------------------------------------------------- parrot

def parrot(name="Pip"):
    green = T.toon(name + "Green", GREEN)
    wing_c = T.toon(name + "WingBlue", (0.15, 0.5, 0.75))
    yellow = T.toon(name + "Face", YELLOW)
    beak_m = T.toon(name + "Beak", BEAK)
    red = T.toon(name + "Tuft", (0.95, 0.25, 0.2))
    skin = T.toon(name + "Skin", FLUFF, rough=1.0, fuzz=0.5)
    leg_m = T.toon(name + "Leg", (0.55, 0.5, 0.5))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root, loc=(0, 0, 0.03))
    feathers = []
    # the plucked body underneath, always there, hidden by the feather coat
    T.ellipsoid(name + "BareBody", (0.066, 0.062, 0.09), skin, body,
                loc=(0, 0, 0.09), rot=(0, 0.15, 0))
    feathers.append(T.ellipsoid(name + "Coat", (0.075, 0.07, 0.1), green, body,
                                loc=(0, 0, 0.09), rot=(0, 0.15, 0)))
    feathers.append(T.ellipsoid(name + "Chest", (0.03, 0.05, 0.07), yellow, body,
                                loc=(0.05, 0, 0.08), outline=False))
    # little feather cards over the coat: these are what blow off
    for k in range(14):
        ring, j = divmod(k, 7)
        z = 0.04 + 0.055 * ring
        a = math.radians(-150 + 50 * j)
        c = math.sqrt(max(0.05, 1 - ((z - 0.09) / 0.1) ** 2))
        x, y = -0.004 + 0.077 * c * math.cos(a), 0.072 * c * math.sin(a)
        f = T.ellipsoid(name + f"Feather{k}", (0.012, 0.028, 0.035), green,
                        body, loc=(x, y, z), rot=(0, -0.3, a), outline=0.004)
        feathers.append(f)
    for s in (-1, 1):            # tail feathers
        feathers.append(T.limb(name + "TailFeather", 0.018, 0.006, 0.085, wing_c,
                               body, loc=(-0.06, 0.012 * s, 0.05),
                               rot=(0, -0.45, 0), outline=0.005))
    fluff = T.pivot(name + "Fluff", body, loc=(0, 0, 0.09))
    for k in range(9):
        a = math.tau * k / 9
        T.ellipsoid(name + "FluffTuft", (0.025, 0.025, 0.025), skin, fluff,
                    loc=(0.06 * math.cos(a), 0.058 * math.sin(a),
                         0.06 * math.sin(2.3 * a)), outline=0.004)
    fluff.scale = (0, 0, 0)

    legs_ = []
    for s in (-1, 1):
        T.limb(name + "Leg", 0.008, 0.007, 0.035, leg_m, body,
               loc=(0.01, 0.025 * s, 0.03), outline=False)
        legs_.append(T.ellipsoid(name + "Toes", (0.022, 0.012, 0.008), leg_m,
                                 root, loc=(0.012, 0.025 * s, 0.008),
                                 outline=False))

    head = T.pivot(name + "Head", body, loc=(0.02, 0, 0.19))
    T.ellipsoid(name + "BareHead", (0.058, 0.058, 0.058), skin, head)
    feathers.append(T.ellipsoid(name + "HeadCoat", (0.065, 0.065, 0.065), green,
                                head))
    T.ellipsoid(name + "Face", (0.04, 0.055, 0.048), yellow, head,
                loc=(0.035, 0, -0.005), outline=False)
    T.limb(name + "UpperBeak", 0.024, 0.006, 0.05, beak_m, head, axis="X",
           loc=(0.065, 0, 0.0), rot=(0, 0.75, 0), outline=0.006)
    beak = T.pivot(name + "LowerBeak", head, loc=(0.06, 0, -0.02))
    T.ellipsoid(name + "LowerBeakM", (0.022, 0.017, 0.012), beak_m, beak,
                loc=(0.012, 0, -0.004), outline=0.005)
    eyes = [T.eye(name + "Eye" + side, head, (0.04, 0.042 * s, 0.022), 0.024,
                  toward=(1, 0.7 * s, 0.05), pupil=0.6)
            for side, s in (("L", -1), ("R", 1))]
    tuft = T.pivot(name + "TuftPivot", head, loc=(-0.01, 0, 0.055))
    for k in (-1, 0, 1):
        feathers.append(T.limb(name + "TuftFeather", 0.012, 0.004, 0.045, red,
                               tuft, axis="Z", rot=(0, -0.35 + 0.3 * k, 0),
                               outline=0.004))

    wings = []
    for side, s in (("L", -1), ("R", 1)):
        w = T.pivot(name + "Wing" + side, body, loc=(-0.005, 0.068 * s, 0.15))
        T.ellipsoid(name + "BareWing", (0.04, 0.01, 0.065), skin, w,
                    loc=(-0.02, 0.006 * s, -0.06))
        feathers.append(T.ellipsoid(name + "WingCoat", (0.055, 0.016, 0.085),
                                    wing_c, w, loc=(-0.02, 0.008 * s, -0.06)))
        wings.append(w)
    return dict(root=root, body=body, head=head, beak=beak, wings=wings,
                eyes=eyes, tuft=tuft, feathers=feathers, fluff=fluff,
                feet=legs_)


# ---------------------------------------------------------------------- set

def _leaf_mesh(L, w):
    """A pointed broad leaf along +X with a raised midrib."""
    pts = []
    n = 8
    for i in range(n + 1):
        t = i / n
        pts.append((L * t, w * math.sin(math.pi * t) ** 0.8 * (1 - 0.25 * t)))
    rim = [(x, y, 0.0) for x, y in pts] + \
          [(x, -y, 0.0) for x, y in reversed(pts[1:-1])]
    verts = [(0.45 * L, 0, 0.025 * L)] + rim
    faces = [(0, 1 + k, 1 + (k + 1) % len(rim)) for k in range(len(rim))]
    return verts, faces


def _tree(name, xy, height, rng, bark, leaf_mats, leaves, n_leaves=14,
          spread=0.75, branches=()):
    """Trunk, a few branches, and a canopy of separate leaf cards."""
    root = T.pivot(name, loc=(xy[0], xy[1], 0))
    T.limb(name + "Trunk", 0.13, 0.07, height, bark, root, axis="Z",
           outline=0.015)
    T.ellipsoid(name + "Roots", (0.2, 0.2, 0.06), bark, root, outline=0.012)
    for k in range(4):
        a = k * math.tau / 4 + rng.uniform(-0.4, 0.4)
        T.limb(name + "Bough", 0.05, 0.02, spread * 0.8, bark, root, axis="X",
               loc=(0, 0, height - 0.1), rot=(0, -0.55, a), outline=0.01)
    for a, b, r in branches:
        _limb_between(name + "Branch", a, b, r, bark, root)
    for k in range(n_leaves):
        a = rng.uniform(0, math.tau)
        rr = spread * math.sqrt(rng.uniform(0.05, 1.0))
        z = height + rng.uniform(-0.1, 0.6) - 0.45 * (rr / spread) ** 2
        verts, faces = _leaf_mesh(rng.uniform(0.45, 0.62), rng.uniform(0.15, 0.21))
        lf = T.mesh_object(f"{name}Leaf{k}", verts, faces,
                           leaf_mats[k % len(leaf_mats)], smooth=False)
        lf.parent = root
        lf.location = (rr * math.cos(a), rr * math.sin(a), z)
        lf.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.2),
                             a + rng.uniform(-0.8, 0.8))
        leaves.append((lf, lf.location.copy()))
    return root


def _limb_between(name, a, b, r, mat, parent):
    from mathutils import Vector
    d = Vector(b) - Vector(a)
    return T.limb(name, r, r * 0.7, d.length, mat, parent, loc=tuple(a),
                  axis="Z", rot=tuple(d.to_track_quat("Z", "Y").to_euler()),
                  outline=0.01)


def _patch(name, mat, cx, cy, rx, ry, z, segs=48):
    verts = [(cx, cy, z)]
    for k in range(segs):
        a = math.tau * k / segs
        wob = 1 + 0.06 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)
        verts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a), z))
    faces = [(0, 1 + k, 1 + (k + 1) % segs) for k in range(segs)]
    return T.mesh_object(name, verts, faces, mat, smooth=False)


def _bush(name, loc, s, mat, rng):
    for k in range(4):
        T.ellipsoid(name, (0.28 * s, 0.24 * s, 0.2 * s), mat,
                    loc=(loc[0] + rng.uniform(-0.2, 0.2) * s,
                         loc[1] + rng.uniform(-0.15, 0.15) * s,
                         0.12 * s + rng.uniform(0, 0.1) * s), outline=0.012)


def _fern(name, loc, s, mat, rng):
    root = T.pivot(name, loc=(loc[0], loc[1], 0))
    for k in range(6):
        verts, faces = _leaf_mesh(0.42 * s, 0.07 * s)
        f = T.mesh_object(name + "Frond", verts, faces, mat, smooth=False)
        f.parent = root
        f.rotation_euler = (0, -0.7 + rng.uniform(-0.15, 0.15),
                            k * math.tau / 6 + rng.uniform(-0.2, 0.2))
    return root


def _back_tree(name, loc, s, bark, mats, rng):
    root = T.pivot(name, loc=loc)
    root.scale = (s, s, s)
    T.limb(name + "Trunk", 0.14, 0.09, 2.2, bark, root, axis="Z", outline=0.02)
    for k in range(4):
        T.ellipsoid(name + "Crown", (0.75, 0.7, 0.5), mats[k % len(mats)], root,
                    loc=(rng.uniform(-0.45, 0.45), rng.uniform(-0.3, 0.3),
                         2.2 + rng.uniform(-0.1, 0.5)), outline=0.03)
    return root


def jungle_set(scene, rng):
    bpy = _bpy()
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    W.sky_painterly(scene)
    W.lights_painterly()

    grass = T.toon("JungleFloor", (0.3, 0.55, 0.25), rough=0.95, sheen=0.1,
                   fuzz=0.45)
    dirt = T.toon("Clearing", (0.62, 0.5, 0.32), rough=1.0, sheen=0.0, fuzz=0.45)
    ground = W.disc("JungleFloor", grass, r=120.0)
    _patch("Clearing", dirt, -0.3, 0.6, 2.2, 1.6, 0.004)

    # the river: a band from RIVER_X to the right, running into the distance
    water = T.toon("River", (0.3, 0.65, 0.85), rough=0.5, sheen=0.3, fuzz=0.05)
    river = T.mesh_object("River", [(RIVER_X, -8, 0.008), (6, -8, 0.008),
                                    (6, 30, 0.008), (RIVER_X + 0.6, 30, 0.008)],
                          [(0, 1, 2, 3)], water, smooth=False)
    stone = T.toon("BankStone", (0.6, 0.58, 0.55))
    for k in range(10):
        y = -1.6 + 0.55 * k + rng.uniform(-0.1, 0.1)
        T.ellipsoid("BankStone", (0.09, 0.07, 0.04), stone,
                    loc=(RIVER_X + 0.015 * y + rng.uniform(-0.05, 0.05), y, 0.02),
                    rot=(0, 0, rng.uniform(0, 3)))

    # hollow log lying along X, open end facing +X toward the clearing
    bark = T.toon("Bark", (0.42, 0.28, 0.17))
    ring = T.toon("LogRing", (0.82, 0.66, 0.45))
    hole = T.toon("LogHollow", (0.1, 0.06, 0.04), rough=1.0, sheen=0.0)
    x0 = LOG[0] - LOG_LEN / 2
    log = T.limb("HollowLog", LOG_R, LOG_R * 0.95, LOG_LEN, bark,
                 loc=(x0, LOG[1], LOG_R), axis="X", outline=0.015)
    for x in (x0 - 0.005, x0 + LOG_LEN + 0.005):
        T.ellipsoid("LogRim", (0.02, LOG_R * 0.98, LOG_R * 0.98), ring,
                    loc=(x, LOG[1], LOG_R), outline=False)
        T.ellipsoid("LogHole", (0.025, LOG_R * 0.72, LOG_R * 0.72), hole,
                    loc=(x + (0.004 if x > LOG[0] else -0.004), LOG[1], LOG_R),
                    outline=False)
    moss = T.toon("Moss", (0.35, 0.6, 0.25))
    T.ellipsoid("Moss", (0.2, 0.12, 0.05), moss, loc=(LOG[0], LOG[1], LOG_R * 1.9))

    leaf_a = _two_sided(T.toon("LeafA", (0.22, 0.6, 0.25), rough=0.8))
    leaf_b = _two_sided(T.toon("LeafB", (0.32, 0.7, 0.22), rough=0.8))
    leaf_c = _two_sided(T.toon("LeafC", (0.16, 0.48, 0.24), rough=0.8))
    mats = [leaf_a, leaf_b, leaf_c]
    leaves, trees = [], []
    # Pip's tree, with the branch his perch is on
    pz = PERCH[2] - 0.04
    trees.append(_tree("PipTree", PIP_TREE, 2.4, rng, bark, mats, leaves,
                       n_leaves=42, spread=0.95,
                       branches=[((0, 0, pz), (PERCH[0] - PIP_TREE[0] - 0.15,
                                               PERCH[1] - PIP_TREE[1] - 0.15, pz), 0.045)]))
    # the tree Stripe ends up clinging to
    trees.append(_tree("ClimbTree", CLIMB_TREE, 2.6, rng, bark, mats, leaves,
                       n_leaves=42, spread=0.95))
    for k, (xy, h) in enumerate((((-0.2, 2.6), 2.3), ((-2.7, 0.4), 2.2),
                                 ((0.3, 4.0), 2.5))):
        trees.append(_tree(f"NearTree{k}", xy, h, rng, bark, mats, leaves,
                           n_leaves=30, spread=0.85))
    # a couple of vines hanging from Pip's tree
    vine = T.toon("Vine", (0.25, 0.5, 0.2))
    for dx, dy, l in ((-0.35, -0.2, 1.1), (0.3, -0.35, 0.8)):
        T.limb("Vine", 0.012, 0.01, l, vine,
               loc=(PIP_TREE[0] + dx, PIP_TREE[1] + dy, 2.35), axis="-Z",
               outline=0.004)

    bush_m = T.toon("Bush", (0.2, 0.5, 0.22), rough=0.9, fuzz=0.4)
    fern_m = _two_sided(T.toon("Fern", (0.28, 0.62, 0.25)))
    for k, (x, y, s) in enumerate(((-2.0, 1.2, 1.0), (1.6, 3.2, 0.9),
                                   (-3.0, 2.6, 1.2), (-1.0, 3.4, 1.1))):
        _bush(f"Bush{k}", (x, y), s, bush_m, rng)
    for k, (x, y, s) in enumerate(((-0.6, 1.3, 1.0), (0.4, 1.8, 0.8),
                                   (-2.2, -0.3, 0.9), (0.6, -0.8, 0.7),
                                   (-1.4, 0.9, 0.8))):
        _fern(f"Fern{k}", (x, y), s, fern_m, rng)

    far_bark = T.toon("FarBark", (0.35, 0.28, 0.22), shade=0.8)
    far_a = T.toon("FarCrownA", (0.15, 0.42, 0.25), rough=1.0, fuzz=0.4, shade=0.8)
    far_b = T.toon("FarCrownB", (0.22, 0.5, 0.22), rough=1.0, fuzz=0.4, shade=0.8)
    for k in range(24):
        a = math.radians(25 + 130 * k / 23)
        r = rng.uniform(6.0, 9.5)
        _back_tree("BackTree", (r * math.cos(a), r * math.sin(a), 0),
                   rng.uniform(0.9, 1.5), far_bark, [far_a, far_b], rng)
    hill = T.toon("JungleHill", (0.25, 0.45, 0.32), shade=0.9)
    for x, y, rx, rz in ((-16, 48, 18, 7.0), (14, 52, 20, 8.5)):
        T.ellipsoid("Hill", (rx, 4, rz), hill, loc=(x, y, 0), outline=0.08)
    cloud = T.flat("Cloud", (1.0, 1.0, 1.0), 0.9)
    for cx, cz, s in ((-10, 20, 1.0), (13, 17, 0.8), (-2, 27, 0.7)):
        for dx, dz, r in ((0, 0, 2.2), (2.2, -0.4, 1.6), (-2.1, -0.5, 1.5),
                          (1.0, 0.9, 1.4)):
            T.ellipsoid("Cloud", (r * s, 0.6, r * 0.5 * s), cloud,
                        loc=(cx + dx * s, 60, cz + dz * s), outline=0.06)
    return dict(leaves=leaves, trees=trees, river=river, log=log, ground=ground)
