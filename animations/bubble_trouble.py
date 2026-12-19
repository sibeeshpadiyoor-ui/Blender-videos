"""Wondoodle: "Bubble Trouble".

In a cosy living room, Pounce the tabby cat creeps out from behind the sofa
to catch Bloop the goldfish.  Try 1: he dips a paw in; Bloop blows a bubble
onto it, pop!  Try 2: a feather toy on a string; Bloop wraps the feather in
a bubble and it floats away.  Try 3: he drinks the bowl; a bubble goes up
his nose and he sneezes himself soggy and fluffy.  He sulks, then crouches
for a giant pounce... Bloop puffs his cheeks and blows one GIANT bubble.
The cat sails into it and floats up past the lamp and out of the window.
Bloop waves bye-bye.  Pop.

No dialogue.  Painterly look shared with the other Wondoodle shorts.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Vector

from animations import waterhole_ep1 as W
from bvid import livingroom as L
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau
V = Vector

# ------------------------------------------------------------------ beats
T_PEEK = (0.6, 2.6)
T_TRY1 = 3.0            # walks to the bowl
T_DIP = 4.8             # paw in the water
T_POP1 = 5.5            # bubble on the paw pops
T_TRY2 = 8.0            # back with the feather toy
T_DANGLE = 9.4
T_WRAP = 10.8           # Bloop wraps the feather in a bubble
T_DROP = 12.7           # the stick falls out of his mouth
T_TRY3 = 14.0           # leans in to drink
T_SIP = 15.3
T_NOSE = 16.4           # bubble up the nose
T_SNEEZE = 17.2
T_SULK = 20.0
T_CROUCH = 22.0
T_BLOW = 24.2           # Bloop starts the giant bubble
T_LEAP = (24.6, 25.6)
T_CATCH = 25.6
T_RISE = (26.8, 31.0)
T_WAVE = 33.0
T_EXIT = (33.4, 35.3)
T_POP = 35.6

BOWL = V(L.BOWL)
OPENING = V((L.BOWL[0], L.BOWL[1], L.BOWL[2] + L.BOWL_R * L.BOWL_OPEN))
WATER_Z = L.BOWL[2] + L.BOWL_R * L.WATER_TOP
HIDE = V((-1.35, 1.2, 0.0))
CORNER = V((-0.2, 1.15, 0.0))
SPOT = V((0.06, L.TABLE[1], 0.0))         # at the coffee table, facing the bowl
FEATHER_SPOT = V((-0.2, L.TABLE[1], 0.0))
OFFSCREEN = V((-1.6, -0.1, 0.0))
KNOCKED = V((-0.16, L.TABLE[1] - 0.02, 0.0))
LEAP_FROM = V((-0.7, 0.12, 0.0))
BIG_R = 0.46
CAT_CENTRE = V((0.06, 0.0, 0.3))          # body centre from the root (pose-neutral)
TOP = V((0.88, 0.72, 2.32))               # bubble's high point, past the lamp
OUTSIDE = V((1.3, 3.4, 1.75))
CAT_BLINKS = [2.0, 7.0, 9.1, 12.2, 15.0, 19.4, 21.5, 23.0, 27.9, 30.5, 32.6, 34.6]
FISH_BLINKS = [1.5, 4.0, 8.6, 13.4, 16.0, 21.0, 23.4, 28.4, 31.2, 34.0]


def F(t, fps):
    return 1 + round(t * fps)


def bump(t, t0, up, down):
    """0 → 1 over `up` s from t0, back to 0 over `down` s."""
    return sm((t - t0) / up) * sm((t0 + up + down - t) / down) if t > t0 else 0.0


# ------------------------------------------------------------ giant bubble

def big_r(t):
    return BIG_R * sm((t - T_BLOW) / (T_CATCH - 0.2 - T_BLOW)) if t > T_BLOW else 0.0


def big_centre(t):
    if t < T_RISE[0]:
        return OPENING + V((0, 0, big_r(t)))
    c0 = OPENING + V((0, 0, BIG_R))
    if t < T_EXIT[0]:
        p = c0.lerp(TOP, sm((t - T_RISE[0]) / (T_RISE[1] - T_RISE[0])))
        p += V((0.03 * math.sin(TAU * 0.5 * t), 0, 0.03 * math.sin(TAU * 0.4 * t)))
        return p
    win = V((L.WINDOW[0], L.WINDOW_PLANE, L.WINDOW[2] + 0.02))
    top = TOP + V((0.03 * math.sin(TAU * 0.5 * T_EXIT[0]), 0,
                   0.03 * math.sin(TAU * 0.4 * T_EXIT[0])))
    u = (t - T_EXIT[0]) / (T_EXIT[1] - T_EXIT[0])
    if u < 0.55:
        return top.lerp(win, sm(u / 0.55))
    return win.lerp(OUTSIDE, sm((u - 0.55) / 0.45))


def big_scale(t):
    """Wobble when the cat lands in it, gentle breathing after."""
    w = 0.09 * math.exp(-max(t - T_CATCH, 0) / 0.35) * math.sin(TAU * 4 * (t - T_CATCH)) \
        if t > T_CATCH else 0.0
    b = 0.015 * math.sin(TAU * 0.9 * t) if t > T_CATCH else 0.0
    return (1 + w + b, 1 - 0.6 * w + b, 1 - w - b)


# ------------------------------------------------------------- Pounce path

def leap_u(t):
    x = max(0.0, min(1.0, (t - T_LEAP[0]) / (T_LEAP[1] - T_LEAP[0])))
    return 0.6 * x + 0.4 * sm(x)


def in_bubble(t):
    return T_CATCH <= t < T_POP


def cat_pos(t):
    if t >= T_POP:
        c = big_centre(T_POP)
        dt = t - T_POP
        return c - CAT_CENTRE - V((0, 0, 4.9 * dt * dt))
    if t >= T_CATCH:
        return big_centre(t) - CAT_CENTRE + V((0, 0, 0.02 * math.sin(TAU * 1.4 * t)))
    if t >= T_LEAP[0]:
        u = leap_u(t)
        end = big_centre(T_CATCH) - CAT_CENTRE
        p = LEAP_FROM.lerp(end, u)
        p.z += 0.35 * math.sin(math.pi * u)
        return p
    return V(seq(t, [(0.0, tuple(HIDE)), (2.8, tuple(HIDE)), (3.5, tuple(CORNER)),
                     (4.4, tuple(SPOT)), (6.9, tuple(SPOT)), (7.7, tuple(OFFSCREEN)),
                     (7.9, tuple(OFFSCREEN)), (9.0, tuple(FEATHER_SPOT)),
                     (13.6, tuple(FEATHER_SPOT)), (14.2, tuple(SPOT)),
                     (T_SNEEZE, tuple(SPOT)), (T_SNEEZE + 0.3, tuple(KNOCKED)),
                     (21.4, tuple(KNOCKED)), (22.2, tuple(LEAP_FROM))]))


def cat_yaw(t):
    if t >= T_CATCH:
        return seq(t, [(T_CATCH, 0.0), (T_CATCH + 1.2, -0.9), (T_EXIT[0], -0.9),
                       (T_EXIT[1], -0.3)])
    return seq(t, [(0.0, 0.0), (2.8, 0.0), (3.3, -0.4), (3.7, -1.25), (4.2, -0.3),
                   (4.5, 0.0), (6.8, 0.0), (7.1, math.pi * 0.9), (7.7, math.pi * 0.9),
                   (8.0, 0.25), (8.9, 0.0), (21.3, 0.0), (21.5, -2.6), (21.9, -2.6),
                   (22.25, -0.15), (22.5, 0.15), (24.4, 0.15), (24.6, 0.18)])


def walking(t):
    return max(during(t, 2.8, 4.4, 0.15), during(t, 6.9, 7.7, 0.12),
               during(t, 7.9, 9.0, 0.15), during(t, 13.6, 14.2, 0.12),
               during(t, 21.4, 22.2, 0.12))


def sitting(t):
    return during(t, T_SULK, 21.3, 0.35)


def crouch(t):
    return during(t, 22.4, T_LEAP[0] - 0.05, 0.25)


# --------------------------------------------------------------- Pounce pose

def body_pitch(t):
    """- rears the chest up, + tips the nose down (about the hips)."""
    peek = -0.9 * during(t, T_PEEK[0], 2.75, 0.5)
    dip = -0.3 * during(t, 4.5, 5.6, 0.25)
    dangle = -0.12 * during(t, 9.0, 12.9, 0.3)
    drink = 0.22 * during(t, 14.5, T_SNEEZE - 0.1, 0.4)
    snz = -0.35 * bump(t, T_SNEEZE - 0.5, 0.4, 0.12) + 0.25 * bump(t, T_SNEEZE - 0.02, 0.1, 0.4)
    sit = -0.55 * sitting(t)
    cr = 0.12 * crouch(t)
    leap = -0.35 * during(t, T_LEAP[0], T_LEAP[0] + 0.45, 0.15) \
        + 0.25 * during(t, T_LEAP[0] + 0.55, T_CATCH, 0.15)
    float_ = -0.25 * during(t, T_CATCH + 0.3, T_POP, 0.4)
    return peek + dip + dangle + drink + snz + sit + cr + leap + float_


def body_drop(t):
    hide = 0.12 * (1 - sm((t - T_PEEK[0]) / 0.6)) + 0.12 * during(t, 2.4, 2.9, 0.15) * 0
    return hide + 0.15 * sitting(t) + 0.13 * crouch(t) \
        + 0.04 * during(t, 14.5, T_SNEEZE - 0.1, 0.4)


def head_rot(t):
    """(roll, pitch, yaw) of the head in the body's frame."""
    look_cam = -1.25 * during(t, T_PEEK[0], 2.9, 0.4)
    look_cam += -1.0 * during(t, 5.95, 6.8, 0.3)             # glare at the camera
    look_cam += -0.9 * during(t, 20.2, 21.2, 0.3)            # sulky look
    look_cam += -0.7 * during(t, T_WAVE - 0.4, T_POP, 0.4) if t < T_POP else 0.0
    peek_comp = 0.75 * during(t, T_PEEK[0], 2.75, 0.5)       # keep the face level
    pitch = peek_comp
    pitch += 0.35 * during(t, 3.9, 6.7, 0.3)                 # stares into the bowl
    pitch += -0.2 * during(t, 9.0, T_DANGLE, 0.2) + 0.25 * during(t, T_DANGLE, T_WRAP + 0.2, 0.3)
    # watches the feather bubble float up and away
    up = during(t, T_WRAP + 0.4, 13.6, 0.4)
    pitch += -0.75 * up * sm((t - T_WRAP - 0.4) / 1.6)
    pitch += 0.45 * during(t, 14.5, T_NOSE + 0.15, 0.35)     # drinks
    pitch += -0.3 * bump(t, T_NOSE + 0.1, 0.25, 0.4)         # nose twitch, ah..
    pitch += -0.35 * bump(t, T_SNEEZE - 0.5, 0.4, 0.12) + 0.45 * bump(t, T_SNEEZE - 0.03, 0.14, 0.45)
    pitch += 0.4 * crouch(t)                                 # eyes locked on the bowl
    pitch += 0.15 * sitting(t)
    yaw = look_cam
    yaw += 0.35 * up * sm((t - T_WRAP - 0.8) / 2.0)
    roll = 0.25 * during(t, 4.0, 4.7, 0.2) - 0.2 * during(t, 9.0, 9.4, 0.15)
    roll += 0.3 * during(t, 15.9, 16.4, 0.15)                # curious tilt at the bubble
    if t >= T_CATCH:
        k = during(t, T_CATCH + 0.3, T_POP, 0.4)
        yaw += -0.5 * k
        pitch += 0.1 * math.sin(TAU * 0.7 * t) * k
    return roll, pitch, yaw


