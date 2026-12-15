"""The Waterhole, episode 2: "The Itch".

A fly lands on the giraffe's neck, exactly where she can't reach.  She
chases it in circles, kicks like a dog, rubs against an acacia (which
springs back and flings her), gets a face full of water from the hippo,
and is finally scratched by the elephant... until the fly crawls up its
trunk.  ACHOO.  Bliss, at last, until the fly lands on her leg.

Reuses episode 1's savanna set and painterly look; no dialogue.
"""
import math
import random

import bpy
from mathutils import Quaternion, Vector

from animations import waterhole_ep1 as W
from bvid import animals as A
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau

# ------------------------------------------------------------------ places
G0 = (-3.9, 0.0)        # giraffe's starting spot, facing the pond (+X)
GT = (-4.68, 1.0)       # beside the acacia, facing -X
GF = (-3.6, -0.5)       # where the tree flings her, facing +X again
TREE_S = 1.35
E0 = (2.3, -2.9)        # elephant dozing at the front-right of the pond
H_POS = (0.55, 0.35)
SNEEZE_DIR = Vector((-0.6, 0.8, 0.0)).normalized()

# ------------------------------------------------------------------ beats
T_FLY_LAND = 3.6
T_SPIN = (4.8, 7.6)
T_KICK = (8.5, 10.1)
T_TURN = (10.6, 11.4)
T_WALK = (11.4, 12.6)
T_RUB = (13.0, 16.4)
T_SNAP = 16.5           # the tree springs back
T_FLING_END = 17.6
T_FLY_BACK = 18.4
T_SQUIRT = (19.75, 20.25)
T_WAKE = 21.6
T_EWALK = (22.0, 24.4)
T_SCRATCH = (25.0, 27.4)
T_FLY_TRUNK = 27.3
T_ACHOO = 29.62
T_SIT = 30.3
T_FLY_LEG = 34.2
T_STARE = 35.0


# ============================================================== the set

def build_set(scene, rng):
    T.STYLE["look"] = W.LOOK
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    W.sky_painterly(scene)
    W.lights_painterly()
    W.ground()
    pond = W.water()
    W.set_water(pond, W.WATER_TOP)
    W.acacia((7.5, 16.0, 0), 0.8)
    W.acacia((3.5, 11.0, 0), 1.0)
    W.grass(rng, 70, ((-9, 9), (-4, 14)), W.POND_R * 1.25)
    W.grass(rng, 12, ((-3.0, 3.4), (-4.4, -3.2)), W.POND_R * 1.25)
    W.rocks(rng, ((-1.9, -2.2, 0.35), (2.3, -1.9, 0.25), (-2.6, 1.6, 0.3),
                  (1.2, 2.6, 0.45)))
    W.backdrop()
    return pond


def fly_insect():
    """A cartoon fly: body, big eyes, two wings."""
    body_m = T.glossy("FlyBody", (0.05, 0.05, 0.07), rough=0.25, coat=0.6)
    eye_m = T.glossy("FlyEye", (0.55, 0.08, 0.06), rough=0.1, coat=1.0)
    wing_m = T.flat("FlyWing", (0.85, 0.9, 1.0), 0.7)
    root = T.pivot("Fly")
    root.rotation_mode = "XYZ"
    T.ellipsoid("FlyBody", (0.05, 0.032, 0.03), body_m, root, outline=False)
    for s in (-1, 1):
        T.ellipsoid("FlyEye", (0.017, 0.017, 0.017), eye_m, root,
                    loc=(0.04, 0.018 * s, 0.012), outline=False)
    wings = []
    for s in (-1, 1):
        w = T.pivot("FlyWingPivot", root, loc=(0.0, 0.012 * s, 0.025))
        T.ellipsoid("FlyWing", (0.045, 0.02, 0.003), wing_m, w,
                    loc=(-0.025, 0.018 * s, 0.0), outline=False)
        wings.append(w)
    return root, wings


# ============================================================== giraffe

def g_yaw(t):
    y = seq(t, [(0, 0.0), (T_SPIN[0], 0.0), (T_SPIN[1], -2 * TAU),
                (T_TURN[0], -2 * TAU), (T_TURN[1], -2 * TAU - math.pi),
                (T_SNAP + 0.05, -2 * TAU - math.pi), (T_FLING_END, -4 * TAU),
                (T_ACHOO, -4 * TAU), (T_SIT, -4 * TAU + 0.45)])
    # a little shiver of the whole body when the fly lands
    y += 0.05 * math.sin(60 * t) * during(t, 3.8, 4.3, 0.05)
    return y


def g_xy(t):
    p = seq(t, [(0, G0), (T_WALK[0], G0), (T_WALK[1], GT),
                (T_SNAP + 0.05, GT), (T_FLING_END, GF),
                (T_ACHOO + 0.02, GF),
                (T_SIT, (GF[0] + SNEEZE_DIR.x * 1.15, GF[1] + SNEEZE_DIR.y * 1.15))])
    # rubbing: slide along the trunk
    r = during(t, T_RUB[0], T_RUB[1], 0.3)
    p = (p[0] + 0.07 * r * math.sin(TAU * 2.2 * t), p[1])
    # stagger after landing from the fling
    st = during(t, T_FLING_END, 18.5, 0.1)
    p = (p[0] + 0.06 * st * math.sin(17 * t), p[1] + 0.05 * st * math.cos(13 * t))
    return p


def g_walk(t):
    return max(during(t, T_SPIN[0] + 0.1, T_SPIN[1] - 0.1, 0.25),
               0.6 * during(t, T_TURN[0], T_TURN[1], 0.15),
               during(t, T_WALK[0], T_WALK[1], 0.2))


