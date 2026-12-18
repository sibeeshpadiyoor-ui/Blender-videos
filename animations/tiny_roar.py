"""Wondoodle: "Tiny Roar".

In a sunny jungle clearing, Stripe the tiger cub tries to ROAR.  Out comes
a tiny "mew".  He puffs his chest up like a balloon: a smaller squeak, and
the chest deflates with a raspberry.  He gargles river water: "blub-mew".
He shouts into a hollow log: the echo comes back "mew... mew... mew".  Pip
the parrot laughs harder every time.  Stripe slumps... gets the hiccups...
and the third hiccup is a GIANT ROAR: a shockwave strips every tree, blows
Pip's feathers off, and scares Stripe himself up a tree.  Silence.  Pip,
plucked and fluffy, covers himself with a leaf.  Pull back: Stripe clinging
to the bare treetop, tail puffed... "hic... mew".

No dialogue.  Painterly look shared with the other Wondoodle shorts.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Vector

from animations import waterhole_ep1 as W
from bvid import jungle as J
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau
V = Vector

# ------------------------------------------------------------------ beats
T_ENTER = (0.4, 2.6)
T_TRY1 = 3.2            # big breath...
T_MEW1 = 4.6            # ...mew
T_TRY2 = 7.2            # balloon chest...
T_SQUEAK = 9.0          # ...squeak
T_DEFLATE = 9.6         # ...raspberry
T_TRY3 = 12.0           # walk to the river
T_DRINK = (13.0, 13.55)
T_GARGLE = (13.65, 14.15)
T_BLUB = 14.2           # blub-mew
T_TRY4 = 17.0           # walk to the log
T_SHOUT = 18.35
T_ECHO = (18.6, 19.3, 20.0)
T_SLUMP = 21.2
T_HIC1 = 24.0
T_HIC2 = 25.0
T_ROAR = 26.2
T_LEAP = (26.6, 27.8)
T_SILENCE = 29.0
T_COVER = 30.2
T_PULL = 33.0
T_LASTHIC = 34.6

ENTER_FROM = V((-1.3, -0.55, 0.0))
SPOT = V((J.START[0], J.START[1], 0.0))
RIVER_SPOT = V((0.68, 0.0, 0.0))
LOG_SPOT = V((-0.42, J.LOG[1], 0.0))
CLIMB = V(J.CLIMB)
PERCH = V(J.PERCH)
PIP_YAW = -2.1
STRIPE_BLINKS = [1.8, 6.1, 6.35, 11.2, 16.2, 20.4, 22.6, 23.3, 28.6, 31.4, 33.9, 35.2]
PIP_BLINKS = [2.4, 7.6, 12.6, 18.2, 22.0, 29.6, 30.9, 32.4, 34.2, 35.6]


def F(t, fps):
    return 1 + round(t * fps)


def bump(t, t0, up, down):
    """0 → 1 over `up` s from t0, back to 0 over `down` s."""
    return sm((t - t0) / up) * sm((t0 + up + down - t) / down) if t > t0 else 0.0


def wrap(a):
    return (a + math.pi) % TAU - math.pi


# ------------------------------------------------------------- Stripe path

def leap_u(t):
    return sm((t - T_LEAP[0]) / (T_LEAP[1] - T_LEAP[0]))


def stripe_pos(t):
    if t >= T_LEAP[0]:
        u = leap_u(t)
        p = LOG_SPOT.lerp(CLIMB, u)
        p.z += 0.7 * math.sin(math.pi * u)
        return p
    return V(seq(t, [(T_ENTER[0], tuple(ENTER_FROM)), (T_ENTER[1], tuple(SPOT)),
                   (T_TRY3, tuple(SPOT)), (T_TRY3 + 1.0, tuple(RIVER_SPOT)),
                   (T_TRY4, tuple(RIVER_SPOT)), (T_TRY4 + 1.0, tuple(LOG_SPOT))]))


def stripe_yaw(t):
    return seq(t, [(0.0, 0.40), (T_ENTER[1], 0.40), (3.1, -0.35), (11.6, -0.35),
                   (12.0, 0.0), (16.6, 0.0), (17.2, -3.28), (17.8, -3.28),
                   (18.1, -2.84), (21.0, -2.84), (21.6, -1.45), (T_LEAP[0], -1.45),
                   (T_LEAP[1] - 0.2, math.pi / 2)])


def walking(t):
    return max(during(t, *T_ENTER, 0.2), during(t, T_TRY3, T_TRY3 + 1.0, 0.15),
               during(t, T_TRY4, T_TRY4 + 1.0, 0.15))


def sitting(t):
    return during(t, T_SLUMP + 0.2, 25.7, 0.4)


def clinging(t):
    return sm((t - (T_LEAP[1] - 0.4)) / 0.6)


def laugh(t):
    """How hard Pip is laughing."""
    return max(0.4 * during(t, 4.8, 6.6, 0.25), 0.8 * during(t, 9.8, 11.9, 0.3),
               1.0 * during(t, 14.4, 16.8, 0.3), 0.7 * during(t, 19.2, 20.8, 0.3),
               0.3 * during(t, T_HIC1 + 0.1, T_HIC1 + 0.6, 0.12),
               0.35 * during(t, T_HIC2 + 0.1, T_HIC2 + 0.6, 0.12))


# --------------------------------------------------------------- Stripe pose

def chest_scale(t):
    c = 1 + 0.015 * math.sin(TAU * 0.4 * t)
    c += 0.18 * seq(t, [(T_TRY1, 0), (T_MEW1 - 0.2, 1), (T_MEW1, 1), (T_MEW1 + 0.35, 0)])
    if t < T_DEFLATE:
        c += 0.55 * seq(t, [(T_TRY2, 0), (T_SQUEAK - 0.2, 1)])
    else:
        u = sm((t - T_DEFLATE) / 0.65)
        c += 0.55 * (1 - u) + 0.06 * math.sin(30 * t) * (1 - u) * (u > 0.02)
    c += 0.1 * seq(t, [(T_GARGLE[0] - 0.1, 0), (T_GARGLE[0] + 0.1, 1), (T_BLUB, 1),
                       (T_BLUB + 0.25, 0)])
    c += 0.12 * seq(t, [(25.6, 0), (T_ROAR - 0.05, 1), (T_ROAR + 0.15, 0.4),
                        (T_ROAR + 0.6, 0)])
    c -= 0.05 * sitting(t)
    return c


def jaw_open(t):
    j = 0.55 * during(t, T_MEW1 - 0.05, T_MEW1 + 0.35, 0.15)
    j += 0.22 * during(t, T_SQUEAK - 0.05, T_SQUEAK + 0.25, 0.12)
    j += 0.08 * abs(math.sin(TAU * 8 * t)) * during(t, T_DEFLATE, T_DEFLATE + 0.6, 0.1)
    j += 0.07 * during(t, *T_GARGLE, 0.1)
    j += 0.3 * during(t, T_BLUB - 0.05, T_BLUB + 0.35, 0.12)
    j += 0.45 * during(t, T_SHOUT - 0.05, T_SHOUT + 0.35, 0.15)
    j += 0.2 * bump(t, T_HIC1 - 0.03, 0.1, 0.25) + 0.22 * bump(t, T_HIC2 - 0.03, 0.1, 0.25)
    j += 0.75 * during(t, T_ROAR - 0.1, T_ROAR + 0.55, 0.2)
    j += 0.3 * during(t, T_ROAR + 0.55, T_LEAP[1], 0.25)
    j += (0.12 + 0.04 * math.sin(TAU * 6 * t)) * during(t, T_LEAP[1], 36.5, 0.3)
    j += 0.22 * bump(t, T_LASTHIC - 0.03, 0.12, 0.3)
    j += 0.2 * during(t, T_LASTHIC + 0.45, T_LASTHIC + 0.8, 0.12)
    return j


def head_rot(t):
    """(roll, pitch, yaw): pitch > 0 nods down."""
    idle = 0.06 * math.sin(TAU * 0.3 * t) * (1 - during(t, T_TRY1, 36, 0.4))
    pitch = 0.02 \
        - 0.2 * seq(t, [(T_TRY1 + 0.2, 0), (T_MEW1 - 0.2, 1), (T_MEW1 - 0.05, 1), (T_MEW1 + 0.2, 0)]) \
        - 0.25 * seq(t, [(8.0, 0), (T_SQUEAK - 0.1, 1), (T_SQUEAK + 0.1, 1), (T_SQUEAK + 0.4, 0)]) \
        + 0.35 * during(t, 10.4, 11.6, 0.35) \
        + 0.7 * during(t, *T_DRINK, 0.3) \
        - 0.5 * during(t, *T_GARGLE, 0.15) \
        - 0.15 * during(t, T_BLUB, T_BLUB + 0.3, 0.12) \
        + 0.15 * during(t, 18.1, 18.5, 0.15) \
        + 0.35 * during(t, T_SLUMP + 0.3, 23.9, 0.4) \
        - 0.15 * bump(t, T_HIC1 - 0.03, 0.1, 0.3) - 0.15 * bump(t, T_HIC2 - 0.03, 0.1, 0.3) \
        - 0.35 * during(t, T_ROAR - 0.1, T_ROAR + 0.45, 0.12) \
        + 0.12 * bump(t, T_LASTHIC - 0.03, 0.12, 0.3)
    yaw = idle - 0.6 * during(t, 5.2, 6.6, 0.3) \
        + 0.2 * math.sin(TAU * 3.5 * t) * during(t, 15.0, 15.6, 0.15) \
        - 1.0 * during(t, 15.8, 16.6, 0.3) \
        + 0.0
    roll = 0.2 * during(t, 5.2, 6.6, 0.3) \
        + 0.05 * math.sin(40 * t) * during(t, *T_GARGLE, 0.1) \
        + 0.22 * during(t, T_ECHO[0] + 0.1, T_ECHO[1] - 0.05, 0.15) \
        - 0.22 * during(t, T_ECHO[1] + 0.1, T_ECHO[2] - 0.05, 0.15) \
        + 0.28 * during(t, T_ECHO[2] + 0.1, 20.8, 0.15)
    return roll, pitch, yaw


def eye_scale(t):
    wide = 1 + 0.15 * during(t, T_MEW1 + 0.1, T_MEW1 + 0.7, 0.15) \
        + 0.1 * during(t, T_DEFLATE, T_DEFLATE + 0.6, 0.15) \
        + 0.12 * during(t, T_ECHO[0], 20.6, 0.2) \
        + 0.2 * bump(t, T_HIC1, 0.08, 0.35) + 0.2 * bump(t, T_HIC2, 0.08, 0.35) \
        + 0.4 * during(t, T_ROAR + 0.35, 36.5, 0.15)
    squash = blink(t, STRIPE_BLINKS)
    squash *= 1 - 0.4 * during(t, T_SLUMP + 0.3, 23.9, 0.4)       # sad lids
    squash *= 1 - 0.35 * during(t, 15.8, 16.6, 0.3)               # unamused
    squash *= 1 - 0.85 * during(t, T_ROAR - 0.08, T_ROAR + 0.3, 0.1)
    return wide, squash


def ear_droop(t):
    return 0.4 * during(t, 10.4, 11.6, 0.35) + 0.3 * during(t, 15.0, 16.6, 0.3) \
        + 0.9 * during(t, T_SLUMP + 0.2, 23.9, 0.5) \
        - 0.2 * during(t, T_ECHO[0], 20.6, 0.2) \
        - 0.3 * bump(t, T_HIC1, 0.1, 0.4) - 0.3 * bump(t, T_HIC2, 0.1, 0.4) \
        + 0.75 * during(t, T_ROAR + 0.25, 36.5, 0.25)


def body_pitch(t):
    """+ tips his nose down, - rears his chest up (about the hips)."""
    return 0.12 * during(t, *T_DRINK, 0.3) \
        + 0.06 * during(t, 18.1, 18.5, 0.15) \
        - 0.15 * during(t, T_ROAR - 0.1, T_ROAR + 0.5, 0.15) \
        - 0.35 * during(t, T_LEAP[0], T_LEAP[1] - 0.3, 0.2) \
        - CLING_PITCH * clinging(t)


def body_drop(t):
    """How far the hips sink (crouch, flop) or rise (hiccup hops)."""
    hop = 0.05 * bump(t, T_HIC1 - 0.02, 0.1, 0.22) + 0.07 * bump(t, T_HIC2 - 0.02, 0.1, 0.25) \
        + 0.03 * bump(t, T_LASTHIC - 0.02, 0.1, 0.2)
    return 0.08 * during(t, *T_DRINK, 0.3) + 0.03 * during(t, 18.1, 18.5, 0.15) \
        + 0.17 * sitting(t) + 0.06 * bump(t, T_LEAP[0] - 0.25, 0.18, 0.12) - hop


CLING_PITCH = 1.3


def cling_head():
    """Head rotation (in his tilted body's frame) that looks from the
    treetop toward the final close-up camera."""
    from mathutils import Euler
    body_q = Euler((0, -CLING_PITCH, math.pi / 2), "XYZ").to_quaternion()
    look = V((1.15, -0.5, -0.1)).to_track_quat("X", "Z")
    return (body_q.inverted() @ look).to_euler("XYZ")


def pose_stripe(s, f, t):
    key_obj(s["root"], f, loc=tuple(stripe_pos(t)), rot=(0, 0, stripe_yaw(t)))
    w = walking(t)
    ph = TAU * 2.4 * t
    p, dz = body_pitch(t), body_drop(t)
    shake = 0.025 * math.sin(30 * t) * during(t, T_DEFLATE, T_DEFLATE + 0.6, 0.1) \
        + 0.02 * math.sin(TAU * 9 * t) * clinging(t)
    bob = 0.015 * abs(math.sin(ph)) * w
    key_obj(s["body"], f, loc=(J.HIPS[0], 0, J.HIPS[2] - dz + bob),
            rot=(shake, p, 0.04 * math.sin(ph) * w))
    c = chest_scale(t)
    key_obj(s["chest"], f, scale=(c, 1 + 0.8 * (c - 1), 1 + 0.6 * (c - 1)))

    roll, pitch, yaw = head_rot(t)
    cl = clinging(t)
    ch = CLING_HEAD
    key_obj(s["head"], f, rot=(roll * (1 - cl) + ch.x * cl, pitch * (1 - cl) + ch.y * cl,
                               yaw * (1 - cl) + ch.z * cl))
    key_obj(s["jaw"], f, rot=(0, jaw_open(t), 0))
    wide, squash = eye_scale(t)
    for ey in s["eyes"]:
        key_obj(ey, f, scale=(wide, wide, wide * squash))
    sad = during(t, T_SLUMP + 0.3, 23.9, 0.4) + 0.6 * during(t, 15.8, 16.6, 0.3)
    up = 0.015 * (during(t, T_ECHO[0], 20.6, 0.2) + during(t, T_ROAR + 0.35, 36.5, 0.2))
    det = 0.6 * (during(t, T_TRY1, T_MEW1, 0.3) + during(t, T_TRY2, T_SQUEAK, 0.3)
                 + during(t, 25.6, T_ROAR, 0.15))
    for br, sg in zip(s["brows"], (-1, 1)):
        key_obj(br, f, loc=(0.115, 0.088 * sg, 0.085 + up - 0.01 * det),
                rot=((0.5 * sad - det) * sg, 0, 0))
    d = ear_droop(t)
    for e, sg in zip(s["ears"], (-1, 1)):
        key_obj(e, f, rot=((0.35 - 1.3 * d) * sg, -0.35 * max(d, 0.0), 0))

    # legs: keep the paws on the ground whatever the body does (crouch,
    # flop, rear up), swing them when walking; stretch out in the leap,
    # grip the trunk at the top
    ground = 1 - during(t, T_LEAP[0] + 0.05, 40, 0.1)
    for k, lg in enumerate(s["legs"]):
        front = k < 2
        x = J.SHOULDER_X if front else 0.0
        h = J.LEG_LEN - dz - x * math.sin(p)
        a = math.acos(max(-1.0, min(1.0, h / J.LEG_LEN))) if h < J.LEG_LEN else 0.0
        world = -a if front else a
        gait = 1 if k in (0, 3) else -1
        swing = 0.45 * math.sin(ph) * w * gait
        on_ground = world - p + swing
        air = (-0.9 if front else 0.9) * (1 - cl) + (-0.25 if front else 0.35) * cl \
            + 0.08 * math.sin(TAU * 9 * t + k) * cl
        key_obj(lg, f, rot=(0, on_ground * ground + air * (1 - ground), 0))

    # tail: lazy sway, droops when sad, bristles up and puffs after the roar
    puffed = during(t, T_ROAR + 0.3, 37, 0.25)
    limp = during(t, T_SLUMP + 0.2, 23.9, 0.5) + 0.5 * during(t, 15.0, 16.6, 0.3)
    for k, seg in enumerate(s["tail"]):
        wag = 0.15 * math.sin(TAU * 0.6 * t - 0.7 * k) * (1 - puffed) \
            + 0.04 * math.sin(TAU * 9 * t) * puffed
        if k == 0:
            key_obj(seg, f, rot=(0, -0.45 + 0.6 * limp - 0.25 * puffed, math.pi + wag),
                    scale=(1 + 0.3 * puffed,) * 3)
        else:
            key_obj(seg, f, rot=(0, -0.3 + 0.32 * limp + 0.22 * puffed, wag))
    key_obj(s["tail_fluff"], f, scale=(1 + 0.8 * puffed,) * 3)


# ------------------------------------------------------------------ Pip pose

def pose_pip(p, f, t, look_yaw):
    L = laugh(t)
    shock = during(t, T_ROAR + 0.15, T_ROAR + 1.1, 0.12)
    after = sm((t - T_ROAR - 0.9) / 0.5)
    key_obj(p["root"], f, loc=tuple(PERCH), rot=(0, 0, PIP_YAW))
    back = -0.3 * L - 0.35 * during(t, 15.2, 15.8, 0.25) - 0.5 * shock
    rock = 0.12 * L * math.sin(TAU * 3 * t)
    key_obj(p["body"], f, rot=(rock, back + 0.04 * math.sin(TAU * 0.5 * t), 0))
    nod = 0.2 * L * math.sin(TAU * 5 * t)
    key_obj(p["head"], f, rot=(0.15 * during(t, T_SILENCE, 36.5, 0.4), nod,
                               look_yaw))
    key_obj(p["beak"], f, rot=(0, 0.4 * L * abs(math.sin(TAU * 5 * t)) + 0.45 * shock, 0))
    wide = 1 + 0.4 * during(t, T_ROAR + 0.15, 28.6, 0.15) + 0.15 * after
    squash = blink(t, PIP_BLINKS) * (1 - 0.6 * L)
    squash *= 1 - 0.4 * during(t, 28.6, 36.5, 0.4)                 # deadpan
    for ey in p["eyes"]:
        key_obj(ey, f, scale=(wide, wide, wide * squash))
    cover = during(t, T_COVER - 0.3, 37, 0.35)
    snicker = during(t, 4.8, 6.6, 0.25)
    for w, sg in zip(p["wings"], (-1, 1)):
        flap = 0.45 * abs(math.sin(TAU * 3 * t)) * max(L - 0.4 * snicker, 0.0) \
            + 0.9 * shock
        up = -1.9 * snicker * (sg > 0) - 1.5 * cover
        key_obj(w, f, rot=(sg * (flap + 0.15 - 0.25 * cover), up, 0))


# ------------------------------------------------------------------ effects

_mats = {}


def _mat(name, make):
    if name not in _mats:
        _mats[name] = make()
    return _mats[name]


def _blob(name, r, mat):
    o = T.ellipsoid(name, (r, r, r), mat, outline=False)
    return o


def _arc(name, r, w, mat, span=0.9):
    """A ")" sound-wave arc in the local XZ plane, bulging toward +X."""
    verts, faces = [], []
    n = 14
    for i in range(n + 1):
        a = -span + 2 * span * i / n
        for rr in (r - w, r + w):
            verts.append((rr * math.cos(a), 0, rr * math.sin(a)))
        if i:
            k = 2 * (i - 1)
            faces.append((k, k + 2, k + 3, k + 1))
    o = T.mesh_object(name, verts, faces, mat, smooth=False)
    return o


def white():
    return _mat("Wave", lambda: T.flat("Wave", (1.0, 1.0, 0.97), 1.6))


def mew_arcs(scene, fps, mouth, t0, size, n=3):
    """Little sound-wave arcs leaving his mouth along the head's facing."""
    scene.frame_set(F(t0, fps))
    M = mouth.matrix_world.copy()
    p0, q = M.translation.copy(), M.to_quaternion()
    fwd = q @ V((1, 0, 0))
    for i in range(n):
        o = _arc("MewArc", 1.0, 0.12, white())
        o.rotation_mode = "QUATERNION"
        ti = t0 + 0.09 * i
        f0, f1 = F(ti, fps), F(ti + 0.6, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            s = size * (0.6 + 0.8 * u) * sm(u / 0.15) * sm((1 - u) / 0.4)
            key_obj(o, f, loc=tuple(p0 + fwd * (0.03 + 0.18 * size / 0.06 * u)),
                    quat=q, scale=(s, s, s))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def echo_arcs(scene, fps):
    """Out of the far end of the log: mew... mew... mew, each smaller."""
    end = V((J.LOG[0] - J.LOG_LEN / 2 - 0.05, J.LOG[1], J.LOG_R))
    q = V((-1, 0, 0)).to_track_quat("X", "Z")
    for k, te in enumerate(T_ECHO):
        size = 0.09 * (0.75 ** k)
        for i in range(2):
            o = _arc("EchoArc", 1.0, 0.12, white())
            o.rotation_mode = "QUATERNION"
            ti = te + 0.1 * i
            f0, f1 = F(ti, fps), F(ti + 0.55, fps)
            key_obj(o, f0 - 1, scale=(0, 0, 0))
            for f in range(f0, f1 + 1):
                u = (f - f0) / max(f1 - f0, 1)
                s = size * (0.6 + 0.8 * u) * sm(u / 0.15) * sm((1 - u) / 0.4)
                key_obj(o, f, loc=tuple(end + V((-0.25 * u, 0, 0.02 * u))), quat=q,
                        scale=(s, s, s))
            key_obj(o, f1 + 1, scale=(0, 0, 0))


def water():
    return _mat("Drop", lambda: T.glossy("Drop", (0.45, 0.75, 0.95), 0.1, 0.8))


def splash(scene, fps, R, rng):
    """Bubbles while he gargles; a spray of drops on the blub-mew."""
    bub = _mat("Bubble", lambda: T.glossy("Bubble", (0.85, 0.95, 1.0), 0.05, 1.0))
    for i in range(10):
        o = _blob("GargleBubble", 1.0, bub)
        ti = T_GARGLE[0] + 0.05 * i
        f0, f1 = F(ti, fps), F(ti + 0.45, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        dx, dy = rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            m = R["mouth"][f]
            s = 0.012 + 0.008 * (i % 3)
            key_obj(o, f, loc=(m.x + dx, m.y + dy, m.z + 0.02 + 0.22 * u),
                    scale=(s * sm(u / 0.2) * sm((1 - u) / 0.2),) * 3)
        key_obj(o, f1 + 1, scale=(0, 0, 0))
    m0 = R["mouth"][F(T_BLUB, fps)]
    for i in range(14):
        o = _blob("Drop", 1.0, water())
        v = V((rng.uniform(-0.2, 0.9), rng.uniform(-0.5, 0.5), rng.uniform(1.0, 1.8)))
        f0 = F(T_BLUB + 0.02 * i, fps)
        f1 = f0 + 20
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        r = rng.uniform(0.01, 0.02)
        for f in range(f0, f1 + 1):
            dt = (f - f0) / fps
            p = m0 + v * dt + V((0, 0, -4.9 * dt * dt))
            key_obj(o, f, loc=tuple(p), scale=(r,) * 3 if p.z > 0.01 else (0, 0, 0))
        key_obj(o, f1 + 1, scale=(0, 0, 0))
    for i in range(6):                     # the "blub" bubbles
        o = _blob("BlubBubble", 1.0, bub)
        ti = T_BLUB + 0.04 * i
        f0, f1 = F(ti, fps), F(ti + 0.8, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        off = V((rng.uniform(0.0, 0.12), rng.uniform(-0.08, 0.08), 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            s = (0.025 + 0.012 * (i % 2)) * sm(u / 0.15) * (1 - sm((u - 0.85) / 0.15))
            key_obj(o, f, loc=tuple(m0 + off + V((0.1 * u, 0, 0.3 * u))), scale=(s,) * 3)
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def _torus(name, R_, r, mat):
    verts, faces = [], []
    n, m = 40, 8
    for i in range(n):
        a = TAU * i / n
        for j in range(m):
            b = TAU * j / m
            rr = R_ + r * math.cos(b)
            verts.append((rr * math.cos(a), rr * math.sin(a), r * math.sin(b)))
    for i in range(n):
        for j in range(m):
            faces.append((i * m + j, ((i + 1) % n) * m + j,
                          ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    return T.mesh_object(name, verts, faces, mat, smooth=True)


def shockwave(scene, fps, center):
    """Two rings racing out across the clearing, and a ring of dust."""
    for k, (z, dt, rmax) in enumerate(((0.45, 0.0, 6.0), (0.9, 0.1, 5.0))):
        o = _torus("Shockwave", 1.0, 0.03, white())
        f0, f1 = F(T_ROAR + 0.3 + dt, fps), F(T_ROAR + 1.1 + dt, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            r = 0.15 + rmax * (1 - (1 - u) ** 2)
            th = 1.0 + 2.0 * u
            key_obj(o, f, loc=(center.x, center.y, z),
                    scale=(r, r, th * (1 - sm((u - 0.6) / 0.4))))
        key_obj(o, f1 + 1, scale=(0, 0, 0))
    dust = _mat("Dust", lambda: T.toon("Dust", (0.85, 0.75, 0.6), rough=1.0,
                                       sheen=0.0, fuzz=0.5))
    for i in range(14):
        a = TAU * i / 14
        o = _blob("Dust", 1.0, dust)
        f0, f1 = F(T_ROAR + 0.05, fps), F(T_ROAR + 1.3, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        d = V((math.cos(a), math.sin(a), 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            s = 0.12 * (0.5 + u) * sm(u / 0.1) * sm((1 - u) / 0.4)
            key_obj(o, f, loc=tuple(center + d * (0.25 + 1.4 * (1 - (1 - u) ** 2))
                                    + V((0, 0, 0.06 + 0.1 * u))), scale=(s, s, s * 0.7))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def leaf_storm(scene, fps, site, center, rng):
    """Every near-tree leaf flies off, outward from Stripe, spinning."""
    for lf, rest in site["leaves"]:
        world = lf.parent.location + rest
        d = world - center
        dist = d.length
        out = V((d.x, d.y, 0)).normalized() if d.xy.length > 1e-3 else V((1, 0, 0))
        vel = out * rng.uniform(4.0, 5.5) + V((0, 0, rng.uniform(1.0, 2.2)))
        spin = V((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(-12, 12)))
        r0 = lf.rotation_euler.copy()
        t0 = T_ROAR + 0.1 + dist / 7.0
        f0, f1 = F(t0, fps), F(t0 + 1.4, fps)
        key_obj(lf, f0 - 1, loc=tuple(rest), rot=tuple(r0), scale=(1, 1, 1))
        for f in range(f0, f1 + 1):
            u = (f - f0) / fps
            p = rest + vel * u + V((0, 0, -1.2 * u * u))
            s = 1 - sm((u - 0.9) / 0.5)
            key_obj(lf, f, loc=tuple(p), rot=tuple(V(r0) + spin * u), scale=(s, s, s))
        key_obj(lf, f1 + 1, scale=(0, 0, 0))


def creak(scene, fps, site):
    """The bare trees rock from the blast, then creak gently."""
    for k, tr in enumerate(site["trees"]):
        if tr.name.startswith("PipTree"):
            continue                       # Pip's branch must not move
        for f in range(F(T_ROAR, fps), scene.frame_end + 1):
            t = (f - 1) / fps
            u = t - T_ROAR - 0.3
            a = 0.06 * math.exp(-max(u, 0) / 0.5) * math.sin(TAU * 1.3 * u) * (u > 0) \
                + 0.012 * math.sin(TAU * 0.4 * t + k) * sm(u / 1.5)
            key_obj(tr, f, rot=(0.5 * a, a, 0))
        key_obj(tr, F(T_ROAR, fps) - 1, rot=(0, 0, 0))


def feather_puff(scene, fps, pip, rng):
    """Pip's feathers blow off, away from Stripe; the fluff pops out."""
    f_roar = F(T_ROAR + 0.25, fps)
    scene.frame_set(f_roar)
    away = V((1.0, 0.45, 0.7)).normalized()
    for fe in pip["feathers"]:
        M = fe.parent.matrix_world.inverted().to_3x3()
        rest = fe.location.copy()
        r0 = fe.rotation_euler.copy()
        wd = (away + V((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4),
                        rng.uniform(-0.2, 0.5)))).normalized()
        local = M @ (wd * rng.uniform(2.2, 3.2))
        spin = V((rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(-8, 8)))
        f0 = F(T_ROAR + 0.25 + rng.uniform(0, 0.12), fps)
        f1 = f0 + 30
        key_obj(fe, f0 - 1, loc=tuple(rest), rot=tuple(r0), scale=(1, 1, 1))
        for f in range(f0, f1 + 1):
            u = (f - f0) / fps
            s = 1 - sm((u - 0.6) / 0.5)
            key_obj(fe, f, loc=tuple(rest + local * u), rot=tuple(V(r0) + spin * u),
                    scale=(s, s, s))
        key_obj(fe, f1 + 1, scale=(0, 0, 0))
    fl = pip["fluff"]
    for t, s in ((T_ROAR + 0.3, 0.0), (T_ROAR + 0.5, 1.2), (T_ROAR + 0.7, 1.0)):
        key_obj(fl, F(t, fps), scale=(s, s, s))
    # a few loose bits of fluff drifting down
    skin = _mat("LooseFluff", lambda: T.toon("LooseFluff", J.GREEN))
    for i in range(6):
        o = _blob("LooseFeather", 1.0, skin)
        f0, f1 = F(T_ROAR + 0.6 + 0.15 * i, fps), F(T_ROAR + 3.4 + 0.15 * i, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        x0 = PERCH + V((rng.uniform(-0.2, 0.3), rng.uniform(-0.25, 0.1), 0.35))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            p = x0 + V((0.08 * math.sin(6 * u + i), 0, -1.1 * u))
            key_obj(o, f, loc=tuple(p), rot=(0, 0.6 * math.sin(5 * u + i), 0),
                    scale=(0.025, 0.012, 0.004) if u < 0.97 else (0, 0, 0))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def modesty_leaf(scene, fps, pip):
    """A leaf flutters down; Pip catches it and holds it over himself."""
    leaf_m = _mat("LeafA2", lambda: _two(T.toon("LeafA2", (0.25, 0.62, 0.25), rough=0.8)))
    verts, faces = J._leaf_mesh(0.21, 0.09)
    o = T.mesh_object("ModestyLeaf", verts, faces, leaf_m, smooth=False)
    o.parent = pip["root"]
    held = V((0.085, 0.0, 0.02))
    held_rot = V((0.0, -math.pi / 2, 0.0))
    t0, t1 = T_SILENCE + 0.2, T_COVER
    key_obj(o, F(t0, fps) - 1, scale=(0, 0, 0))
    for f in range(F(t0, fps), scene.frame_end + 1):
        t = (f - 1) / fps
        u = sm((t - t0) / (t1 - t0))
        if t < t1:
            p = V((0.35, 0.1, 0.8)).lerp(held, u) + V((0.12 * math.sin(7 * t) * (1 - u), 0, 0))
            r = V((0.6 * math.sin(5 * t) * (1 - u), -1.2 * u - 0.3, 0.8 * (1 - u)))
        else:
            p, r = held + V((0, 0, 0.004 * math.sin(TAU * 0.5 * t))), held_rot
        r = r if t < t1 else held_rot
        key_obj(o, f, loc=tuple(p), rot=tuple(r if t >= t1 else r.lerp(held_rot, u)),
                scale=(1, 1, 1))


def _two(m):
    m.use_backface_culling = False
    return m


# ------------------------------------------------------------------- camera

def shoot(scene, fps, cam):
    def still(loc, aim):
        return lambda t: (loc, aim)

    def push(a0, a1, b0, b1, ts, te):
        return lambda t: (tuple(V(a0).lerp(V(a1), sm((t - ts) / (te - ts)))),
                          tuple(V(b0).lerp(V(b1), sm((t - ts) / (te - ts)))))

    two = ((0.6, -2.15, 0.8), (0.28, 0.35, 0.78))
    pip_close = ((0.28, -0.45, 1.32), (0.55, 0.65, 1.29))
    final = ((0.7, -3.3, 1.7), (-0.6, 0.9, 1.4))
    shots = [
        (0.0, push((0.35, -3.5, 1.25), (0.3, -3.1, 1.15), (-0.2, 0.6, 0.85),
                   (-0.1, 0.5, 0.8), 0, 3), 24),
        (3.0, still((0.75, -1.3, 0.55), (0.02, 0.0, 0.5)), 32),
        (4.9, still(*two), 27),
        (T_TRY2, still((0.8, -1.45, 0.6), (0.02, 0.0, 0.52)), 30),
        (9.75, still(*two), 27),
        (T_TRY3, still((1.45, -1.55, 0.75), (0.68, 0.25, 0.62)), 26),
        (T_TRY4, still((-0.25, -1.55, 0.6), (-0.9, 0.15, 0.38)), 28),
        (19.45, still(*pip_close), 36),
        (20.7, still((-0.32, -1.3, 0.5), (-0.42, 0.15, 0.42)), 32),
        (T_ROAR + 0.3, still((0.45, -3.4, 1.35), (-0.35, 0.7, 1.0)), 22),
        (T_SILENCE - 0.1, still(*pip_close), 38),
        (T_PULL, push(pip_close[0], final[0], pip_close[1], final[1],
                      T_PULL, T_PULL + 1.2), None),
        (T_LASTHIC - 0.3, push((-0.42, 0.92, 2.45), (-0.52, 0.97, 2.47), (-1.58, 1.4, 2.42),
                               (-1.58, 1.4, 2.44), T_LASTHIC - 0.3, 36.0), 30),
    ]
    cam.rotation_mode = "XYZ"
    events = [(T_HIC1, 0.008), (T_HIC2, 0.012), (T_ROAR, 0.09), (T_ROAR + 0.3, 0.04)]
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        t0, fn, lens = [s for s in shots if s[0] <= t + 1e-6][-1]
        if lens is None:
            lens = 38 + (22 - 38) * sm((t - T_PULL) / 1.2)
        loc, aim_ = fn(t)
        if scene.render.resolution_x > scene.render.resolution_y:
            lens *= W.LANDSCAPE_ZOOM
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        dx, dz = W.shake(t, events)
        rumble = 0.015 * during(t, T_ROAR, T_ROAR + 1.2, 0.1)
        dx += rumble * math.sin(53 * t) * math.sin(7 * t)
        dz += rumble * math.cos(61 * t)
        loc = V(loc) + V((dx, 0, dz))
        rot = (V(aim_) - loc + V((dx * 0.5, 0, dz * 0.5))).to_track_quat("-Z", "Y").to_euler()
        key_obj(cam, f, loc=tuple(loc), rot=tuple(rot))


# ================================================================== build

def record(scene, frames, objs):
    out = {k: [None] * (frames[-1] + 2) for k in objs}
    for f in frames:
        scene.frame_set(f)
        for k, (obj, local) in objs.items():
            out[k][f] = obj.matrix_world @ V(local)
    for k in out:
        out[k][0] = out[k][1]
        out[k][-1] = out[k][-2]
    return out


CLING_HEAD = cling_head()


def pip_look(t):
    """Pip's head yaw (relative to his body) to watch Stripe, or the camera
    once it is just the two of them."""
    sp = stripe_pos(t) + V((0, 0, 0.5))
    a = math.atan2(sp.y - PERCH.y, sp.x - PERCH.x)
    watch = max(-1.3, min(1.3, wrap(a - PIP_YAW)))
    return watch * (1 - during(t, T_SILENCE - 0.2, 37, 0.4)) \
        + 0.3 * during(t, T_SILENCE - 0.2, 37, 0.4)


def build(scene, fmt, **_):
    rng = random.Random(66)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    _mats.clear()
    site = J.jungle_set(scene, rng)

    stripe = J.tiger()
    pip = J.parrot()
    mouth = T.pivot("MouthSpot", stripe["head"], loc=(0.22, 0, -0.07))
    for f in frames:
        t = (f - 1) / fps
        pose_stripe(stripe, f, t)
        pose_pip(pip, f, t, pip_look(t))

    R = record(scene, frames, {
        "root": (stripe["root"], (0, 0, 0)),
        "pip_root": (pip["root"], (0, 0, 0)),
        "mouth": (mouth, (0, 0, 0)),
    })

    mew_arcs(scene, fps, mouth, T_MEW1 + 0.02, 0.05)
    mew_arcs(scene, fps, mouth, T_SQUEAK + 0.02, 0.03, n=2)
    mew_arcs(scene, fps, mouth, T_BLUB + 0.05, 0.04, n=2)
    mew_arcs(scene, fps, mouth, T_SHOUT + 0.02, 0.06)
    mew_arcs(scene, fps, mouth, T_LASTHIC + 0.48, 0.035, n=2)
    echo_arcs(scene, fps)
    splash(scene, fps, R, rng)
    center = LOG_SPOT + V((0, 0, 0.5))
    shockwave(scene, fps, V((LOG_SPOT.x, LOG_SPOT.y, 0.0)))
    leaf_storm(scene, fps, site, center, rng)
    creak(scene, fps, site)
    feather_puff(scene, fps, pip, rng)
    modesty_leaf(scene, fps, pip)

    cam = W.camera(scene, (0.35, -3.5, 1.25), (-0.2, 0.6, 0.85), lens=24)
    shoot(scene, fps, cam)

    n = frames[-1] + 2
    R["leaf_scales"], R["leaf_dists"] = [None] * n, [None] * n
    R["feather_scale"], R["fluff_scale"] = [None] * n, [None] * n
    leaves = site["leaves"]
    for f in frames:
        scene.frame_set(f)
        R["leaf_scales"][f] = [lf.scale.x for lf, _ in leaves]
        R["leaf_dists"][f] = [(lf.location - rest).length for lf, rest in leaves]
        R["feather_scale"][f] = sum(fe.scale.x for fe in pip["feathers"]) / len(pip["feathers"])
        R["fluff_scale"][f] = pip["fluff"].scale.x
    for k in ("leaf_scales", "leaf_dists", "feather_scale", "fluff_scale"):
        R[k][0], R[k][-1] = R[k][1], R[k][-2]
    scene.frame_set(1)
    return dict(stripe=stripe, pip=pip, site=site, R=R)