def jaw_open(t):
    lap = 0.14 * abs(math.sin(TAU * 3.0 * t)) * during(t, T_SIP - 0.4, T_NOSE, 0.15)
    hold = 0.06 * during(t, 7.4, T_DROP - 0.1, 0.1)          # stick in his mouth
    drop = 0.35 * bump(t, T_DROP - 0.15, 0.15, 0.4)
    ahh = 0.18 * bump(t, T_SNEEZE - 0.5, 0.4, 0.1)
    choo = 0.4 * bump(t, T_SNEEZE - 0.06, 0.12, 0.3)
    yowl = 0.5 * during(t, T_LEAP[0] + 0.1, T_CATCH + 0.6, 0.25)
    meow = 0.35 * bump(t, 28.2, 0.12, 0.3) + 0.35 * bump(t, 30.3, 0.12, 0.3) \
        + 0.45 * bump(t, 33.9, 0.15, 0.35)
    grumble = 0.08 * during(t, 20.3, 20.9, 0.1)
    return lap + hold + drop + ahh + choo + yowl + meow + grumble


def eye_scale(t):
    """(wide, squash)."""
    wide = 1.0 + 0.2 * during(t, 5.4, 6.0, 0.08) + 0.25 * during(t, T_WRAP, 11.6, 0.1) \
        + 0.3 * during(t, T_BLOW, T_CATCH + 0.8, 0.12) + 0.2 * during(t, 28.0, 29.0, 0.2)
    narrow = 0.45 * crouch(t) + 0.4 * during(t, 20.1, 21.3, 0.3) \
        + 0.7 * bump(t, T_SNEEZE - 0.4, 0.35, 0.25) + 0.25 * during(t, 15.0, 16.0, 0.3)
    squash = max(0.06, (1 - narrow) * blink(t, CAT_BLINKS))
    return wide, squash