def g_splits(t):
    a = seq(t, [(0, 0.0), (T_RUB[0], 0.0), (T_RUB[0] + 0.4, 0.22),
                (T_RUB[1], 0.22), (T_SNAP, 0.1), (T_SNAP + 0.3, 0.5),
                (T_FLING_END - 0.05, 0.5), (T_FLING_END, 0.62), (18.2, 0.05),
                (T_ACHOO, 0.0), (T_SIT - 0.1, 1.55), (T_SIT, 1.42), (T_SIT + 0.12, 1.47)])
    a += 0.12 * math.sin(TAU * 2.2 * t) * during(t, T_RUB[0] + 0.3, T_RUB[1], 0.3)
    return a


def g_neck(t):
    """(forward bend, sideways bend toward local -Y)."""
    b = seq(t, [(0, 0.0), (4.6, 0.0), (5.0, -0.55), (7.4, -0.55), (7.9, 0.1),
                (8.4, 0.0), (T_RUB[0] - 0.4, 0.0), (T_RUB[0], 0.15),
                (T_SNAP, 0.15), (T_SNAP + 0.2, -0.4), (T_FLING_END, 0.3), (18.4, 0.0),
                (19.2, 0.0), (19.5, 0.12), (24.6, 0.12), (25.2, -0.1),
                (T_SCRATCH[1], -0.1), (28.4, 0.0), (T_ACHOO, 0.0),
                (T_ACHOO + 0.12, -0.6), (T_SIT, 0.35), (31.0, 0.55), (36, 0.55)])
    lat = seq(t, [(0, 0.0), (4.6, 0.0), (5.0, 0.32), (7.4, 0.32), (7.9, 0.0),
                  (T_RUB[0] - 0.3, 0.0), (T_RUB[0] + 0.3, 0.16), (15.8, 0.2),
                  (16.2, 0.32), (T_SNAP, 0.32), (T_SNAP + 0.15, -0.3),
                  (T_FLING_END, 0.1), (18.4, 0.0), (24.6, 0.0), (25.3, 0.14),
                  (T_SCRATCH[1], 0.14), (28.2, 0.0)])
    lat += 0.07 * math.sin(TAU * 2.2 * t) * during(t, T_RUB[0] + 0.3, T_RUB[1], 0.3)
    lat += 0.06 * math.sin(TAU * 1.1 * t) * during(t, 25.4, T_SCRATCH[1], 0.4)
    b += 0.04 * math.sin(55 * t) * during(t, 3.8, 4.4, 0.05)
    return b, lat


def g_head(t):
    pitch = seq(t, [(0, 0.25), (4.6, 0.25), (5.0, 0.55), (7.4, 0.55), (7.9, 0.2),
                    (8.4, 0.25), (T_RUB[0], 0.25), (T_RUB[0] + 0.4, -0.15),
                    (T_SNAP, -0.15), (T_FLING_END, 0.3), (18.4, 0.25),
                    (19.2, 0.15), (20.3, 0.15), (20.45, -0.25), (20.8, 0.2),
                    (24.6, 0.2), (25.3, -0.35), (T_SCRATCH[1], -0.35),
                    (28.0, 0.15), (T_ACHOO, 0.1), (T_ACHOO + 0.1, -0.4),
                    (T_SIT, 0.5), (32.0, 0.3), (36, 0.3)])
    yaw = seq(t, [(0, 0.0), (3.9, 0.0), (4.15, -0.6), (4.6, -0.6),
                  (5.0, -2.3), (7.4, -2.3), (7.9, 0.0),
                  (8.5, -0.7), (10.1, -0.7), (10.3, 1.2), (10.6, 1.2), (11.0, 0.0),
                  (T_FLING_END, 0.0), (18.5, -0.5), (18.9, 0.25),
                  (20.5, 0.25), (20.75, -1.2), (21.6, -1.2), (22.0, -0.5),
                  (24.4, -0.5), (25.3, -0.3), (T_SCRATCH[1], -0.3),
                  (28.4, -0.75), (T_ACHOO, -0.75), (T_SIT, 0.2),
                  (32.2, 0.2), (32.6, -0.5), (34.4, -0.5), (34.7, -0.95),
                  (T_STARE, -0.95), (T_STARE + 0.4, -1.25)])
    roll = 0.25 * during(t, 25.2, T_SCRATCH[1], 0.3) \
        + 0.18 * math.sin(TAU * 0.9 * t) * during(t, 30.4, 32.2, 0.2)
    return pitch, yaw, roll


def g_eyes(t):
    """(openness, size)."""
    sz = blink(t, [1.4, 6.0, 11.9, 18.9, 22.6, 24.0, 33.5])
    sz = min(sz, 1 - 0.85 * during(t, T_RUB[0] + 0.4, T_RUB[1] - 0.1, 0.15))
    sz = min(sz, 1 - 0.6 * during(t, 20.35, 21.7, 0.08))
    sz = min(sz, 1 - 0.85 * during(t, 25.3, 28.1, 0.15))
    sz = min(sz, 1 - 0.75 * during(t, T_SIT, 32.2, 0.15))
    sz = min(sz, 1 - 0.85 * during(t, 32.6, 34.45, 0.15))
    wide = 1 + 0.35 * during(t, 3.95, 4.6, 0.05) + 0.3 * during(t, 28.5, T_ACHOO, 0.1) \
        + 0.45 * during(t, 34.45, 36.5, 0.04)
    # dizzy wobble after the spin and the fling
    wide += 0.1 * math.sin(23 * t) * (during(t, 7.6, 8.4, 0.1) + during(t, T_FLING_END, 18.5, 0.1))
    return sz, wide


