"""Night Owl (Wondoodle Ep 8): Hoot the owl just wants to sleep; Rat-a-tat
the woodpecker keeps drumming. Leaf earmuffs, moving out along the branch
and one huge HOOO! all fail; Hoot falls asleep anyway and his snores shake
the whole oak, knocking the woodpecker off until he is the one wide awake.

Every part is keyed per frame from functions of time.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Euler, Quaternion, Vector

from animations import waterhole_ep1 as W
from bvid import forest as F

SECONDS = 36.0
sm, seq, during, key_obj = W.sm, W.seq, W.during, W.key_obj
V = Vector
TAU = math.tau

# ------------------------------------------------------------------ beats
T_SETTLE = (0.5, 3.0)
T_YAWN = 1.0
T_FLY_IN = (2.6, 4.0)
T_LAND = 4.0
T_DRUM1 = (4.4, 7.5)
T_MUFFS = (8.0, 12.8)
T_MUFF_OFF = 12.0         # the leaves flap off
T_MOVE = (13.0, 15.6)     # hop to the branch, waddle out, turn round
HOP_S = 0.9
T_HOP = (15.6, 16.5)      # Rat-a-tat follows him onto the branch
T_DRUM2 = (16.6, 18.8)
T_PUFF = (19.2, 22.3)
T_HOOO = 21.0
T_REPLY = (22.6, 24.0)
T_DROOP = 24.0
T_SLEEP = 26.0
T_SNORES = [27.2, 29.6, 32.0]
T_RECLING = 28.9          # knocked off, he flutters back onto the trunk
T_END = 34.0

DRUMS = [(4.4, 5.3), (5.9, 6.6), (7.0, 7.5),                    # first wake-up call
         (9.0, 9.6), (10.0, 10.8), (11.0, 12.1),                 # louder through the earmuffs
         (16.6, 17.6), (18.0, 18.8),                             # right beside his head
         (22.6, 23.0), (23.3, 24.0)]                             # the cheerful reply
DRUM_HZ = 12.0
NECK_REST = -0.75
NECK_STRIKE = 0.27        # beak tip just meets the bark at NECK_REST + NECK_STRIKE

HOLLOW = V(F.HOLLOW)
HOP_END = V((0.72, -0.06, F.BRANCH_Z))
OWL_BRANCH = V((1.2, -0.06, F.BRANCH_Z))
RAT_BRANCH = V((1.66, -0.04, F.BRANCH_Z))
RAT_IN = V((2.4, -0.9, 2.9))
FACE_CAM = -math.pi / 2   # owl root yaw that faces the camera (-Y)


def cling_at(z, ang=None):
    a = math.atan2(F.RAT_CLING[1], F.RAT_CLING[0]) if ang is None else ang
    return V((F.TRUNK_R * math.cos(a), F.TRUNK_R * math.sin(a), z))


RAT_CLING = V(F.RAT_CLING)
RAT_CLING2 = cling_at(F.RAT_CLING[2] - 0.1)
Q_CLING = Euler((0, 0, math.atan2(F.RAT_CLING[1], F.RAT_CLING[0]) + math.pi)).to_quaternion()
Q_BRANCH = Euler((0, -0.5, math.pi)).to_quaternion()     # perched upright, leaning in at the owl

OWL_BLINKS = [6.4, 7.3, 12.6, 14.6, 17.9, 24.7]
RAT_BLINKS = [6.8, 9.7, 14.2, 19.6, 25.5]
RAT_TWITCH = [31.8, 32.6, 33.1, 33.9, 34.4, 35.1, 35.6]


def F_(t, fps):
    return 1 + round(t * fps)


def bump(t, t0, up, down):
    """0 -> 1 over `up` s from t0, back to 0 over `down` s."""
    return sm((t - t0) / up) * sm((t0 + up + down - t) / down) if t > t0 else 0.0


def bez(a, b, c, u):
    return a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u


# ------------------------------------------------------------------ faces
#            lid (rot X; 1.75 shut, 0 half, -1.35 wide), tilt, beak, pupil
OWL_MOODS = {
    "neutral": (-0.6, 0.0, 0.0, 0.5),
    "sleepy": (0.2, 0.0, 0.0, 0.5),
    "asleep": (1.75, -0.15, 0.0, 0.5),
    "shock": (-1.35, -0.1, 0.25, 0.1),
    "annoyed": (0.0, 0.3, 0.0, 0.35),
    "hopeful": (-0.8, -0.2, 0.0, 0.7),
    "squeeze": (1.75, 0.3, 0.0, 0.5),
    "furious": (-0.5, 0.5, 0.15, 0.2),
    "defeated": (0.25, -0.45, 0.0, 0.6),
    "blissful": (1.75, -0.25, 0.05, 0.5),
}
FACE_OWL = [
    (0.0, 1.0, "sleepy", 0.3),
    (1.0, 2.2, "sleepy", 0.3),          # the big yawn
    (2.5, 4.4, "asleep", 0.4),
    (4.45, 5.8, "shock", 0.2),          # RAT-A-TAT!
    (5.8, 7.9, "annoyed", 0.3),
    (8.0, 8.7, "hopeful", 0.3),         # leaf earmuffs: a plan
    (8.8, 11.9, "squeeze", 0.3),        # eyes squeezed shut
    (12.1, 13.0, "annoyed", 0.25),      # the leaves flap off
    (13.1, 15.6, "hopeful", 0.3),       # off along the branch
    (15.7, 16.5, "sleepy", 0.3),
    (16.7, 17.4, "shock", 0.2),         # he followed!
    (17.5, 19.2, "annoyed", 0.3),
    (19.3, 22.3, "furious", 0.3),       # puff up, HOOO
    (22.5, 23.6, "shock", 0.2),         # ...he drums back?!
    (23.8, 25.6, "defeated", 0.3),
    (25.7, 26.6, "sleepy", 0.3),
    (26.7, 36.5, "blissful", 0.4),      # asleep at last
]
#            lid (rot Y; more negative = wider)
RAT_MOODS = {"neutral": -0.8, "cheeky": -0.45, "puzzled": -0.95, "frazzled": -1.2}
FACE_RAT = [
    (2.6, 8.0, "cheeky", 0.3),
    (8.5, 12.4, "cheeky", 0.3),
    (15.6, 21.0, "cheeky", 0.3),
    (21.2, 22.5, "puzzled", 0.3),
    (22.6, 24.6, "cheeky", 0.3),
    (27.3, 36.5, "frazzled", 0.3),
]


def _blend(t, table, moods, n):
    acc, tot = None, 0.0
    for a, b, mood, fade in table:
        w = during(t, a, b, fade)
        if w > 0:
            v = moods[mood]
            v = v if isinstance(v, tuple) else (v,)
            acc = [x * w for x in v] if acc is None else [x + w * y for x, y in zip(acc, v)]
            tot += w
    base = moods["neutral"]
    base = base if isinstance(base, tuple) else (base,)
    if acc is None:
        return tuple(base)
    if tot < 1:
        return tuple(acc[i] + (1 - tot) * base[i] for i in range(n))
    return tuple(x / tot for x in acc)


def owl_face(t):
    return _blend(t, FACE_OWL, OWL_MOODS, 4)


def rat_face(t):
    return _blend(t, FACE_RAT, RAT_MOODS, 1)[0]


def blink_k(t, times, dur=0.5):
    """0 open .. 1 shut, a soft cosine dip around each blink time."""
    h = dur / 2
    return max([0.5 + 0.5 * math.cos(math.pi * (t - b) / h) for b in times if abs(t - b) < h] or [0.0])


# ------------------------------------------------------------------ the owl

def owl_pos(t):
    if t < T_MOVE[0]:
        shuffle = 0.015 * math.sin(TAU * 1.4 * t) * during(t, 0.5, 2.4, 0.3)
        return HOLLOW + V((shuffle, 0, 0))
    h0 = T_MOVE[0]
    if t < h0 + HOP_S:
        u = sm((t - h0) / HOP_S)
        p = bez(HOLLOW, V((0.55, -0.9, F.BRANCH_Z + 0.55)), HOP_END, u)
        return p
    if t < 15.3:
        u = sm((t - h0 - HOP_S - 0.05) / (15.3 - h0 - HOP_S - 0.05))
        return HOP_END.lerp(OWL_BRANCH, u)
    return OWL_BRANCH.copy()


def owl_yaw(t):
    return seq(t, [(T_MOVE[0], FACE_CAM), (T_MOVE[0] + 0.5, 0.0), (15.25, 0.0), (15.75, FACE_CAM)])


def waddling(t):
    return during(t, T_MOVE[0] + HOP_S + 0.05, 15.3, 0.15)


def owl_scale(t):
    s = 1 + 0.015 * math.sin(TAU * t / 3.2)
    s += 0.1 * bump(t, 2.2, 0.25, 0.5)                       # fluffs up to sleep
    s += 0.12 * bump(t, 4.45, 0.12, 0.6)                     # feathers spring out
    s += 0.1 * bump(t, 16.7, 0.12, 0.6)
    s += 0.75 * seq(t, [(19.3, 0.0), (20.6, 1.0), (23.9, 1.0), (24.9, 0.0)])   # the puff-up
    for sn in T_SNORES:
        s += 0.08 * bump(t, sn - 0.9, 0.8, 0.25)             # the big inhale
    return s


def owl_wing(t):
    """Wing lift (rad, + = out and up)."""
    w = 0.35 * bump(t, 1.2, 0.3, 0.5)                        # yawn stretch
    w += 2.2 * seq(t, [(8.0, 0.0), (8.5, 1.0), (T_MUFF_OFF, 1.0), (T_MUFF_OFF + 0.5, 0.0)])
    hop = during(t, T_MOVE[0] - 0.1, T_MOVE[0] + HOP_S, 0.3)
    w += hop * (0.9 + 0.6 * math.sin(TAU * 2.2 * (t - T_MOVE[0])))
    w += 0.15 * waddling(t) * (1 + math.sin(TAU * 2.5 * t))
    w += 0.9 * during(t, 20.4, 22.4, 0.35)                   # wings spread, HOOO
    w -= 0.12 * during(t, 24.4, 36.5, 0.6)                   # drooped, asleep
    return w


def owl_head(t):
    """(pitch + = down, yaw + = towards world +X, roll)."""
    p = -0.35 * bump(t, T_YAWN, 0.4, 0.8)
    p += 0.15 * during(t, 2.7, 4.4, 0.4)
    look_up = during(t, 4.9, 7.8, 0.35) + during(t, 12.2, 12.95, 0.25)
    p -= 0.4 * look_up
    y = 0.55 * look_up
    at_rat = during(t, 17.0, 23.9, 0.35)
    y += 0.9 * at_rat
    p += 0.12 * at_rat - 0.15 * during(t, 20.8, 21.6, 0.2)   # chin up to HOOO
    p += 0.35 * during(t, 24.2, 26.4, 0.4)
    y += 0.3 * during(t, 24.2, 26.4, 0.4)
    asleep = during(t, 26.5, 36.5, 0.6)
    p += 0.2 * asleep
    r = 0.25 * asleep + 0.1 * during(t, 2.7, 4.4, 0.4)
    for sn in T_SNORES:
        p -= 0.22 * bump(t, sn - 0.05, 0.12, 0.6)            # head tossed back by the honk
    p += 0.03 * math.sin(TAU * t / 2.7)
    return p, y, r


def owl_beak(t):
    b = 1.0 * bump(t, T_YAWN, 0.4, 0.7)
    b += 1.0 * during(t, 20.8, 21.7, 0.2)
    for sn in T_SNORES:
        b += 0.6 * bump(t, sn - 0.05, 0.1, 0.6)
    return b


def pose_owl(o, f, t):
    key_obj(o["root"], f, loc=tuple(owl_pos(t)), rot=(0, 0, owl_yaw(t)))
    s = owl_scale(t)
    wd = waddling(t)
    roll = 0.12 * wd * math.sin(TAU * 2.5 * t)
    pitch = -0.1 * bump(t, T_YAWN, 0.4, 0.8) + 0.2 * during(t, 20.8, 21.6, 0.2) \
        + 0.15 * during(t, 24.2, 36.5, 0.5) + 0.08 * during(t, T_MOVE[0], T_MOVE[0] + HOP_S, 0.15)
    bob = 0.012 * wd * abs(math.sin(TAU * 2.5 * t))
    key_obj(o["body"], f, loc=(0, 0, bob), rot=(pitch, roll, 0), scale=(s, s, s * (1 + 0.04 * bump(t, T_YAWN, 0.4, 0.8))))
    hp, hy, hr = owl_head(t)
    key_obj(o["head"], f, rot=(hp, hr, hy))
    w = owl_wing(t)
    for wp, sg in zip(o["wings"], (-1, 1)):
        key_obj(wp, f, rot=(0, -sg * w, 0))
    for k, fp in enumerate(o["feet"]):
        lift = 0.03 * wd * max(0.0, math.sin(TAU * 2.5 * t + k * math.pi))
        lift += 0.012 * during(t, 0.5, 2.4, 0.3) * max(0.0, math.sin(TAU * 1.4 * t + k * math.pi))
        key_obj(fp, f, loc=((-1 if k == 0 else 1) * 0.05, -0.05, lift))

    lid, tilt, beak_m, pupil = owl_face(t)
    k = blink_k(t, OWL_BLINKS)
    lid_a = lid + (1.75 - lid) * k
    for i, (ld, br, pu) in enumerate(zip(o["lids"], o["brows"], o["pupils"])):
        sg = -1 if i == 0 else 1
        key_obj(ld, f, rot=(lid_a, tilt * sg, 0))
        bz = F.OWL_EYE_R * 1.05 - 0.008 * (lid + 0.6)
        e = ld.parent.location
        key_obj(br, f, loc=(e.x, e.y + 0.005, e.z + bz), rot=(0, 0.6 * tilt * sg, 0))
        sz = 0.6 + 0.7 * pupil
        key_obj(pu, f, scale=(sz, sz, sz))
    beak = max(beak_m, owl_beak(t))
    key_obj(o["beak_low"], f, rot=(0.6 * beak, 0, 0))
    return dict(lid=lid_a, lid_mood=lid, tilt=tilt, beak_mood=beak_m, beak=beak, pupil=pupil,
                owl_scale=s, head=hp + hy + hr, wing=w, brow=bz * 20)


# ------------------------------------------------------------- the woodpecker

def drumming(t):
    return any(a - 0.06 <= t <= b + 0.06 for a, b in DRUMS)


def neck_y(t):
    n = NECK_REST
    for a, b in DRUMS:
        if a - 0.06 <= t <= b + 0.06:
            amp = during(t, a, b, 0.06)
            n += NECK_STRIKE * amp * (0.5 - 0.5 * math.cos(TAU * DRUM_HZ * (t - a)))
    return n


def rat_pose(t):
    """(root position, root quaternion, flapping 0..1)."""
    if t < T_FLY_IN[0]:
        return RAT_IN.copy(), Q_CLING.copy(), 0.0
    if t < T_LAND:
        u = sm((t - T_FLY_IN[0]) / (T_LAND - T_FLY_IN[0]))
        p = bez(RAT_IN, V((1.2, -1.1, 2.6)), RAT_CLING, u)
        return p, Q_CLING.copy(), during(t, T_FLY_IN[0], T_LAND - 0.1, 0.1)
    if t < T_HOP[0]:
        return RAT_CLING.copy(), Q_CLING.copy(), 0.0
    if t < T_HOP[1]:
        u = sm((t - T_HOP[0]) / (T_HOP[1] - T_HOP[0]))
        p = bez(RAT_CLING, V((1.3, -0.25, F.BRANCH_Z + 0.5)), RAT_BRANCH, u)
        return p, Q_CLING.slerp(Q_BRANCH, u), during(t, T_HOP[0] + 0.05, T_HOP[1] - 0.05, 0.08)
    s0 = T_SNORES[0]
    if t < s0:
        return RAT_BRANCH.copy(), Q_BRANCH.copy(), 0.0
    if t < T_RECLING:
        u = (t - s0) / (T_RECLING - s0)
        p = bez(RAT_BRANCH, V((1.4, -0.4, F.BRANCH_Z + 1.0)), RAT_CLING2, sm(u))
        tumble = TAU * sm(min(1.0, (t - s0) / 0.8))
        q = Q_BRANCH.slerp(Q_CLING, sm(u)) @ Quaternion((0, 1, 0), tumble)
        return p, q, during(t, s0 + 0.6, T_RECLING - 0.05, 0.15)
    z = RAT_CLING2.z - 0.06 * sm((t - T_SNORES[1]) / 0.3) - 0.05 * sm((t - T_SNORES[2]) / 0.3)
    jig = sum(0.02 * math.exp(-(t - sn) / 0.25) * math.sin(40 * (t - sn)) for sn in T_SNORES[1:] if t >= sn)
    return cling_at(z, math.atan2(RAT_CLING2.y, RAT_CLING2.x) + jig), Q_CLING.copy(), 0.0


def pose_rat(r, f, t):
    p, q, flap = rat_pose(t)
    key_obj(r["root"], f, loc=tuple(p), quat=q)
    fraz = 0.15 * sm((t - T_SNORES[0] - 0.1) / 0.3)
    s = 1 + fraz + 0.02 * math.sin(TAU * t / 1.7)
    key_obj(r["body"], f, scale=(s, s, s))
    n = neck_y(t)
    key_obj(r["neck"], f, rot=(0, n, 0))
    tilt = 0.35 * during(t, 21.2, 22.5, 0.3)
    key_obj(r["head"], f, rot=(tilt, 0, 0))
    w = flap * (0.8 + 0.7 * math.sin(TAU * 4.0 * t))
    for wp, sg in zip(r["wings"], (-1, 1)):
        key_obj(wp, f, rot=(sg * w, 0, 0))
    lid = rat_face(t)
    lid_a = lid + (0.5 - lid) * blink_k(t, RAT_BLINKS, 0.3)
    for tw in RAT_TWITCH:
        lid_a += 0.35 * bump(t, tw, 0.05, 0.12)
    for ld in r["lids"]:
        key_obj(ld, f, rot=(0, lid_a, 0))
    return dict(rat_lid=lid_a, rat_lid_mood=lid, neck=n)


# ------------------------------------------------------------------ the tree

def tree_shake(t):
    x = y = 0.0
    for sn in T_SNORES:
        if t >= sn:
            k = math.exp(-(t - sn) / 0.6)
            x += 0.012 * k * math.sin(TAU * 3 * (t - sn))
            y += 0.008 * k * math.sin(TAU * 2.3 * (t - sn) + 1.0)
    return x, y


# ------------------------------------------------------------------ effects
_mats = {}


def _mat(name, make):
    m = _mats.get(name)
    try:
        if m is not None:
            m.name
            return m
    except ReferenceError:
        pass
    m = _mats[name] = make()
    return m


def hide(o, f):
    key_obj(o, f, scale=(0, 0, 0))


def wood_chips(t0, at, away, n, rng, fps):
    """Little splinters flicked off the bark from `at`, mostly along `away`."""
    m = _mat("Chip", lambda: F.mat("Chip", (0.55, 0.38, 0.22), 0.8))
    for i in range(n):
        o = F.ellipsoid("Chip", (0.006, 0.003, 0.002), m, segs=8)
        d = (away * rng.uniform(0.5, 1.0) + V((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6),
                                                 rng.uniform(0.2, 0.9)))).normalized()
        v = d * rng.uniform(0.6, 1.3)
        spin = V((rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)))
        ts = t0 + rng.uniform(0, 0.4)
        f0, f1 = F_(ts, fps), F_(ts + 0.9, fps)
        hide(o, f0 - 1)
        for f in range(f0, f1 + 1):
            dt = (f - f0) / fps
            p = at + v * dt + V((0, 0, -4.9 * dt * dt))
            key_obj(o, f, loc=tuple(p), rot=tuple(spin * dt), scale=(1, 1, 1))
        hide(o, f1 + 1)


def falling_leaves(t0, n, rng, fps, end):
    for i in range(n):
        o = F.leaf("FallLeaf", rng.uniform(0.07, 0.11))
        start = V((rng.uniform(-0.6, 2.0), rng.uniform(-0.8, 0.2), rng.uniform(2.5, 3.3)))
        ts = t0 + rng.uniform(0.0, 0.5)
        sway = rng.uniform(0.1, 0.25)
        ph = rng.uniform(0, TAU)
        f0, f1 = F_(ts, fps), min(F_(end, fps), F_(ts + 4.0, fps))
        hide(o, f0 - 1)
        for f in range(f0, f1 + 1):
            dt = (f - f0) / fps
            p = start + V((sway * math.sin(2.2 * dt + ph), 0.5 * sway * math.cos(1.7 * dt + ph), -0.75 * dt))
            key_obj(o, f, loc=tuple(p), rot=(0.8 * math.sin(2.2 * dt + ph), 0.6 * math.cos(1.9 * dt), ph + 0.7 * dt),
                    scale=(1, 1, 1))
        if f1 < F_(end, fps):
            hide(o, f1 + 1)


def earmuffs(o, fps):
    """Two big leaves held over his ears; returned so they can fly off."""
    out = []
    for i, wp in enumerate(o["wings"]):
        sg = -1 if i == 0 else 1          # pressed flat over the ear, held there by the wing
        piv = F.pivot(f"MuffHold{i}", o["head"], (sg * 0.17, -0.02, -0.03), rot=(0, -math.pi / 2, -sg * 0.9))
        lf = F.leaf(f"Earmuff{i}", 0.28, piv)
        f0, f1 = F_(7.95, fps), F_(8.15, fps)
        hide(lf, f0 - 1)
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            key_obj(lf, f, scale=(u, u, u))
        fe = F_(T_MUFF_OFF - 0.6, fps)
        for f in range(fe, F_(T_MUFF_OFF, fps) + 1):             # flapping in the din
            t = (f - 1) / fps
            key_obj(lf, f, rot=(0.25 * math.sin(TAU * 9 * t), 0, 0), scale=(1, 1, 1))
        hide(lf, F_(T_MUFF_OFF, fps) + 1)
        out.append(lf)
    return out


def fly_off(mats, fps, rng):
    for i, mw in enumerate(mats):
        o = F.leaf(f"MuffAway{i}", 0.28)
        q0 = mw.to_quaternion()
        p0 = mw.translation.copy()
        v = V(((-1 if i == 0 else 1) * rng.uniform(0.5, 0.8), rng.uniform(-0.5, -0.2), rng.uniform(1.0, 1.4)))
        f0, f1 = F_(T_MUFF_OFF, fps) + 1, F_(T_MUFF_OFF + 2.5, fps)
        hide(o, f0 - 1)
        for f in range(f0, f1 + 1):
            dt = (f - f0) / fps
            p = p0 + v * dt + V((0.1 * math.sin(3 * dt), 0, -1.6 * dt * dt))
            q = q0 @ Quaternion((1, 0.3, 0), 7 * dt)
            key_obj(o, f, loc=tuple(p), quat=q, scale=(1, 1, 1))
        hide(o, f1 + 1)


# ------------------------------------------------------------------ camera

def shoot(scene, fps, cam):
    def still(loc, aim):
        return lambda t: (V(loc), V(aim))

    def push(a0, a1, b0, b1, ts, te):
        return lambda t: (V(a0).lerp(V(a1), sm((t - ts) / (te - ts))),
                          V(b0).lerp(V(b1), sm((t - ts) / (te - ts))))

    hz = F.HOLLOW[2]
    owl_face_hollow = (0.0, F.HOLLOW[1], hz + 0.33)
    shots = [
        (0.0, push((0.2, -1.6, hz + 0.25), (0.1, -1.2, hz + 0.23), (0.03, F.HOLLOW[1], hz + 0.17),
                   (0.0, F.HOLLOW[1], hz + 0.21), 0.0, 3.4), 40),
        (T_FLY_IN[1] - 0.6, still((0.7, -2.0, hz + 0.5), (0.3, -0.2, hz + 0.35)), 32),
        (4.45, still((0.05, -1.25, hz + 0.36), owl_face_hollow), 55),
        (5.8, still((0.6, -1.7, hz + 0.35), (0.2, -0.25, hz + 0.27)), 34),
        (8.0, still((0.15, -1.35, hz + 0.25), (0.03, F.HOLLOW[1], hz + 0.2)), 40),
        (12.05, still((0.08, -1.4, hz + 0.15), (0.06, -0.3, hz + 0.3)), 40),
        (T_MOVE[0], still((1.5, -2.0, hz + 0.35), (0.85, -0.1, hz + 0.25)), 32),
        (T_HOP[1] + 0.1, still((1.45, -1.65, hz + 0.3), (1.43, -0.06, hz + 0.2)), 35),
        (17.4, still((1.55, -0.95, hz + 0.35), (1.25, -0.08, hz + 0.3)), 45),
        (T_PUFF[0], still((1.5, -1.45, hz - 0.12), (1.43, -0.06, hz + 0.3)), 28),
        (22.4, still((1.45, -1.65, hz + 0.3), (1.43, -0.06, hz + 0.2)), 35),
        (T_SLEEP, still((0.95, -2.7, hz + 0.5), (0.8, -0.1, hz + 0.42)), 30),
        (31.3, still((0.58, -0.72, RAT_CLING2.z + 0.06), RAT_CLING2 + V((0.04, 0, 0.07))), 60),
        (33.4, push((0.58, -0.72, RAT_CLING2.z + 0.06), (0.95, -2.3, hz + 0.45),
                    RAT_CLING2 + V((0.04, 0, 0.07)), (0.85, -0.06, hz + 0.3), 33.4, 35.6), 32),
    ]
    events = [(sn, 0.02) for sn in T_SNORES] + [(T_HOOO, 0.008), (4.45, 0.004)]
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.8
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        t0, fn, lens = [s for s in shots if s[0] <= t + 1e-6][-1]
        loc, aim = fn(t)
        if scene.render.resolution_x > scene.render.resolution_y:
            lens *= W.LANDSCAPE_ZOOM
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.focus_distance = (aim - loc).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        dx, dz = W.shake(t, events)
        loc = loc + V((dx, 0, dz))
        rot = (aim - loc + V((dx * 0.5, 0, dz * 0.5))).to_track_quat("-Z", "Y").to_euler()
        key_obj(cam, f, loc=tuple(loc), rot=tuple(rot))


# ================================================================== build

def build(scene, fmt, **_):
    rng = random.Random(8)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    n = frames[-1] + 2
    _mats.clear()
    F._mats.clear()
    site = F.forest_set(scene, rng)
    owl = F.owl()
    rat = F.woodpecker()

    R = {}
    for f in frames:
        t = (f - 1) / fps
        vals = pose_owl(owl, f, t)
        vals.update(pose_rat(rat, f, t))
        for k, v in vals.items():
            R.setdefault(k, [None] * n)[f] = v
        sx, sy = tree_shake(t)
        key_obj(site["tree"], f, rot=(sx, sy, 0))
    muffs = earmuffs(owl, fps)

    # hair and leaf instances only matter at render time: keep frame_set fast
    for ob in bpy.data.objects:
        for md in ob.modifiers:
            if md.type == "PARTICLE_SYSTEM":
                md.show_viewport = False

    beak_tip = F.pivot("RatBeakTip", rat["head"], (F.RAT_HEAD_R * 0.8 + 0.045, 0, -0.002))
    canopy0 = None
    pos = {k: [None] * n for k in ("owl_root", "rat_root", "rat_feet", "beak_tip")}
    rot = {k: [None] * n for k in ("owl_rot", "rat_rot")}
    R["owl_foot_z"] = [None] * n
    R["canopy_off"] = [None] * n
    muff_m = None
    for f in frames:
        scene.frame_set(f)
        pos["owl_root"][f] = owl["root"].matrix_world.translation.copy()
        pos["rat_root"][f] = rat["root"].matrix_world.translation.copy()
        pos["rat_feet"][f] = rat["feet"].matrix_world.translation.copy()
        pos["beak_tip"][f] = beak_tip.matrix_world.translation.copy()
        rot["owl_rot"][f] = owl["root"].matrix_world.to_quaternion()
        rot["rat_rot"][f] = rat["root"].matrix_world.to_quaternion()
        R["owl_foot_z"][f] = min(fp.matrix_world.translation.z for fp in owl["feet"])
        c = site["canopy"].matrix_world.translation.copy()
        canopy0 = canopy0 or c
        R["canopy_off"][f] = (c - canopy0).length
        if f == F_(T_MUFF_OFF, fps):
            muff_m = [m.matrix_world.copy() for m in muffs]
    R.update(pos)
    R.update(rot)
    for k in R:
        R[k][0] = R[k][1]
        R[k][-1] = R[k][-2]

    # effects
    fly_off(muff_m, fps, rng)
    for a, b in DRUMS:
        tm = (a + b) / 2
        at = R["beak_tip"][F_(tm, fps)]
        away = V((at.x, at.y, 0)).normalized() if tm < T_HOP[0] else V((0, 0, 1))
        wood_chips(a, at, away, 6 if b - a > 0.5 else 4, rng, fps)
    for sn in T_SNORES:
        falling_leaves(sn, 16, rng, fps, SECONDS)

    cam = W.camera(scene, (0.25, -2.3, 1.8), (0.05, -0.33, 1.72), lens=40)
    shoot(scene, fps, cam)
    scene.frame_set(1)
    return dict(owl=owl, rat=rat, site=site, R=R)