# Facial expressions.  Each mood is (lid, tilt, mouth, pupil):
#   lid    upper-lid rotation: -1.3 wide open, 0 half shut, +0.5 nearly shut
#   tilt   + angry (inner corners down), - worried (inner corners up)
#   mouth  + smile, - frown
#   pupil  0 thin slit .. 1 big round (excited / hunting)
MOODS = {
    "neutral":    (-0.7, 0.0, 0.1, 0.45),
    "sly":        (-0.1, 0.3, 0.8, 0.35),
    "excited":    (-1.05, -0.1, 0.7, 1.0),
    "shock":      (-1.35, -0.25, -0.4, 0.0),
    "angry":      (-0.35, 0.6, -0.9, 0.15),
    "sad":        (-0.5, -0.8, -0.8, 0.85),
    "content":    (0.3, -0.15, 0.6, 0.5),
    "determined": (-0.45, 0.5, 0.5, 1.0),
    "grumpy":     (0.0, 0.4, -1.0, 0.3),
    "panic":      (-1.25, -0.65, -0.7, 0.1),
    "sheepish":   (-0.45, -0.45, 0.45, 0.7),
}

# (start, end, mood, fade): what Pounce feels, beat by beat
FACE = [
    (0.5, 2.9, "sly", 0.3),            # peeking over the sofa
    (3.0, 4.75, "excited", 0.25),      # a fish!
    (5.45, 5.95, "shock", 0.12),       # bubble pops on his paw
    (5.95, 7.6, "angry", 0.2),         # glares at the camera
    (8.0, 10.7, "sly", 0.3),           # the feather trick
    (10.8, 11.5, "shock", 0.12),       # feather wrapped in a bubble
    (11.6, 13.8, "sad", 0.3),          # watches it float away
    (14.2, 15.9, "content", 0.3),      # a nice drink
    (15.95, 16.7, "shock", 0.15),      # bubble up the nose
    (17.4, 19.9, "sad", 0.3),          # soaked and fluffy
    (20.0, 21.5, "grumpy", 0.3),       # the sulk
    (22.2, 24.25, "determined", 0.3),  # crouch, wiggle
    (24.25, 25.4, "shock", 0.15),      # a GIANT bubble
    (25.5, 29.0, "panic", 0.3),        # caught!
    (29.0, 32.8, "sad", 0.4),          # floating, resigned
    (32.9, 36.5, "sheepish", 0.4),     # waved off by a fish
]


def face(t):
    """(lid, tilt, mouth, pupil) at time t, blended between moods."""
    acc, tot = [0.0] * 4, 0.0
    for a, b, mood, fade in FACE:
        w = during(t, a, b, fade)
        if w > 0:
            tot += w
            for i, v in enumerate(MOODS[mood]):
                acc[i] += w * v
    n = MOODS["neutral"]
    if tot < 1:
        return tuple(acc[i] + (1 - tot) * n[i] for i in range(4))
    return tuple(x / tot for x in acc)


def pose_face(c, f, t):
    lid, tilt, mouth, pupil = face(t)
    for k, (ld, pu) in enumerate(zip(c["lids"], c["pupils"])):
        sg = -1 if k == 0 else 1
        key_obj(ld, f, rot=(tilt * sg, lid, 0))
        sz = 0.8 + 0.45 * pupil
        key_obj(pu, f, scale=(sz, (0.3 + 0.75 * pupil) * sz, sz))
    for mp, sg in zip(c["mouth"], (-1, 1)):
        sm_ = max(0.0, mouth)
        key_obj(mp, f, loc=(0.1335 + 0.008 * sm_, 0, -0.04 - 0.005 * sm_),
                rot=((0.45 if mouth > 0 else 0.6) * mouth * sg, 0, (0.45 - 0.15 * sm_) * sg))


def ear_back(t):
    return during(t, 5.45, 6.6, 0.3) + 0.8 * during(t, T_SNEEZE + 0.1, 21.4, 0.3) \
        + 0.6 * crouch(t) + 0.5 * during(t, T_CATCH, T_POP, 0.3)


def fur_puff(t):
    return 0.28 * sm((t - T_SNEEZE) / 0.12) * (1 - 0.45 * sm((t - 18.2) / 0.8)) \
        if t > T_SNEEZE else 0.0


def spine_split(t, p):
    """(hips pitch, chest pitch relative to hips): the back takes the body
    pitch in two places, plus its own curves (sitting, crouch, bubble)."""
    arch = 0.22 * crouch(t) - 0.3 * sitting(t) \
        + 0.25 * during(t, T_CATCH + 0.3, T_POP, 0.4) \
        - 0.18 * during(t, T_LEAP[0] + 0.05, T_CATCH, 0.12) \
        + 0.1 * bump(t, T_SNEEZE - 0.05, 0.15, 0.4)
    hips = 0.55 * p + arch
    return hips, p - hips