def kick_angle(t):
    k = seq(t, [(T_KICK[0], 0.0), (8.8, -1.55), (9.0, -1.2), (9.2, -1.7),
                (9.4, -1.25), (9.6, -1.65), (9.85, -1.3), (T_KICK[1], 0.0)])
    thump = -0.55 * abs(math.sin(TAU * 2.6 * t)) * during(t, 25.6, T_SCRATCH[1], 0.2)
    return k + thump


def pose_giraffe(g, f, t, rng_flail):
    yaw = g_yaw(t)
    x, y = g_xy(t)
    walk = g_walk(t)
    ph = TAU * 0.55 * t * (2.2 if T_SPIN[0] < t < T_SPIN[1] else 1.0)
    swing = 0.26 * walk * math.sin(ph)
    a = g_splits(t)
    flail = during(t, T_SNAP + 0.05, T_FLING_END, 0.05)
    fl = [0.5 * flail * math.sin(19 * t + k * 1.7) for k in range(4)]
    z = -A.GIRAFFE_LEG * (1 - math.cos(a)) - A.GIRAFFE_LEG * (1 - math.cos(swing))
    # the fling is a hop through the air
    u = (t - (T_SNAP + 0.05)) / (T_FLING_END - T_SNAP - 0.05)
    if 0 < u < 1:
        z += 1.1 * 4 * u * (1 - u)
    # standing on three legs while kicking: lean away from the kick
    roll = 0.12 * during(t, T_KICK[0], T_KICK[1], 0.2) \
        - 0.08 * math.sin(TAU * 2.2 * t) * during(t, T_RUB[0] + 0.3, T_RUB[1], 0.3)
    key_obj(g["root"], f, loc=(x, y, z), rot=(roll, 0, yaw))
    kick = kick_angle(t)
    key_obj(g["legs"]["FL"], f, rot=(0, swing - a + fl[0], 0))
    key_obj(g["legs"]["BL"], f, rot=(0, swing + a + fl[1] + kick, 0))
    key_obj(g["legs"]["FR"], f, rot=(0, -swing - a + fl[2], 0))
    key_obj(g["legs"]["BR"], f, rot=(0, -swing + a + fl[3], 0))
    b, lat = g_neck(t)
    for i, seg in enumerate(g["neck"]):
        key_obj(seg, f, rot=(lat, (0.38 if i == 0 else 0.0) + b / 4, 0))
    pitch, hyaw, hroll = g_head(t)
    n = 0.38 + b + 0.12
    q = Quaternion((0, 1, 0), -n) @ Quaternion((1, 0, 0), -lat * 3.2 + hroll) \
        @ Quaternion((0, 0, 1), hyaw) @ Quaternion((0, 1, 0), pitch)
    key_obj(g["head"], f, quat=q)
    tail = 0.35 + 0.15 * math.sin(3.3 * t) + 0.5 * during(t, 13.2, 16.3) * abs(math.sin(9 * t))
    key_obj(g["tail"], f, rot=(0.12 * math.sin(2.1 * t) + 0.4 * flail * math.sin(25 * t), tail, 0))
    sz, wide = g_eyes(t)
    for eye in g["eyes"]:
        key_obj(eye, f, scale=(wide, wide, wide * sz))
    lol = during(t, 25.9, T_SCRATCH[1] - 0.1, 0.25)
    key_obj(g["tongue"], f, scale=(1, 1, 0.01 + 0.9 * lol))


# ============================================================== tree

def tree_tilt(t):
    """Rotation about X: negative leans away from the giraffe (+Y)."""
    push = seq(t, [(T_RUB[0], 0.0), (T_RUB[0] + 0.5, -0.07), (15.8, -0.12),
                   (16.3, -0.42), (T_SNAP, -0.45)])
    push += -0.04 * math.sin(TAU * 2.2 * t) * during(t, T_RUB[0] + 0.3, 16.0, 0.3)
    if t > T_SNAP:
        d = t - T_SNAP
        return -0.45 * math.exp(-3.2 * d) * math.cos(TAU * 1.6 * d) * (1 if d > 0.0 else 0)
    return push


# ============================================================== elephant