def solve_leg(phi, d):
    """Two-bone leg: the line from root to paw centre points at world angle
    phi (about Y; + swings the paw back) and is d long.  The joint (elbow or
    hock) sits behind the line.  Returns (upper world angle, knee angle)."""
    l1, l2 = L.THIGH, L.SHIN - L.PAW_DROP
    top, soft = l1 + l2 - 0.002, 0.04      # ease into full stretch, no snap
    if d > top - soft:
        d = top - soft * math.exp(-(d - (top - soft)) / soft)
    d = max(0.05, d)
    al = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    k = math.acos(max(-1.0, min(1.0, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2))))
    return phi + al, -(math.pi - k)


def leg_root_z(front, y_hips, dz, hp, cp):
    """Height of a leg root above the floor (roll and yaw ignored)."""
    z = L.HIPS[2] - dz
    if not front:
        return z - 0.02 * math.cos(hp)
    cx, cz = L.CHEST[0], L.CHEST[2]
    z += -cx * math.sin(hp) + cz * math.cos(hp)
    fx, fz = L.FRONT_ROOT[0], L.FRONT_ROOT[2]
    return z - fx * math.sin(hp + cp) + fz * math.cos(hp + cp)


def pose_cat(c, f, t):
    key_obj(c["root"], f, loc=tuple(cat_pos(t)), rot=(0, 0, cat_yaw(t)))
    w = walking(t)
    ph = TAU * 2.6 * t
    p, dz = body_pitch(t), body_drop(t)
    hp, cp = spine_split(t, p)
    shake = 0.25 * math.sin(TAU * 7 * t) * during(t, 18.3, 19.1, 0.12)
    wig = 0.12 * math.sin(TAU * 3.2 * t) * during(t, 23.0, T_LEAP[0] - 0.15, 0.2)
    bob = 0.012 * abs(math.sin(ph)) * w
    breathe = 0.012 * math.sin(TAU * 0.45 * t)
    stretch = 0.1 * during(t, T_LEAP[0] + 0.05, T_CATCH, 0.12)
    sway = 0.06 * math.sin(ph) * w
    key_obj(c["body"], f, loc=(L.HIPS[0], 0, L.HIPS[2] - dz + bob),
            rot=(shake, hp, sway + wig))
    key_obj(c["chest"], f, rot=(-0.5 * shake, cp, -1.6 * sway - 0.7 * wig),
            scale=(1 + stretch, 1 + breathe, 1 + breathe))
    fp = fur_puff(t)
    for o in c["fur"]:
        key_obj(o, f, scale=(1 + 0.6 * fp, 1 + fp, 1 + fp))

    roll, pitch, yaw = head_rot(t)
    key_obj(c["head"], f, rot=(roll, pitch, yaw + 0.9 * sway + 0.3 * wig))
    key_obj(c["jaw"], f, rot=(0, jaw_open(t), 0))
    wide, squash = eye_scale(t)
    for ey in c["eyes"]:
        key_obj(ey, f, scale=(wide, wide, wide * squash))
    cross = during(t, 20.0, 21.4, 0.3) + crouch(t)
    lift = 0.012 * (during(t, T_WRAP, 11.6, 0.1) + during(t, T_BLOW, T_CATCH + 0.8, 0.12))
    lid, tilt, _, _ = face(t)
    up = 0.01 * max(0.0, -lid - 0.7) - 0.008 * max(0.0, tilt)
    for br, sg in zip(c["brows"], (-1, 1)):
        key_obj(br, f, loc=(0.08, 0.062 * sg, 0.062 + lift + up - 0.006 * cross),
                rot=(0.7 * tilt * sg, 0, 0))
    pose_face(c, f, t)
    eb = ear_back(t)
    for e, sg in zip(c["ears"], (-1, 1)):
        key_obj(e, f, rot=((0.3 + 0.9 * eb) * sg, 0.5 * eb, 0))

    # legs: jointed.  On the ground each paw stays under its shoulder or hip
    # and the knee bends to take up the height; the FR paw dips into the
    # bowl and shakes; stretched in the leap; paddling in the bubble
    ground = 1 - during(t, T_LEAP[0] + 0.02, 40, 0.26)
    flo = during(t, T_CATCH + 0.15, T_POP + 1, 0.3)
    leap = during(t, T_LEAP[0] + 0.02, T_CATCH, 0.26)
    for k, (lg, kn, pw_) in enumerate(zip(c["legs"], c["knees"], c["paws"])):
        front = k < 2
        parent = hp + cp if front else hp
        gait = 1 if k in (0, 3) else -1
        swing = 0.4 * math.sin(ph) * w * gait
        lift_ = 0.035 * max(0.0, math.cos(ph) * gait) * w
        h = leg_root_z(front, 0, dz - bob, hp, cp) - L.PAW_DROP - lift_
        phi, d = -swing, h / max(0.3, math.cos(swing))
        if k == 1:          # front right: the fishing paw
            reach = during(t, 4.6, 5.55, 0.2)
            dip = during(t, T_DIP, T_POP1, 0.15)
            phi = phi * (1 - reach) - (2.1 - 0.35 * dip) * reach
            d = d * (1 - reach) + 0.27 * reach
            sh = during(t, 5.65, 6.6, 0.1)
            phi += sh * (-1.2 - phi) + 0.35 * math.sin(TAU * 8 * t) * sh
            d += sh * (0.22 - d)
        # in the air: front paws reach forward, hind legs trail, then paddle
        air_phi = (-1.1 if front else 1.0) * (0.6 + 0.4 * leap)
        pad = (-0.7 if front else 0.4) + 0.5 * math.sin(TAU * 2.5 * t + (k % 2) * math.pi
                                                      + (0.6 if front else 0))
        air_phi = air_phi * (1 - flo) + pad * flo
        air_d = 0.27 * leap + (0.21 + 0.02 * math.sin(TAU * 2.5 * t + k)) * (1 - leap)
        phi = phi * ground + (air_phi + parent) * (1 - ground)
        d = d * ground + air_d * (1 - ground)
        up, knee = solve_leg(phi, d)
        if front:           # front joints bend forward, hind hocks back
            up, knee = 2 * phi - up, -knee
        key_obj(lg, f, rot=(0, up - parent, 0))
        key_obj(kn, f, rot=(0, knee, 0))
        key_obj(pw_, f, rot=(0, -(up + knee) * ground, 0))

    # tail: a flowing S, up and curious; twitching when hunting, limp when
    # sulking, puffed after the sneeze, curled in the bubble
    twitch = during(t, 22.4, T_LEAP[0], 0.2)
    limp = sitting(t) + 0.6 * during(t, T_SNEEZE + 0.3, T_SULK, 0.4)
    curl = during(t, T_CATCH, T_POP, 0.4)
    n = len(c["tail"])
    for k, seg in enumerate(c["tail"]):
        u = k / (n - 1)
        wag = (0.1 + 0.12 * u) * math.sin(TAU * 0.55 * t - 0.75 * k) \
            + 0.3 * math.sin(TAU * 3 * t - k) * twitch * u \
            + 0.12 * math.sin(ph - 0.6 * k) * w
        bend = 0.08 * math.sin(TAU * 0.35 * t - 0.5 * k)
        if k == 0:
            key_obj(seg, f, rot=(0, -0.5 + 0.9 * limp - 0.2 * curl, math.pi + wag),
                    scale=(1 + 0.5 * fp,) * 3)
        else:
            key_obj(seg, f, rot=(0, -0.15 + bend + 0.22 * limp - 0.22 * curl
                                 + (0.1 if k > n - 4 else 0.0) * (1 - limp), wag))