def pose_elephant(e, f, t, spot, ik_cache, plan):
    e_s, yaw_walk, yaw_s = plan
    walk = during(t, T_EWALK[0], T_EWALK[1] - 0.1, 0.25)
    ph = TAU * 1.4 * (t - T_EWALK[0])
    swing = 0.33 * walk * math.sin(ph)
    p = seq(t, [(0, E0), (T_EWALK[0], E0), (T_EWALK[1], e_s)])
    yaw = seq(t, [(0, math.pi), (T_WAKE + 0.2, math.pi), (T_EWALK[0] + 0.3, yaw_walk),
                  (T_EWALK[1] - 0.4, yaw_walk), (T_EWALK[1] + 0.2, yaw_s)])
    z = -A.ELEPHANT_LEG * (1 - math.cos(swing)) * 0.6
    breathe = 1 + 0.02 * math.sin(TAU * 0.35 * t) * (1 - sm((t - T_WAKE) / 0.4))
    key_obj(e["root"], f, loc=(p[0], p[1], z), rot=(0, 0, yaw))
    key_obj(e["body"], f, scale=(breathe, breathe, breathe))
    key_obj(e["legs"]["FL"], f, rot=(0, swing, 0))
    key_obj(e["legs"]["BR"], f, rot=(0, swing, 0))
    key_obj(e["legs"]["FR"], f, rot=(0, -swing, 0))
    key_obj(e["legs"]["BL"], f, rot=(0, -swing, 0))
    ah = sum(0.09 * during(t, a0, a0 + 0.35, 0.12) for a0 in (27.75, 28.35, 28.95))
    psi = seq(t, [(0, 0.16), (T_WAKE, 0.16), (T_WAKE + 0.4, 0.04),
                  (T_EWALK[1], 0.04), (25.0, -0.12), (T_SCRATCH[1], -0.12),
                  (27.6, -0.22), (T_ACHOO - 0.05, -0.38), (T_ACHOO + 0.06, 0.08),
                  (30.2, 0.05), (36, 0.05)]) - ah
    psi += 0.05 * walk * math.sin(2 * ph)
    key_obj(e["head"], f, rot=(0, psi, 0))
    asleep = 1 - sm((t - T_WAKE) / 0.3)
    for i, ear in enumerate(e["ears"]):
        s = -1 if i == 0 else 1
        flap = (0.12 - 0.08 * asleep) * math.sin(2.2 * t + i) \
            + 0.25 * walk * math.sin(2 * ph) \
            + 0.35 * during(t, T_WAKE, T_WAKE + 0.6, 0.1) * math.sin(14 * t) \
            + 0.5 * during(t, T_ACHOO, T_ACHOO + 0.5, 0.05) * math.sin(20 * t)
        key_obj(ear, f, rot=(0, 0, (-0.5 + 0.15 * asleep) * s + flap * s))
    key_obj(e["tail"], f, rot=(0.15 * math.sin(2.7 * t), 0.3, 0))

    # trunk target in the elephant's own frame: (forward, up)
    fwd = Vector((math.cos(yaw), math.sin(yaw), 0))
    mode = None
    if T_EWALK[1] <= t < 30.8:
        if t < T_SCRATCH[1] + 0.2:
            sp = spot[f]
            d = (sp - Vector((p[0], p[1], 0))).dot(fwd)
            wig = during(t, T_SCRATCH[0], T_SCRATCH[1], 0.15)
            tgt = (d - 0.05 + 0.08 * wig * math.sin(TAU * 5 * t),
                   sp.z - 0.02 + 0.1 * wig * math.sin(TAU * 2.5 * t + 1))
            w = sm((t - T_EWALK[1]) / 0.6)
        elif t < T_ACHOO:
            # trunk curls up and back as the sneeze builds
            k = sm((t - (T_SCRATCH[1] + 0.2)) / 0.6)
            tgt = (2.3 - 0.6 * k, 2.7 + 0.8 * k + 0.08 * math.sin(TAU * 1.6 * t))
            w = 1.0
        else:
            k = sm((t - T_ACHOO) / 0.08)
            tgt = (1.7 + 0.2 * k, 3.5 - 0.5 * k)   # stops short of her, aimed at her face
            w = 1 - sm((t - 30.0) / 0.8)
        mode = (tgt, w)
    phi, k = -0.035, 1.0
    phi += 0.06 * walk * math.sin(ph + 1)
    if mode:
        tgt, w = mode
        key_ = (round(tgt[0], 2), round(tgt[1], 2), round(psi, 2))
        if key_ not in ik_cache:
            ik_cache[key_] = W.trunk_ik(tgt, psi)
        tphi, tk = ik_cache[key_]
        phi, k = phi + (tphi - phi) * w, k + (tk - k) * w
    for i, seg in enumerate(e["trunk"]):
        skin = next(c for c in seg.children if "Skin" in c.name)
        key_obj(seg, f, rot=(0, phi, 0))
        key_obj(skin, f, scale=(1, 1, k))
        if i > 0:
            key_obj(seg, f, loc=(0, 0, -A.TRUNK[i - 1] * k))
    key_obj(e["tip"], f, loc=(0, 0, -0.12 * k))
    puff = seq(t, [(27.6, 0.01), (T_ACHOO - 0.05, 0.9), (T_ACHOO + 0.08, 0.01)])
    for c in e["cheeks"]:
        key_obj(c, f, scale=(puff, puff, puff))
    sz = blink(t, [T_WAKE + 0.5, 24.8, 31.2, 33.4])
    sz = min(sz, 1 - 0.92 * (1 - sm((t - T_WAKE) / 0.15)))
    sz = min(sz, 1 - 0.6 * during(t, 25.2, 27.2, 0.2))
    sz = min(sz, 1 - 0.8 * during(t, 27.7, T_ACHOO + 0.25, 0.1))
    wide = 1 + 0.3 * during(t, 27.2, 27.6, 0.05)
    for eye in e["eyes"]:
        key_obj(eye, f, scale=(wide, wide, wide * sz))


# ============================================================== hippo

def pose_hippo(h, base_z, f, t):
    face_g = -1.37
    yaw = seq(t, [(0, 0.0), (18.7, 0.0), (19.2, face_g), (21.4, face_g),
                  (21.9, 0.0), (29.8, 0.0), (30.3, -0.8), (36, -0.8)])
    rise = seq(t, [(0, 0.0), (19.0, 0.0), (19.4, 0.28), (20.6, 0.28), (21.4, 0.0)])
    bob = 0.03 * math.sin(2.1 * t)
    laugh = during(t, 30.7, 33.2, 0.1) * 0.06 * abs(math.sin(15 * t))
    key_obj(h["root"], f, loc=(H_POS[0], H_POS[1], base_z + bob + rise + laugh),
            rot=(0, 0, yaw))
    pitch = 0.25 * during(t, 19.4, 20.35, 0.15) + 0.12 * during(t, 30.7, 33.2)
    roll = 0.1 * math.sin(14 * t) * during(t, 30.7, 33.2, 0.1)
    key_obj(h["head"], f, rot=(pitch, 0, roll))
    look = seq(t, [(0, (0.0, -1.0, 0.15)), (1.5, (-0.6, -0.8, 0.3)),
                   (16.4, (-0.6, -0.8, 0.3)), (16.8, (-0.7, -0.6, 0.5)),
                   (18.7, (0.0, -1.0, 0.25)), (22.0, (0.0, -1.0, 0.25)),
                   (22.4, (0.4, -0.9, 0.3)), (30.0, (-0.5, -0.8, 0.3))])
    q = Vector(look).normalized().to_track_quat("X", "Z")
    sz = blink(t, [2.6, 9.2, 15.1, 18.8, 24.2, 27.9])
    sz = min(sz, 1 - 0.8 * during(t, 30.7, 33.2, 0.1))
    sz = min(sz, 1 - 0.65 * during(t, 19.45, 20.3, 0.08))
    wide = 1 + 0.3 * during(t, 16.6, 17.8, 0.1) + 0.3 * during(t, T_ACHOO, 30.6, 0.05)
    for eye in h["eyes"]:
        key_obj(eye, f, quat=q, scale=(wide, wide, wide * sz))


# ============================================================== effects

def buzz(c, t, r=0.25, seed=0.0):
    """A looping fly path around point c."""
    return c + Vector((r * math.sin(5.1 * t + seed),
                       r * 0.8 * math.cos(3.7 * t + seed * 2),
                       r * 0.5 * math.sin(7.3 * t + seed * 3)))


def animate_fly(scene, fps, fly, wings, spot_fly, leg_fly, tip, rng):
    frames = range(1, scene.frame_end + 1)
    tt = lambda f: (f - 1) / fps
    # where the sneeze shoots the fly, and where it lies dazed
    f_out = 1 + round(T_ACHOO * fps)
    p_out = tip[f_out]
    v_out = SNEEZE_DIR * 5.0 + Vector((0.6, -1.2, 2.2))
    land_t = None
    for k in range(1, 200):
        dt = k / fps
        z = p_out.z + v_out.z * dt - 0.5 * 9.0 * dt * dt
        if z < 0.06 and dt > 0.1:
            land_t = dt
            break
    ground_p = p_out + v_out * land_t
    ground_p.z = 0.06 + W.bowl_z(math.hypot(ground_p.x, ground_p.y))

    entry = Vector((2.6, -1.8, 3.2))

    def pos(f):
        t = tt(f)
        if t < 1.0:
            return entry
        if t < T_FLY_LAND:
            u = sm((t - 1.0) / (T_FLY_LAND - 1.0))
            w = math.sin(math.pi * u)
            path = entry.lerp(spot_fly[f], u)
            return path + Vector((0.45 * w * math.sin(9 * t), 0.4 * w * math.cos(7 * t),
                                  0.3 * w * math.sin(11 * t)))
        if t < 12.8:
            return spot_fly[f]
        if t < T_FLY_BACK:
            c = spot_fly[f] + Vector((0.3, -0.35, 0.25))
            k = sm((t - 12.8) / 0.4) * sm((T_FLY_BACK - t) / 0.4)
            return spot_fly[f].lerp(buzz(c, t, 0.3), k)
        if t < 24.9:
            return spot_fly[f]
        if t < T_FLY_TRUNK:
            k = sm((t - 24.9) / 0.4)
            c = tip[f] + Vector((0.0, 0.0, 0.3)) * (1 - sm((t - 26.6) / 0.7))
            r = 0.3 * (1 - sm((t - 26.7) / 0.6))
            return spot_fly[f].lerp(buzz(c, t, r, 1.3), k)
        if t < T_ACHOO:
            return tip[f]
        dt = t - T_ACHOO
        if dt < land_t:
            return p_out + v_out * dt + Vector((0, 0, -0.5 * 9.0 * dt * dt))
        if t < 33.2:
            return ground_p
        if t < T_FLY_LEG:
            u = sm((t - 33.2) / (T_FLY_LEG - 33.2))
            w = math.sin(math.pi * u)
            return ground_p.lerp(leg_fly[f], u) + Vector(
                (0.3 * w * math.sin(13 * t), 0.25 * w * math.cos(9 * t), 0.5 * w))
        return leg_fly[f]

    prev = pos(1)
    heading = 0.0
    for f in frames:
        t = tt(f)
        p = pos(f)
        v = p - prev
        prev = p
        landed = (T_FLY_LAND <= t < 12.8) or (T_FLY_BACK <= t < 24.9) or t >= T_FLY_LEG \
            or (T_ACHOO + land_t <= t < 33.2)
        inside = T_FLY_TRUNK <= t < T_ACHOO
        if v.length > 1e-4 and not landed:
            heading = math.atan2(v.y, v.x)
        spin = 0.0
        if T_ACHOO <= t < T_ACHOO + land_t:
            spin = 25 * (t - T_ACHOO)
        s = 0.0 if inside else 1.0
        if t >= T_ACHOO + land_t and t < 33.2:
            rot = (math.pi, 0, heading)       # dazed, on its back
        else:
            rot = (spin, 0.0, heading)
        key_obj(fly, f, loc=tuple(p), rot=rot, scale=(s, s, s))
        flap = 0.0 if landed else (0.9 if f % 2 else -0.5)
        for i, w in enumerate(wings):
            sgn = -1 if i == 0 else 1
            key_obj(w, f, rot=(sgn * (0.25 + flap), 0, 0))