# ----------------------------------------------------------------- Bloop

def fish_pos(t):
    idle = V((0.035 * math.sin(TAU * 0.12 * t), 0.025 * math.sin(TAU * 0.24 * t),
              0.008 * math.sin(TAU * 0.6 * t)))
    act = max(during(t, 4.6, 6.0, 0.3), during(t, 10.2, 11.3, 0.3),
              during(t, 15.6, 16.5, 0.3), during(t, 23.6, 26.2, 0.3),
              during(t, 32.6, 34.0, 0.3))
    target = seq(t, [(0.0, (-0.04, 0.0, 0.0)), (4.4, (-0.04, 0.0, 0.0)),
                     (4.9, (-0.06, -0.01, 0.0)), (6.2, (-0.06, -0.01, 0.0)),
                     (10.0, (-0.05, 0.0, 0.02)), (11.5, (-0.05, 0.0, 0.02)),
                     (15.4, (-0.04, 0.0, 0.04)), (16.6, (-0.04, 0.0, 0.04)),
                     (23.4, (0.0, -0.02, 0.03)), (26.4, (0.0, -0.02, 0.03)),
                     (32.4, (0.0, -0.06, 0.0)), (34.2, (0.0, -0.06, 0.0))])
    return BOWL + V((0, 0, -0.035)) + idle * (1 - act) + V(target) * act


def fish_yaw(t):
    """Faces the cat (-X, yaw -pi) to blow, the camera (-Y) to giggle and
    wave; otherwise turns lazily left and right.  Every target lies in
    (-pi, 0] so plain blending never wraps."""
    idle = -math.pi / 2 + 1.2 * math.sin(TAU * 0.12 * t)
    face_cat = max(during(t, 4.5, 5.7, 0.25), during(t, 9.8, 11.2, 0.3),
                   during(t, 15.4, 16.6, 0.3), during(t, 22.0, 23.6, 0.4))
    face_cam = max(during(t, 5.9, 7.6, 0.25), during(t, 11.4, 13.4, 0.3),
                   during(t, 17.4, 19.6, 0.3), during(t, 23.7, 36.5, 0.4))
    y = idle * (1 - face_cat) - math.pi * face_cat
    return y * (1 - face_cam) - (math.pi / 2) * face_cam


def giggling(t):
    return max(during(t, 5.9, 7.6, 0.2), during(t, 11.4, 13.4, 0.25),
               during(t, 17.4, 19.6, 0.25), during(t, 26.0, 28.0, 0.25))


def puff_in(t):
    """Cheeks puffed (big breath) before each blow."""
    return 0.6 * bump(t, 4.9, 0.2, 0.25) + 0.6 * bump(t, 10.4, 0.25, 0.25) \
        + 0.6 * bump(t, 15.7, 0.2, 0.25) + 1.6 * bump(t, 23.6, 0.5, 0.2) \
        - 0.0


def blowing(t):
    return max(during(t, 5.1, 5.4, 0.08), during(t, 10.65, 11.0, 0.08),
               during(t, 15.95, 16.3, 0.08), during(t, 24.1, 25.5, 0.12))


def pose_fish(fi, f, t):
    g = giggling(t)
    jig = 0.012 * math.sin(TAU * 7 * t) * g
    key_obj(fi["root"], f, loc=tuple(fish_pos(t) + V((0, 0, jig))),
            rot=(0, 0.25 * during(t, 23.7, 25.8, 0.25) * -1 + 0.15 * math.sin(TAU * 7 * t) * g,
                 fish_yaw(t)))
    pf = puff_in(t)
    key_obj(fi["body"], f, scale=(1 + 0.12 * pf,) * 3)
    for ch in fi["cheeks"]:
        key_obj(ch, f, scale=(1 + 0.5 * pf, 1 + 0.9 * pf, 1 + 0.6 * pf))
    b = blowing(t)
    key_obj(fi["lips"], f, scale=(1 + 0.8 * b, 1 - 0.4 * b, 1 - 0.3 * b + 0.3 * g))
    key_obj(fi["tail"], f, rot=(0, 0, 0.35 * math.sin(TAU * (1.2 + 2.5 * g) * t)))
    wave = during(t, T_WAVE, T_WAVE + 1.4, 0.2)
    for k, fn in enumerate(fi["fins"][:2]):
        sg = -1 if k == 0 else 1
        base = (0.4 if k == 0 else -0.4)
        flap = 0.35 * math.sin(TAU * 2.2 * t + k) + 0.5 * math.sin(TAU * 6 * t) * g
        if k == 1:
            flap = flap * (1 - wave) + (1.2 + 0.5 * math.sin(TAU * 3 * t)) * wave * sg
        key_obj(fn, f, rot=(base + flap * 0.5, 0, sg * 0.5))
    key_obj(fi["fins"][2], f, rot=(0.12 * math.sin(TAU * 1.5 * t), 0.3, 0))
    sq = blink(t, FISH_BLINKS) * (1 - 0.6 * g)
    for ey in fi["eyes"]:
        key_obj(ey, f, scale=(1, 1, max(0.08, sq)))


# ----------------------------------------------------------------- effects

_mats = {}


def _mat(name, make):
    if name not in _mats:
        _mats[name] = make()
    return _mats[name]


def drop_mat():
    return _mat("Drop", lambda: L.see_through("Drop", (0.55, 0.8, 1.0), 0.6, 0.05, 0.8, 0.2))


def hide(o, f):
    key_obj(o, f, scale=(0, 0, 0))


def droplets(t0, at, n, rng, fps, speed=(0.4, 1.2), up=(0.6, 1.4), r=(0.006, 0.012)):
    for i in range(n):
        o = T.ellipsoid("Droplet", (1, 1, 1), drop_mat(), outline=False)
        a = rng.uniform(0, TAU)
        sp = rng.uniform(*speed)
        v = V((sp * math.cos(a) * 0.6, sp * math.sin(a) * 0.6, rng.uniform(*up)))
        rr = rng.uniform(*r)
        f0 = F(t0, fps)
        hide(o, f0 - 1)
        for f in range(f0, f0 + 24):
            dt = (f - f0) / fps
            p = V(at) + v * dt + V((0, 0, -4.9 * dt * dt))
            key_obj(o, f, loc=tuple(p), scale=(rr,) * 3 if p.z > 0.01 else (0, 0, 0))
        hide(o, f0 + 24)


def small_bubble(name, path, t0, t1, r_of_u, fps, pop=None, rng=None):
    """A bubble that follows path(u) for u in 0..1 with radius r_of_u(u)."""
    o = L.bubble(name, 1.0)
    f0, f1 = F(t0, fps), F(t1, fps)
    hide(o, f0 - 1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(f1 - f0, 1)
        key_obj(o, f, loc=tuple(path(u)), scale=(max(r_of_u(u), 0.0),) * 3)
    hide(o, f1 + 1)
    if pop is not None:
        droplets(t1, path(1.0), 10, rng, fps, speed=(0.3, 0.8), up=(0.3, 0.9))
    return o


def giggle_bubbles(R, t0, t1, rng, fps):
    t = t0
    k = 0
    while t < t1:
        f = F(t, fps)
        start = R["lips"][f]
        end_z = WATER_Z - 0.008
        dur = 0.6
        dx, dy = rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)
        rr = rng.uniform(0.005, 0.009)
        o = T.ellipsoid("GiggleBubble", (1, 1, 1), _mat("TinyBubble", lambda: L.see_through(
            "TinyBubble", (0.9, 0.97, 1.0), 0.35, 0.02, 1.0, 0.3)), outline=False)
        fa, fb = F(t, fps), F(t + dur, fps)
        hide(o, fa - 1)
        for ff in range(fa, fb + 1):
            u = (ff - fa) / max(fb - fa, 1)
            z = start.z + (end_z - start.z) * u
            key_obj(o, ff, loc=(start.x + dx * u + 0.004 * math.sin(20 * u), start.y + dy * u, z),
                    scale=(rr * sm(u / 0.2),) * 3)
        hide(o, fb + 1)
        t += rng.uniform(0.07, 0.14)
        k += 1