def squirt(scene, fps, nozzle, gface, rng):
    mat = W.drop_mat()
    grav = 7.5
    n = 46
    for i in range(n):
        tb = T_SQUIRT[0] + (T_SQUIRT[1] - T_SQUIRT[0]) * i / n
        f0 = 1 + round(tb * fps)
        fly_t = 0.55
        f1 = 1 + round((tb + fly_t) * fps)
        p0 = nozzle[f0]
        p1 = gface[min(f1, len(gface) - 1)] + Vector((rng.uniform(-0.08, 0.08),
                                                     rng.uniform(-0.08, 0.08),
                                                     rng.uniform(-0.06, 0.08)))
        v = ((p1.x - p0.x) / fly_t, (p1.y - p0.y) / fly_t,
             (p1.z - p0.z + 0.5 * grav * fly_t ** 2) / fly_t)
        d = T._object("Squirt", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        d["r"] = rng.uniform(0.05, 0.085)
        W.fly(d, fps, tb, p0, v, grav, lambda p, dt: dt >= fly_t, scene)
        # splash: a couple of drips fall off her face
        for _ in range(2):
            dr = T._object("Drip", T.ellipsoid_bm(1, 1, 1, segs=8, rings=5), mat, outline=False)
            dr["r"] = rng.uniform(0.03, 0.05)
            vv = (rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 0.6), rng.uniform(0.2, 1.6))
            W.fly(dr, fps, tb + fly_t, p1, vv, 9.0,
                  lambda p, dt: p[2] < 0.05 or dt > 1.2, scene)


def puff_obj(mat):
    return T._object("Puff", T.ellipsoid_bm(1, 1, 1, segs=12, rings=8), mat, outline=False)


def achoo_blast(scene, fps, tip, gface, ehead, rng):
    mat = T.toon("SneezeAir", (0.98, 0.93, 0.85), rough=1.0, sheen=0.0, fuzz=0)
    f0 = 1 + round(T_ACHOO * fps)
    p0 = tip[f0 + 2]     # where the trunk points once it has snapped forward
    aim = (gface[f0] - ehead[f0])      # from the elephant, straight at her
    aim.z = 0
    aim = aim.normalized() if aim.length > 1e-3 else SNEEZE_DIR
    for i in range(26):
        d = (aim + Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45),
                           rng.uniform(-0.25, 0.45)))).normalized()
        speed = rng.uniform(3.5, 6.5)
        delay = rng.uniform(0, 0.12)
        size = rng.uniform(0.18, 0.4)
        o = puff_obj(mat)
        for f in range(1, scene.frame_end + 1):
            t = (f - 1) / fps
            u = (t - T_ACHOO - delay) / 1.0
            if u < 0 or u > 1:
                key_obj(o, f, loc=tuple(p0), scale=(0, 0, 0))
                continue
            dist = speed * (1 - math.exp(-3.0 * u)) / 3.0 * 3.0
            sc = size * (0.3 + 1.2 * u) * (1 - u) ** 0.6
            key_obj(o, f, loc=tuple(p0 + d * dist), scale=(sc, sc, sc * 0.85))


def landing_dust(scene, fps, center, t0, count=12, spread=1.1):
    mat = T.toon("Dust", (0.92, 0.72, 0.48), rough=1.0, sheen=0.0, fuzz=0)
    for i in range(count):
        a = TAU * i / count
        dirv = (math.cos(a), math.sin(a) * 0.7)
        o = puff_obj(mat)
        for f in range(1, scene.frame_end + 1):
            t = (f - 1) / fps
            u = (t - t0) / 1.1
            if u < 0 or u > 1:
                key_obj(o, f, loc=(center.x, center.y, 0.1), scale=(0, 0, 0))
                continue
            rad = 0.5 + spread * (1 - (1 - u) ** 3)
            sc = 0.26 * math.sin(math.pi * min(u * 1.4, 1)) + 0.02
            key_obj(o, f, loc=(center.x + dirv[0] * rad, center.y + dirv[1] * rad,
                               0.12 + 0.25 * u), scale=(sc, sc, sc * 0.8))


def dizzy_stars(scene, fps, head):
    import bmesh
    mat = T.flat("DizzyStar", (1.0, 0.8, 0.22), 1.1)
    stars = []
    for i in range(5):
        bm = bmesh.new()
        rim = []
        for j in range(10):
            a = TAU * j / 10
            r = 0.075 if j % 2 == 0 else 0.032
            rim.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
        front, back = bm.verts.new((0, -0.025, 0)), bm.verts.new((0, 0.025, 0))
        for j in range(10):
            a, b = rim[j], rim[(j + 1) % 10]
            bm.faces.new((front, a, b))
            bm.faces.new((back, b, a))
        s = T._object("DizzyStar", bm, mat, outline=False, smooth=False)
        T.place(s, head)
        stars.append(s)
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        vis = during(t, T_SIT + 0.15, 32.1, 0.2)
        for i, s in enumerate(stars):
            a = TAU * (i / 5) + 5.0 * t
            sc = vis * (1 + 0.25 * math.sin(9 * t + i))
            key_obj(s, f, loc=(0.1 + 0.34 * math.cos(a), 0.34 * math.sin(a),
                               0.48 + 0.04 * math.sin(3 * a)),
                    rot=(0, 3.0 * t + i, -a), scale=(sc, sc, sc))