def feather_toy(scene, fps, cat, R, rng):
    """Stick held in Pounce's mouth with a string and a feather; Bloop
    wraps the feather in a bubble that floats away; the stick drops."""
    wood = T.toon("ToyStick", (0.75, 0.55, 0.3))
    pink = T.toon("Feather", (1.0, 0.45, 0.7), rough=1.0, sheen=0.3, fuzz=0.3)
    teal = T.toon("Feather2", (0.3, 0.8, 0.85), rough=1.0, sheen=0.3, fuzz=0.3)
    string_m = T.toon("String", (0.95, 0.95, 0.9))
    held = T.pivot("StickHeld", cat["head"], loc=(0.11, 0, -0.05), rot=(0, -0.5, 0))
    T.limb("Stick", 0.008, 0.007, 0.34, wood, held, axis="X", outline=False)
    tip = T.pivot("StickTip", held, loc=(0.34, 0, 0))
    hold0, hold1 = F(7.4, fps), F(T_DROP, fps)
    for f in range(1, scene.frame_end + 1):
        on = hold0 <= f < hold1
        key_obj(held, f, scale=(1, 1, 1) if on else (0, 0, 0))
    frames = range(1, scene.frame_end + 1)
    tips, bases = {}, {}
    for f in frames:
        scene.frame_set(f)
        tips[f] = tip.matrix_world.translation.copy()
        bases[f] = held.matrix_world.translation.copy()

    feather = T.pivot("FeatherToy")
    for k, (m, rot) in enumerate(((pink, (0.3, 0.2, 0)), (teal, (-0.3, -0.2, 0.4)),
                                  (pink, (0.0, -0.35, -0.5)))):
        T.ellipsoid("FeatherVane", (0.016, 0.008, 0.065), m, feather,
                    loc=(0, 0, 0.045), rot=rot, outline=False)
    string = T.pivot("String")
    T.limb("StringMesh", 0.003, 0.003, 1.0, string_m, string, axis="-Z", outline=False)
    SL = 0.2
    wrap_f = F(T_WRAP, fps)
    fb = small_bubble_path = None  # noqa: F841

    def fpath(t):
        """Feather position after it is wrapped: rises and drifts away."""
        f0 = F(T_WRAP + 0.35, fps)
        p0 = tips[f0] + V((0, 0, -SL))
        u = max(0.0, (t - (T_WRAP + 0.35)) / 2.6)
        return p0 + V((-0.35 * sm(u), -0.35 * sm(u), 0.9 * sm(u) + 0.2 * u * u))

    for f in frames:
        t = (f - 1) / fps
        on = hold0 <= f < hold1
        if f < wrap_f + F(0.35, fps) - 1:
            sway = V((0.012 * math.sin(TAU * 1.3 * t), 0, 0))
            fp = tips[f] + V((0, 0, -SL)) + sway
            key_obj(feather, f, loc=tuple(fp), scale=(1, 1, 1) if on else (0, 0, 0))
            ln = SL
        else:
            fp = fpath(t)
            key_obj(feather, f, loc=tuple(fp), scale=(1, 1, 1) if t < 14.2 else (0, 0, 0))
            ln = 0.06 + 0.02 * math.sin(TAU * 1.1 * t)
        key_obj(string, f, loc=tuple(tips[f]), scale=(1, 1, ln) if on else (0, 0, 0))
    # the feather bubble
    o = L.bubble("FeatherBubble", 1.0)
    fa, fb2 = F(T_WRAP, fps), F(14.2, fps)
    hide(o, fa - 1)
    for f in range(fa, fb2 + 1):
        t = (f - 1) / fps
        g = sm((t - T_WRAP) / 0.35)
        c = tips[min(f, F(T_WRAP + 0.35, fps))] + V((0, 0, -SL + 0.045)) if t < T_WRAP + 0.35 \
            else fpath(t) + V((0, 0, 0.045))
        key_obj(o, f, loc=tuple(c), scale=(0.1 * g,) * 3)
    hide(o, fb2 + 1)
    # the dropped stick: falls from his mouth to the floor
    drop = T.pivot("StickDropped")
    T.limb("StickD", 0.008, 0.007, 0.34, wood, drop, axis="X", outline=False)
    b0, t0 = bases[hold1 - 1], tips[hold1 - 1]
    d = (t0 - b0)
    q0 = d.to_track_quat("X", "Z")
    land = V((b0.x, b0.y, 0.012))
    q1 = V((d.x, d.y, 0)).to_track_quat("X", "Z")
    hide(drop, hold1 - 1)
    nfall = 8
    for k in range(nfall + 1):
        u = k / nfall
        p = b0.lerp(land, u * u)
        q = q0.slerp(q1, u)
        key_obj(drop, hold1 + k, loc=tuple(p), quat=q, scale=(1, 1, 1))
    for k in (1, 2, 3):
        key_obj(drop, hold1 + nfall + k, loc=(land.x, land.y, 0.012 + 0.03 / k ** 2 * (k % 2)),
                quat=q1, scale=(1, 1, 1))
    key_obj(drop, scene.frame_end, loc=tuple(land), quat=q1, scale=(1, 1, 1))
    return feather


def sneeze_spray(t0, at, fps, rng):
    for i in range(16):
        o = T.ellipsoid("Spray", (1, 1, 1), drop_mat(), outline=False)
        v = V((rng.uniform(0.6, 1.6), rng.uniform(-0.5, 0.5), rng.uniform(0.0, 0.8)))
        f0 = F(t0 + 0.01 * i, fps)
        rr = rng.uniform(0.005, 0.011)
        hide(o, f0 - 1)
        for f in range(f0, f0 + 20):
            dt = (f - f0) / fps
            p = V(at) + v * dt + V((0, 0, -4.9 * dt * dt))
            key_obj(o, f, loc=tuple(p), scale=(rr,) * 3 if p.z > 0.01 else (0, 0, 0))
        hide(o, f0 + 20)


def drips(cat, t0, t1, fps, rng):
    """Water dripping off the soaked cat."""
    t = t0
    while t < t1:
        o = T.ellipsoid("Drip", (1, 1, 1), drop_mat(), outline=False)
        f0 = F(t, fps)
        hide(o, f0 - 1)
        src = cat_pos(t) + V((rng.uniform(-0.1, 0.35), rng.uniform(-0.08, 0.08),
                              rng.uniform(0.2, 0.42)))
        for f in range(f0, f0 + 14):
            dt = (f - f0) / fps
            p = src + V((0, 0, -4.9 * dt * dt))
            key_obj(o, f, loc=tuple(p), scale=(0.007, 0.007, 0.011) if p.z > 0.005 else (0, 0, 0))
        hide(o, f0 + 14)
        t += rng.uniform(0.12, 0.3)


# ------------------------------------------------------------------- camera

def shoot(scene, fps, cam, R):
    def still(loc, aim):
        return lambda t: (loc, aim)

    def push(a0, a1, b0, b1, ts, te):
        return lambda t: (tuple(V(a0).lerp(V(a1), sm((t - ts) / (te - ts)))),
                          tuple(V(b0).lerp(V(b1), sm((t - ts) / (te - ts)))))

    def follow(loc, lead=(0, 0, 0)):
        def fn(t):
            f = max(1, min(scene.frame_end, F(t, fps)))
            return loc, tuple(R["big_bubble"][f] + V(lead))
        return fn

    table = ((0.42, -0.95, 0.62), (0.3, 0.25, 0.45))
    shots = [
        (0.0, push((0.1, -2.4, 0.95), (-0.75, -1.25, 0.8), (-0.5, 0.7, 0.6),
                   (-1.25, 1.0, 0.68), 0, 2.8), 30),
        (T_TRY1, still((0.25, -1.9, 0.8), (-0.05, 0.55, 0.42)), 26),
        (4.4, still(*table), 30),
        (6.85, still((0.1, -1.7, 0.75), (-0.35, 0.3, 0.45)), 26),
        (8.95, still((0.35, -1.1, 0.68), (0.2, 0.25, 0.5)), 28),
        (T_WRAP + 0.4, push((0.35, -1.1, 0.68), (0.2, -1.35, 0.85), (0.2, 0.25, 0.5),
                             (0.05, 0.2, 1.15), T_WRAP + 0.4, 13.0), 28),
        (T_TRY3 - 0.2, still(*table), 30),
        (16.1, still((0.42, -0.5, 0.62), (0.38, 0.25, 0.55)), 38),
        (T_SNEEZE + 0.35, still((0.2, -1.35, 0.7), (0.05, 0.25, 0.45)), 28),
        (T_SULK, still((-0.05, -0.85, 0.42), (-0.15, 0.25, 0.38)), 32),
        (21.3, still((0.1, -1.6, 0.32), (-0.05, 0.2, 0.38)), 26),
        (23.6, still((0.55, -0.32, 0.46), (0.55, 0.25, 0.44)), 40),
        (24.5, still((0.15, -2.5, 0.95), (0.05, 0.3, 0.75)), 24),
        (T_RISE[0], follow((0.35, -2.4, 1.25), (0, 0, -0.1)), 26),
        (T_WAVE, still((0.52, -0.3, 0.46), (0.55, 0.25, 0.43)), 40),
        (T_WAVE + 0.7, still((0.55, -1.7, 1.25), (1.15, 1.4, 1.55)), 26),
    ]
    cam.rotation_mode = "XYZ"
    events = [(T_POP1, 0.006), (T_SNEEZE, 0.02), (T_CATCH, 0.015)]
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        t0, fn, lens = [s for s in shots if s[0] <= t + 1e-6][-1]
        loc, aim_ = fn(t)
        if scene.render.resolution_x > scene.render.resolution_y:
            lens *= W.LANDSCAPE_ZOOM
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        dx, dz = W.shake(t, events)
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