def tree_leaves(scene, fps, tree_loc, rng):
    """A few leaves shaken loose when the tree snaps back."""
    mat = T.toon("Leaf2", (0.36, 0.6, 0.26))
    for i in range(14):
        o = T.ellipsoid("FallingLeaf", (0.07, 0.04, 0.008), mat, outline=False)
        p0 = Vector((tree_loc.x + rng.uniform(-1.6, 1.6), tree_loc.y + rng.uniform(-1.2, 0.8),
                     4.3 + rng.uniform(-0.3, 0.3)))
        t0 = T_SNAP + rng.uniform(0.0, 0.3)
        drift = Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.6, 0.1), 0))
        for f in range(1, scene.frame_end + 1):
            t = (f - 1) / fps
            u = t - t0
            if u < 0:
                key_obj(o, f, loc=tuple(p0), rot=(0, 0, 0), scale=(0, 0, 0))
                continue
            z = p0.z - 0.9 * u
            if z < 0.02:
                z = 0.02
            p = p0 + drift * u + Vector((0.25 * math.sin(3 * u + i), 0.2 * math.cos(2.5 * u + i), 0))
            key_obj(o, f, loc=(p.x, p.y, z), rot=(0.6 * math.sin(4 * u + i), 0.5 * math.cos(3 * u), u * 2),
                    scale=(1, 1, 1))


# ============================================================== camera

def shoot(scene, fps, cam, R):
    """Shot list.  R holds per-frame world positions of the key points."""
    V = Vector
    F = lambda t: 1 + round(t * fps)
    spot = R["spot"]
    ghead = R["ghead"]
    hhead = R["hhead"]
    ehead = R["ehead"]
    s_land = spot[F(3.8)]
    g_rub = ghead[F(14.6)]
    g_soak = ghead[F(21.0)]
    e_wake = ehead[F(T_WAKE + 0.3)]
    g_bliss = ghead[F(26.4)]
    e_sneeze = ehead[F(28.2)]
    g_dizzy = ghead[F(31.3)]
    g_end = ghead[F(35.0)]
    leg = R["leg"][F(34.6)]
    tree = R["tree"]
    events = [(T_SNAP + 0.1, 0.05), (T_FLING_END, 0.05), (T_ACHOO, 0.12), (T_SIT, 0.06)]
    shots = [
        # wide: dozing elephant and hippo, pan left to the giraffe
        (0.0, lambda t: (lin(t, [(0, (1.3, -9.4, 3.0)), (3.0, (-2.8, -9.2, 3.0))]),
                         lin(t, [(0, (1.3, 0.5, 1.3)), (3.0, (-2.9, 0.5, 1.8))]))),
        # close: the fly lands on her neck
        (3.0, lambda t: (tuple(s_land + V((0.55 - 0.05 * (t - 3), -1.75 + 0.1 * (t - 3), 0.15))),
                         tuple(s_land + V((0.05, 0, 0.0))))),
        # medium: the chase, the kick, the walk to the tree
        (4.6, lambda t: (lin(t, [(4.6, (-3.4, -7.4, 3.0)), (10.6, (-3.7, -7.2, 3.0)),
                                 (12.6, (-4.4, -7.0, 3.0))]),
                         lin(t, [(4.6, (-3.6, 0.0, 2.1)), (10.6, (-3.9, 0.2, 2.1)),
                                 (12.6, (-4.6, 0.8, 2.3))]))),
        # medium: rubbing against the acacia
        (12.6, lambda t: ((-4.1, -5.6, 2.7), (-4.8, 1.0, 2.5))),
        # close: her face, pure bliss
        (14.1, lambda t: (tuple(g_rub + V((-1.7, -1.2 + 0.05 * (t - 14.1), 0.05))),
                          tuple(g_rub + V((0, 0, -0.05))))),
        # wide: the tree springs back and flings her
        (15.4, lambda t: ((-3.9, -8.6, 3.1), (-4.2, 0.3, 2.0))),
        # medium: hippo rises and takes aim
        (18.6, lambda t: (tuple(hhead[F(19.3)] + V((1.8, -2.4, 0.9))),
                          tuple(hhead[F(19.3)] + V((-0.4, 0, 0.0))))),
        # two-shot: the squirt flies to her face
        (19.7, lambda t: ((-1.1, -6.2, 2.7), (-2.2, -0.3, 2.2))),
        # close: dripping, deadpan
        (20.55, lambda t: (tuple(g_soak + V((0.35, -2.1, 0.05))), tuple(g_soak))),
        # close: the elephant wakes up
        (21.6, lambda t: (tuple(e_wake + V((-1.3, -1.6, 0.3))), tuple(e_wake + V((0, 0, -0.1))))),
        # wide: elephant walks over and starts scratching
        (22.6, lambda t: (lin(t, [(22.6, (-0.3, -9.6, 3.0)), (25.5, (-1.3, -8.4, 3.0))]),
                          lin(t, [(22.6, (-0.3, -1.2, 1.7)), (25.5, (-1.9, -1.0, 2.2))]))),
        # close: giraffe in heaven, tongue out
        (25.5, lambda t: (tuple(g_bliss + V((-1.9, -2.0, -0.35))),
                          tuple(g_bliss + V((-0.25, 0.1, -0.4))))),
        # close: elephant's sneeze builds
        (27.2, lambda t: (tuple(e_sneeze + V((-1.5, -1.7 + 0.15 * (t - 27.2), 0.1))),
                          tuple(e_sneeze + V((0, 0, 0.1))))),
        # two-shot: ...ah... ah...
        (28.5, lambda t: ((-0.6, -7.2, 2.8), (-2.2, -1.0, 2.3))),
        # wide: ACHOO!
        (T_ACHOO, lambda t: ((-2.4, -9.2, 3.0), (-2.9, -0.4, 1.6))),
        # close: dizzy stars
        (30.7, lambda t: (tuple(g_dizzy + V((0.6, -2.2, 0.15))), tuple(g_dizzy))),
        # wide: bliss, itch gone; hippo laughs
        (32.2, lambda t: ((-2.2, -8.6, 2.7), (-2.6, -0.2, 1.3))),
        # close: the fly lands on her leg
        (33.6, lambda t: (tuple(leg + V((0.5, -1.6, 0.35))), tuple(leg + V((0, 0, 0.1))))),
        # close: her eyes snap open... she looks at us
        (34.45, lambda t: (tuple(g_end + V((0.25, -2.0 + 0.12 * (t - 34.45), 0.05))),
                           tuple(g_end + V((0, 0, -0.02))))),
    ]
    _ = tree
    cam.rotation_mode = "XYZ"
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        fn = [s for s in shots if s[0] <= t + 1e-6][-1][1]
        loc, aim = fn(t)
        dx, dz = W.shake(t, events)
        loc = V(loc) + V((dx, 0, dz))
        rot = (V(aim) - loc + V((dx * 0.5, 0, dz * 0.5))).to_track_quat("-Z", "Y").to_euler()
        key_obj(cam, f, loc=tuple(loc), rot=tuple(rot))


# ============================================================== build

def record(scene, frames, objs):
    out = {k: [None] * (frames[-1] + 2) for k in objs}
    for f in frames:
        scene.frame_set(f)
        for k, (obj, local) in objs.items():
            out[k][f] = obj.matrix_world @ Vector(local)
    for k in out:
        out[k][0] = out[k][1]
        out[k][-1] = out[k][-2]
    return out


def build(scene, fmt, **_):
    rng = random.Random(11)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    tt = lambda f: (f - 1) / fps
    pond = build_set(scene, rng)
    del pond

    g = A.giraffe()
    h = A.hippo()
    e = A.elephant()
    h_base_z = W.bowl_z(0.6) + 0.05
    itch = T.pivot("ItchSpot", g["neck"][2], loc=(0, -0.14, 0.18))
    spot_fly_o = T.pivot("FlySpot", g["neck"][2], loc=(0, -0.175, 0.18))
    leg_fly_o = T.pivot("FlyLeg", g["legs"]["FL"], loc=(0, -0.12, -0.9))
    nozzle_o = T.pivot("Nozzle", h["head"], loc=(0, -0.72, 0.2))
    gface_o = T.pivot("GFace", g["head"], loc=(0.45, 0, 0.02))
    fly, wings = fly_insect()

    for f in frames:
        t = tt(f)
        pose_giraffe(g, f, t, rng)
        pose_hippo(h, h_base_z, f, t)

    # the acacia stands exactly where her itchy neck meets its trunk
    scene.frame_set(1 + round((T_RUB[0] - 0.05) * fps))
    sp = itch.matrix_world @ Vector((0, 0, 0))
    z = sp.z
    r_trunk = TREE_S * (0.22 - 0.10 * z / (2.6 * TREE_S))
    tree_loc = Vector((sp.x + math.tan(0.12) * z, sp.y + r_trunk + 0.03, 0))
    tree = W.acacia(tuple(tree_loc), TREE_S)
    A_ = record(scene, frames, {"spot": (spot_fly_o, (0, 0, 0)), "itch": (itch, (0, 0, 0))})
    for f in frames:
        t = tt(f)
        tilt = tree_tilt(t)
        if T_RUB[0] - 0.5 < t < T_SNAP:
            # lean away at least as far as her neck pushes, so they never overlap
            sp = A_["itch"][f]
            z = max(sp.z, 0.5)
            r = TREE_S * (0.22 - 0.10 * z / (2.6 * TREE_S))
            need = sp.y + r + 0.03 - tree_loc.y
            if need > 0:
                tilt = min(tilt, -math.asin(min(need / z, 0.9)))
        key_obj(tree, f, rot=(tilt, 0, 0))

    # elephant: stand 2.35 m from the itch, facing it, and reach with the trunk
    sp = A_["itch"][1 + round(T_SCRATCH[0] * fps)]
    away = Vector((0.6, -0.8, 0)).normalized()
    e_s = (sp.x + away.x * 2.35, sp.y + away.y * 2.35)
    yaw_s = math.atan2(sp.y - e_s[1], sp.x - e_s[0])
    yaw_walk = math.atan2(e_s[1] - E0[1], e_s[0] - E0[0])
    ik = {}
    for f in frames:
        pose_elephant(e, f, tt(f), A_["itch"], ik, (e_s, yaw_walk, yaw_s))

    R = record(scene, frames, {
        "spot": (spot_fly_o, (0, 0, 0)), "leg": (leg_fly_o, (0, 0, 0)),
        "tip": (e["tip"], (0, 0, 0)), "nozzle": (nozzle_o, (0, 0, 0)),
        "gface": (gface_o, (0, 0, 0)), "ghead": (g["head"], (0.1, 0, 0.1)),
        "hhead": (h["head"], (0, -0.3, 0.2)), "ehead": (e["head"], (0.3, 0, 0.2)),
        "gbody": (g["body"], (0, 0, 0)),
    })
    R["tree"] = tree_loc

    animate_fly(scene, fps, fly, wings, R["spot"], R["leg"], R["tip"], rng)
    squirt(scene, fps, R["nozzle"], R["gface"], rng)
    achoo_blast(scene, fps, R["tip"], R["gface"], R["ehead"], rng)
    landing_dust(scene, fps, R["gbody"][1 + round(T_FLING_END * fps)], T_FLING_END - 0.05, 10, 0.9)
    landing_dust(scene, fps, R["gbody"][1 + round(T_SIT * fps)], T_SIT - 0.05, 12, 1.1)
    dizzy_stars(scene, fps, g["head"])
    tree_leaves(scene, fps, tree_loc, rng)

    cam = W.camera(scene, (0, -9.4, 3.0), (0, 0.5, 1.2), lens=30)
    shoot(scene, fps, cam, R)
    scene.frame_set(1)
    return dict(g=g, h=h, e=e)