def build(scene, fmt, **_):
    rng = random.Random(77)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    _mats.clear()
    L._bubble_mats.clear()
    site = L.room_set(scene, rng)

    cat = L.cat()
    fish = L.goldfish()
    nose = T.pivot("NoseSpot", cat["head"], loc=(0.14, 0, -0.012))
    lips = T.pivot("LipSpot", fish["body"], loc=(0.055, 0, -0.006))
    centre = T.pivot("CatCentre", cat["body"], loc=(0.19, 0, -0.02))
    for f in frames:
        t = (f - 1) / fps
        pose_cat(cat, f, t)
        pose_fish(fish, f, t)

    big = L.bubble("GiantBubble", 1.0)
    for f in frames:
        t = (f - 1) / fps
        r = big_r(t)
        if t >= T_POP:
            key_obj(big, f, loc=tuple(big_centre(T_POP)), scale=(0, 0, 0))
        else:
            sx, sy, sz = big_scale(t)
            key_obj(big, f, loc=tuple(big_centre(t)), scale=(r * sx, r * sy, r * sz))

    R = record(scene, frames, {
        "root": (cat["root"], (0, 0, 0)),
        "fish": (fish["root"], (0, 0, 0)),
        "nose": (nose, (0, 0, 0)),
        "lips": (lips, (0, 0, 0)),
        "paw": (cat["paws"][1], (0, 0, 0)),
        **{"paw%d" % k: (cat["paws"][k], (0, 0, 0)) for k in range(4)},
        "cat_centre": (centre, (0, 0, 0)),
    })
    n = frames[-1] + 2
    R["big_bubble"] = [big_centre(min((max(f, 1) - 1) / fps, T_POP)) for f in range(n)]
    R["big_bubble_r"] = [0.0 if (max(f, 1) - 1) / fps >= T_POP else big_r((max(f, 1) - 1) / fps)
                         for f in range(n)]

    # try 1: a bubble from Bloop's lips onto the paw tip; pop
    fa = F(5.1, fps)
    pa, pb = R["lips"][fa], R["paw"][F(T_POP1, fps)]
    small_bubble("PawBubble", lambda u: pa.lerp(pb + V((0.0, 0, -0.01)), sm(u)),
                 5.1, T_POP1, lambda u: 0.008 + 0.03 * sm(u), fps, pop=True, rng=rng)
    droplets(5.62, R["paw"][F(5.62, fps)], 8, rng, fps)                 # paw yanked out
    for k in range(4):                                                    # shaking it off
        droplets(5.8 + 0.2 * k, R["paw"][F(5.8 + 0.2 * k, fps)], 4, rng, fps,
                 speed=(0.6, 1.4), up=(0.2, 0.8))
    giggle_bubbles(R, 5.95, 7.5, rng, fps)

    # try 2: the feather toy
    feather_toy(scene, fps, cat, R, rng)
    giggle_bubbles(R, 11.45, 13.3, rng, fps)

    # try 3: a bubble up his nose; ah... CHOO
    fa = F(15.95, fps)
    na = R["lips"][fa]
    small_bubble("NoseBubble", lambda u: na.lerp(R["nose"][F(T_NOSE, fps)], sm(u)),
                 15.95, T_NOSE, lambda u: 0.01 + 0.012 * sm(u), fps)
    shrink = L.bubble("NoseBubbleIn", 1.0)
    f0, f1 = F(T_NOSE, fps), F(T_NOSE + 0.25, fps)
    hide(shrink, f0 - 1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(f1 - f0, 1)
        key_obj(shrink, f, loc=tuple(R["nose"][f]), scale=((0.022) * (1 - u),) * 3)
    hide(shrink, f1 + 1)
    sneeze_spray(T_SNEEZE, R["nose"][F(T_SNEEZE, fps)], fps, rng)
    drips(cat, T_SNEEZE + 0.2, 19.8, fps, rng)
    for k in range(3):
        droplets(18.35 + 0.22 * k, R["cat_centre"][F(18.35 + 0.22 * k, fps)], 8, rng, fps,
                 speed=(0.8, 1.6), up=(0.3, 1.0))
    giggle_bubbles(R, 17.45, 19.4, rng, fps)
    giggle_bubbles(R, 26.0, 27.8, rng, fps)
    # the last pop outside the window
    droplets(T_POP, big_centre(T_POP), 18, rng, fps, speed=(0.5, 1.2), up=(0.2, 1.0),
             r=(0.01, 0.02))

    cam = W.camera(scene, (0.15, -2.5, 0.95), (-0.45, 0.7, 0.62), lens=28)
    shoot(scene, fps, cam, R)
    scene.frame_set(1)
    return dict(cat=cat, fish=fish, site=site, R=R)
