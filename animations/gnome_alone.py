"""Wondoodle: "Gnome Alone".

In a sunny vegetable garden, Grumble the gnome polishes his prize tomato.
Dig the mole pops up beside it.  Whack-a-mole follows: Dig pops out of
hole after hole and Grumble's tiny shovel always arrives a moment late,
until he conks his own hat over his eyes.  Grumble waits over one hole...
and the tomato sinks into the ground behind him.  He digs himself in up
to the chin, then a tomato vine shoots out of Dig's hole across the
garden, Dig lounging on top with the prize.  Dig tosses him a cherry
tomato.  It lands on his hat.  Grumble stares at us.

No dialogue.  Painterly look shared with the other Wondoodle shorts.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Euler, Vector

from animations import waterhole_ep1 as W
from bvid import garden as G
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau
V = Vector

# ------------------------------------------------------------------ beats
T_POP1 = 3.6            # Dig's first appearance beside the tomato
T_HEAR = 5.35           # Grumble hears him and whirls round
T_WHACK = (7.0, 16.0)
T_SEARCH = 13.1         # he turns away to look for Dig...
T_TAP = 13.85           # ...who taps him on the shoulder
T_SELF_BONK = 14.2
T_RASP = 15.0
T_HAT_UP = 15.5
T_WAIT = (16.0, 20.0)
T_SWEAT = 18.0
T_WOBBLE = (18.6, 19.7)
T_SINK = 20.3
T_TURN = (20.95, 21.6)
T_NOTICE = 21.6
T_DIG = (24.0, 30.0)
T_HEAD_OUT = 29.5
T_SPROUT = 30.4
T_TOSS = 33.0
T_LAND_HAT = 34.0
T_STARE = 34.4

# ------------------------------------------------------------------ places
G0 = (0.95, 0.55)           # Grumble polishing, the tomato in front of him
REACH = 0.44                # shovel tip ahead of his root at a strike
DOWN_Z = -0.6               # Dig hidden underground
RISE, FALL = 0.3, 0.25      # how long Dig takes to pop up / duck
STRIKE_LAG = 0.22           # the shovel lands just after Dig has gone
SINK_HOLE = G.STAKE         # where the tomato is pulled under
PLANT = 5                   # hole index of the vine's hole
SINK = 6                    # hole index of the tomato's hole
WAIT_HOLE = 1               # the hole he waits over

# (up, down, hole): Dig's pops, faster and faster
POPS = [
    (T_POP1, 5.7, 0),
    (6.9, 7.6, 1), (8.0, 8.62, 4), (9.0, 9.55, 3), (9.95, 10.45, 2),
    (10.85, 11.3, 0), (11.7, 12.1, 1), (12.45, 12.82, 3),
    (13.5, 14.0, 3),            # behind him: the shoulder tap
    (14.85, 15.7, 1),           # the raspberry
]
WHACKS = range(1, 8)            # the pops he swings at


def F(t, fps):
    return 1 + round(t * fps)


def hole_xy(i):
    if i == PLANT:
        return G.PLANT_HOLE
    if i == SINK:
        return SINK_HOLE
    return G.HOLES[i]


def unwrap(prev, a):
    while a - prev > math.pi:
        a -= TAU
    while a - prev < -math.pi:
        a += TAU
    return a


# ------------------------------------------------------------ the gnome's path

def _plan():
    """Grumble's positions, facings and swing times through the whack-a-mole."""
    pos = [(0.0, G0)]
    yaw = [(0.0, math.atan2(G.STAKE[1] - G0[1], G.STAKE[0] - G0[0]))]
    first = POPS[0]
    hx, hy = hole_xy(first[2])
    yaw += [(T_HEAR, yaw[-1][1]),
            (T_HEAR + 0.4, unwrap(yaw[-1][1], math.atan2(hy - G0[1], hx - G0[0])))]
    strikes = []
    here = V(G0)
    for k in WHACKS:
        up, down, hi = POPS[k]
        h = V(hole_xy(hi))
        d = (h - here).normalized()
        stand = h - d * REACH
        strike = down + STRIKE_LAG
        leave = max(pos[-1][0] + 0.05, (strikes[-1] + 0.12) if strikes else up - 0.25)
        arrive = strike - 0.28
        a = unwrap(yaw[-1][1], math.atan2(d.y, d.x))
        pos += [(leave, tuple(here)), (arrive, tuple(stand))]
        yaw += [(leave, yaw[-1][1]), (leave + 0.18, a)]
        strikes.append(strike)
        here = stand
    # turn round to search (towards us), so the hole is behind him for the tap
    face = yaw[-1][1]
    yaw += [(T_SEARCH, face), (T_SEARCH + 0.35, unwrap(face, -math.pi / 2))]
    # off to wait over the front hole, his back to the tomato
    h = V(hole_xy(WAIT_HOLE))
    d = (h - V(G.STAKE)).normalized()
    wait_at = h - d * REACH
    a = unwrap(yaw[-1][1], math.atan2(d.y, d.x))
    pos += [(15.9, tuple(here)), (16.5, tuple(wait_at))]
    yaw += [(15.9, yaw[-1][1]), (16.2, a)]
    # slowly turn to the empty stake
    sx, sy = SINK_HOLE
    a2 = unwrap(a, math.atan2(sy - wait_at.y, sx - wait_at.x))
    yaw += [(T_TURN[0], a), (T_TURN[1], a2)]
    # rush to the stake and dig; end facing us
    pos += [(23.85, tuple(wait_at)), (24.3, (sx, sy))]
    yaw += [(23.85, a2), (24.3, unwrap(a2, -math.pi / 2))]
    return pos, yaw, strikes, tuple(wait_at)


PATH, YAW, STRIKES, WAIT_AT = _plan()


def gnome_xy(t):
    return seq(t, PATH)


def gnome_yaw(t):
    return seq(t, YAW)


def gnome_z(t):
    return seq(t, [(24.45, 0.0), (T_HEAD_OUT - 0.15, -0.62), (T_HEAD_OUT + 0.25, -0.36)])


def speed(t):
    a, b = V(gnome_xy(t - 0.02)), V(gnome_xy(t + 0.02))
    return (b - a).length / 0.04


# ------------------------------------------------------------ arm angles

REST = -1.0         # shovel held ready
OVERHEAD = -2.9
STRIKE = -0.75


def swing_arm(t):
    """Right arm swing angle (about local Y; negative raises it forward)."""
    a = REST
    for s in STRIKES:
        if s - 0.4 <= t <= s + 0.45:
            if t < s - 0.12:
                a = seq(t, [(s - 0.4, REST), (s - 0.14, OVERHEAD)])
            elif t < s:
                a = lin(t, [(s - 0.12, OVERHEAD), (s, STRIKE)])
            else:
                a = seq(t, [(s + 0.12, STRIKE), (s + 0.45, REST)])
    # whirl round, wind up, and the shovel comes down on his own hat
    if T_TAP <= t <= T_HAT_UP + 0.5:
        a = seq(t, [(T_TAP + 0.05, REST), (T_SELF_BONK - 0.1, OVERHEAD + 0.1),
                    (T_SELF_BONK, -2.6), (T_SELF_BONK + 0.5, -2.6),
                    (T_SELF_BONK + 0.9, REST)])
    # waiting: shovel raised, trembling a little
    a = seq(t, [(16.3, a), (16.6, OVERHEAD)]) if 16.3 <= t < T_NOTICE else a
    if 16.6 <= t < T_NOTICE:
        a = OVERHEAD + 0.03 * math.sin(TAU * 7 * t)
    if T_NOTICE <= t < 24.4:
        a = seq(t, [(T_NOTICE, OVERHEAD), (T_NOTICE + 0.8, -0.3), (23.9, -0.3),
                    (24.4, -1.2)])
    if 24.4 <= t < T_HEAD_OUT:
        a = -1.2 + 0.75 * math.sin(TAU * 3.4 * (t - 24.4))
    if t >= T_HEAD_OUT:
        a = seq(t, [(T_HEAD_OUT, -1.2), (T_HEAD_OUT + 0.4, -0.2)])
    return a


def shovel_twist(t):
    """The shovel turns in his grip so the blade lands on his hat."""
    return seq(t, [(T_SELF_BONK - 0.1, 0.0), (T_SELF_BONK, -0.76),
                   (T_SELF_BONK + 0.6, -0.76), (T_SELF_BONK + 0.95, 0.0)])


def left_arm(t):
    """(splay, swing) of the free arm."""
    polish = during(t, 0.4, T_HEAR - 0.1, 0.3)
    swing = -0.15 + polish * (-1.15 + 0.22 * math.sin(TAU * 2.2 * t))
    splay = -0.25 + polish * 0.25 * math.cos(TAU * 2.2 * t)
    # hand pushes the hat back up
    hat = during(t, T_HAT_UP - 0.25, T_HAT_UP + 0.25, 0.15)
    swing += hat * -2.4
    # flailing dig
    dig = during(t, 24.4, T_HEAD_OUT, 0.2)
    swing += dig * (-0.9 + 0.75 * math.sin(TAU * 3.4 * (t - 24.4) + math.pi))
    # arms flung up at the empty stake
    shock = during(t, T_NOTICE, 23.6, 0.25)
    swing += shock * -1.2
    return splay, swing


GRUMBLE_BLINKS = [1.9, 6.4, 9.8, 16.8, 19.1, 22.8, 31.0, 33.2]


def hat_knock(t):
    return seq(t, [(T_SELF_BONK - 0.02, 0.0), (T_SELF_BONK + 0.06, 1.0),
                   (T_HAT_UP, 1.0), (T_HAT_UP + 0.25, 0.0)])


def pose_gnome(g, f, t):
    x, y = gnome_xy(t)
    yaw = gnome_yaw(t)
    sp = speed(t)
    phase = TAU * 3.2 * t
    bob = min(sp, 2.5) * 0.012 * abs(math.sin(phase))
    jolt = 0.04 * sm((t - T_TAP) / 0.06) * sm((T_TAP + 0.3 - t) / 0.2)
    key_obj(g["root"], f, loc=(x, y, gnome_z(t)), rot=(0, 0, yaw))
    lean = (min(sp, 3.0) * 0.06
            + 0.18 * during(t, T_HEAR + 0.4, 6.8, 0.3)          # glare at the hole
            + 0.12 * during(t, 16.6, T_SINK, 0.3)               # coiled, waiting
            + 0.35 * during(t, 24.4, T_HEAD_OUT, 0.2) * (0.6 + 0.4 * math.sin(TAU * 3.4 * t))
            - 0.15 * during(t, T_NOTICE, 23.5, 0.2))
    for s in STRIKES:
        lean += 0.22 * sm(1 - abs(t - s) / 0.25)
    key_obj(g["body"], f, loc=(0, 0, 0.06 + bob + jolt), rot=(0, lean, 0))

    # head: look at what matters
    look = 0.0
    if t < T_HEAR:
        look = 0.12 * math.sin(TAU * 0.5 * t)
    look += 0.5 * during(t, 15.0, T_HAT_UP + 0.6, 0.2) * math.sin(TAU * 1.5 * t)
    look += -0.45 * during(t, 16.9, 17.6, 0.2) + 0.45 * during(t, 17.9, 18.6, 0.2)
    look += 1.2 * during(t, T_STARE, 36.0, 0.25) * 0.0
    tilt = -0.15 * during(t, 0.4, T_HEAR - 0.1, 0.3) + 0.12 * during(t, T_NOTICE, 23.3, 0.2)
    key_obj(g["head"], f, rot=(tilt * 0.6, 0.1 * during(t, 16.6, T_SINK, 0.3), look))

    jaw = 0.45 * during(t, T_NOTICE + 0.05, 23.2, 0.3)
    jaw += 0.2 * during(t, 24.4, T_HEAD_OUT, 0.2) * abs(math.sin(TAU * 2 * t))
    key_obj(g["jaw"], f, rot=(0, jaw, 0))

    # eyes: content, glare, shock, deadpan
    b = blink(t, GRUMBLE_BLINKS)
    content = 1 - 0.4 * during(t, 0.4, T_HEAR - 0.1, 0.3)
    wide = 1 + 0.45 * during(t, T_NOTICE, 23.3, 0.2) + 0.3 * during(t, T_TAP, T_TAP + 0.4, 0.12)
    dead = 1 - 0.45 * during(t, T_STARE, 36.5, 0.3)
    for e in g["eyes"]:
        key_obj(e, f, scale=(wide, wide, wide * b * content * dead))
    angry = 0.45 * max(during(t, T_HEAR + 0.4, 15.0, 0.3), during(t, 16.0, T_SINK, 0.3))
    raise_ = 0.02 * during(t, T_NOTICE, 23.3, 0.2) + 0.012 * during(t, T_TAP, T_TAP + 0.4, 0.08)
    for br, s in zip(g["brows"], (-1, 1)):
        key_obj(br, f, loc=(0.1, 0.05 * s, 0.075 + raise_ - 0.01 * angry),
                rot=(angry * s, 0, 0))

    # hat: knocked down over his eyes, bounced by the cherry
    k = hat_knock(t)
    squash = 1 - 0.06 * sm(1 - abs(t - T_LAND_HAT - 0.05) / 0.15)
    key_obj(g["hat"], f, loc=(-0.01 + 0.03 * k, 0, 0.06 - 0.1 * k),
            rot=(0, -0.18 + 0.5 * k, 0), scale=(1, 1, (1 - 0.15 * k) * squash))

    # arms
    key_obj(g["arms"][1], f, rot=(0.25, swing_arm(t), 0))
    splay, sw = left_arm(t)
    key_obj(g["arms"][0], f, rot=(splay, sw, 0))
    key_obj(g["shovel"], f, rot=(0, 1.4 + shovel_twist(t), 0))

    # feet: little steps while moving
    step = min(sp, 2.5) / 2.5
    for i, ft in enumerate(g["feet"]):
        s = (-1, 1)[i]
        dx = 0.06 * step * math.sin(phase + i * math.pi)
        dz = 0.03 * step * max(0.0, math.sin(phase + i * math.pi))
        key_obj(ft, f, loc=(0.02 + dx, 0.07 * s, dz))


# ------------------------------------------------------------------ the mole

def active_pop(t):
    for k, (up, down, hi) in enumerate(POPS):
        if up - 0.02 <= t <= down + FALL + 0.02:
            return k
    return None


def mole_z(t):
    k = active_pop(t)
    if k is None:
        return DOWN_Z
    up, down, _ = POPS[k]
    return lin(t, [(up, DOWN_Z), (up + RISE * 0.8, 0.04), (up + RISE, 0.0),
                   (down, 0.0), (down + FALL, DOWN_Z)])


def mole_face(t, k):
    """Dig looks at Grumble (or at us for the raspberry)."""
    up, down, hi = POPS[k]
    hx, hy = hole_xy(hi)
    if k == len(POPS) - 1:
        return -math.pi / 2
    if k == 0:
        return -1.9
    gx, gy = gnome_xy(up)
    return math.atan2(gy - hy, gx - hx)


VINE_GROW = [(T_SPROUT, 0.0), (T_SPROUT + 0.8, 1.1), (T_SPROUT + 1.05, 0.97),
             (T_SPROUT + 1.25, 1.0)]
VINE_TOP = 1.24
LOUNGE_YAW = -1.0            # lying back on the vine, facing us


def vine_scale(t):
    return seq(t, VINE_GROW) if t >= T_SPROUT else 0.0


def mole_place(t):
    """(x, y, z, yaw, hole index or -1)."""
    if t >= T_SPROUT - 0.3:
        px, py = G.PLANT_HOLE
        z = max(lin(t, [(T_SPROUT - 0.3, DOWN_Z), (T_SPROUT, -0.2)]),
                VINE_TOP * vine_scale(t) - 0.2 if t >= T_SPROUT else DOWN_Z)
        return px, py, z, LOUNGE_YAW, PLANT
    k = active_pop(t)
    if k is None:
        return 0.0, 0.0, DOWN_Z, 0.0, -1
    hx, hy = hole_xy(POPS[k][2])
    return hx, hy, mole_z(t), mole_face(t, k), POPS[k][2]


DIG_BLINKS = [4.2, 7.3, 10.2, 13.7, 31.6, 33.8, 35.4]


def pose_mole(m, f, t):
    x, y, z, yaw, idx = mole_place(t)
    key_obj(m["root"], f, loc=(x, y, z), rot=(0, 0, yaw))
    k = active_pop(t)
    lounging = t >= T_SPROUT
    # body: lean in for the sniff and the tap, lie back on the vine
    lean = 0.0
    if k == 0:
        lean = 0.25 * during(t, 4.0, 5.3, 0.25)
    if k == 8:
        lean = 0.5 * during(t, T_TAP - 0.25, T_TAP + 0.1, 0.12)
    lean -= 0.55 * sm((t - T_SPROUT - 0.6) / 0.6) if lounging else 0.0
    key_obj(m["body"], f, rot=(0, lean, 0))
    # head: sniff up at the tomato, shake for the raspberry, munch
    pitch = -0.25 * during(t, 4.0, 4.9, 0.2) if k == 0 else 0.0
    shake = 0.18 * math.sin(TAU * 7 * t) * during(t, T_RASP, T_RASP + 0.6, 0.1)
    if lounging:
        pitch = 0.35 * sm((t - T_SPROUT - 0.6) / 0.6)
    turn = -0.9 * during(t, 3.95, 5.35, 0.25) if k == 0 else 0.0
    key_obj(m["head"], f, rot=(shake * 0.5, pitch, shake + turn))
    wig = 1 + 0.18 * math.sin(TAU * 9 * t) * (during(t, 4.0, 5.0, 0.1) if k == 0 else 0)
    key_obj(m["nose"], f, scale=(wig, wig, wig))
    # mouth: lick, raspberry, munch
    lick = during(t, 5.0, 5.5, 0.12) if k == 0 else 0.0
    rasp = during(t, T_RASP, T_RASP + 0.6, 0.08) if k == 9 else 0.0
    munch = abs(math.sin(TAU * 2.2 * t)) * during(t, T_SPROUT + 1.0, T_TOSS - 0.4, 0.2)
    munch += abs(math.sin(TAU * 2.2 * t)) * during(t, T_TOSS + 0.6, 36.5, 0.2)
    open_ = 1 + 0.8 * max(lick, rasp, munch)
    key_obj(m["mouth"], f, scale=(1, 1 + 0.2 * rasp, open_))
    tongue = 1 + 1.6 * max(lick, rasp)
    key_obj(m["tongue"], f, loc=(0.02 * max(lick, rasp), 0, -0.008), scale=(tongue, 1, 1))
    # paws: up beside the face; reach for the tap; hug/toss on the vine
    for i, p in enumerate(m["paws"]):
        s = (-1, 1)[i]
        reach = 0.14 * during(t, T_TAP - 0.2, T_TAP + 0.1, 0.1) if (k == 8 and i == 1) else 0.0
        toss = 0.0
        if lounging and i == 1:
            toss = during(t, T_TOSS - 0.5, T_TOSS + 0.1, 0.2)
        key_obj(p, f, loc=(0.06 + reach + 0.05 * toss, 0.12 * s, 0.24 + 0.12 * toss),
                rot=(0, -0.8 * toss, 0))
    b = blink(t, DIG_BLINKS)
    half = 1 - 0.35 * during(t, T_SPROUT + 1.0, 36.5, 0.3)     # smug
    for e in m["eyes"]:
        key_obj(e, f, scale=(1, 1, b * half))
    return idx


# ------------------------------------------------------------------ props

def hole_scale(t, t_open):
    return seq(t, [(t_open - 0.01, 0.0), (t_open + 0.12, 1.15), (t_open + 0.25, 1.0)])


def hole_opens():
    opens = {}
    for up, down, hi in POPS:
        opens.setdefault(hi, up - 0.12)
    opens[SINK] = T_SINK + 0.05
    opens[PLANT] = T_SPROUT - 0.35
    return opens


def key_holes(scene, fps):
    holes = {}
    for i, t0 in hole_opens().items():
        h = G.hole(f"Hole{i}", hole_xy(i))
        for f in range(max(1, F(t0, fps) - 2), F(t0 + 0.3, fps) + 1):
            s = hole_scale((f - 1) / fps, t0)
            key_obj(h, f, scale=(s, s, s))
        key_obj(h, 1, scale=(0, 0, 0)) if F(t0, fps) > 3 else None
        holes[i] = h
    return holes


TOMATO_HOME = V((G.STAKE[0], G.STAKE[1], G.TOMATO_Z))
ON_VINE = V((-0.2, -0.1, 0.08))


def key_tomato(tom, fps, R, scene):
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        rot = (0.0, 0.0, 0.3)
        sc = (1, 1, 1)
        if t < T_SINK:
            p = TOMATO_HOME.copy()
            polish = during(t, 0.4, T_HEAR - 0.1, 0.3)
            wob = 0.1 * math.sin(TAU * 4 * t) * during(t, *T_WOBBLE, 0.2)
            rot = (wob + 0.03 * polish * math.sin(TAU * 2.2 * t), 0.0, 0.3)
            p.z += 0.01 * polish * math.sin(TAU * 4.4 * t)
        elif t < T_SPROUT:
            p = TOMATO_HOME + V((0, 0, seq(t, [(T_SINK, 0.0), (T_SINK + 0.07, -0.04),
                                                (T_SINK + 0.45, -1.15)])))
            sq = seq(t, [(T_SINK, 1.0), (T_SINK + 0.07, 0.85), (T_SINK + 0.3, 1.0)])
            sc = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        else:
            s = vine_scale(t)
            top = R["vine_top"][f]
            p = top + ON_VINE * s
            p.z -= 0.22 * (1 - s)          # still coming out of the hole
        key_obj(tom, f, loc=tuple(p), rot=rot, scale=sc)


def key_cherry(ch, fps, R, scene):
    f_land = F(T_LAND_HAT, fps)
    land = R["hat_tip"][f_land] + V((0, 0, 0.055))
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        if t < T_TOSS - 0.55:
            key_obj(ch, f, loc=tuple(R["mole_paw"][f]), rot=(0, 0, 0), scale=(0, 0, 0))
            continue
        if t < T_TOSS:
            s = sm((t - T_TOSS + 0.55) / 0.2)
            key_obj(ch, f, loc=tuple(R["mole_paw"][f] + V((0, 0, 0.05))),
                    rot=(0, 0, 0), scale=(s, s, s))
            continue
        if t < T_LAND_HAT:
            u = (t - T_TOSS) / (T_LAND_HAT - T_TOSS)
            p0 = R["mole_paw"][F(T_TOSS, fps)] + V((0, 0, 0.05))
            p = p0.lerp(land, u) + V((0, 0, 1.1 * 4 * u * (1 - u)))
            key_obj(ch, f, loc=tuple(p), rot=(TAU * 1.6 * u, 0, 0), scale=(1, 1, 1))
            continue
        bounce = 0.05 * math.exp(-(t - T_LAND_HAT) / 0.12) * abs(math.sin(TAU * 3 * (t - T_LAND_HAT)))
        sq = 1 - 0.25 * math.exp(-(t - T_LAND_HAT) / 0.08)
        p = R["hat_tip"][f] + V((0, 0, 0.055 * sq + bounce))
        key_obj(ch, f, loc=tuple(p), rot=(TAU * 1.6, 0, 0),
                scale=(1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))


def key_vine(v, fps, scene):
    px, py = G.PLANT_HOLE
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        s = vine_scale(t)
        sway = 0.04 * math.sin(TAU * 0.6 * t) * s
        key_obj(v["root"], f, loc=(px, py, 0.0), rot=(sway, 0, 0.4), scale=(s, s, s))


# ------------------------------------------------------------------ effects

_mats = {}


def _mat(name, col):
    if name not in _mats:
        _mats[name] = T.toon(name, col, rough=1.0, sheen=0.0, fuzz=0.3)
    return _mats[name]


def _clod(scene, fps, p0, v, t0):
    mat = _mat("Clod", (0.38, 0.24, 0.14))
    o = T._object("Clod", T.ellipsoid_bm(1, 0.85, 0.75, segs=8, rings=5), mat,
                  outline=False)
    o["r"] = 0.025 + 0.02 * random.random()
    W.fly(o, fps, t0, p0, v, 9.8, lambda p, dt: dt > 0.1 and p[2] < 0.01, scene)


def dirt_burst(scene, fps, rng, xy, t0, count=9, power=1.0):
    for i in range(count):
        a = TAU * i / count + rng.uniform(-0.3, 0.3)
        r = G.HOLE_R * 0.8
        p0 = (xy[0] + r * math.cos(a), xy[1] + r * math.sin(a), 0.05)
        sp = rng.uniform(0.6, 1.3) * power
        v = (math.cos(a) * sp, math.sin(a) * sp, rng.uniform(1.6, 2.6) * power)
        _clod(scene, fps, p0, v, t0 + rng.uniform(0, 0.06))


def dig_fountain(scene, fps, rng):
    sx, sy = SINK_HOLE
    t = 24.5
    while t < T_HEAD_OUT - 0.1:
        a = rng.uniform(-math.pi, math.pi)
        p0 = (sx + 0.1 * math.cos(a), sy + 0.1 * math.sin(a), 0.05)
        sp = rng.uniform(0.8, 1.6)
        v = (math.cos(a) * sp, math.sin(a) * sp, rng.uniform(2.2, 3.4))
        _clod(scene, fps, p0, v, t)
        t += 0.07


def dust_puff(scene, fps, center, t0, count=7, spread=0.35, size=0.09):
    mat = _mat("Dust", (0.62, 0.48, 0.34))
    for i in range(count):
        a = TAU * i / count
        o = T._object("Dust", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        f0, f1 = F(t0, fps), F(t0 + 0.6, fps)
        key_obj(o, f0 - 1, loc=(center.x, center.y, 0.04), scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            rad = 0.06 + spread * (1 - (1 - u) ** 3)
            sc = size * math.sin(math.pi * min(u * 1.3, 1)) + 0.005
            key_obj(o, f, loc=(center.x + math.cos(a) * rad, center.y + math.sin(a) * rad,
                               0.05 + 0.12 * u), scale=(sc, sc, sc * 0.8))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def _star_mesh(name, mat, r=0.045):
    verts = [(0, 0, 0)]
    for k in range(10):
        a = TAU * k / 10 + math.pi / 2
        rr = r if k % 2 == 0 else r * 0.45
        verts.append((rr * math.cos(a), 0.0, rr * math.sin(a)))
    faces = [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)]
    return T.mesh_object(name, verts, faces, mat, smooth=False)


def dizzy_stars(scene, fps, R):
    mat = T.flat("Star", (1.0, 0.86, 0.25), 2.0)
    t0, t1 = T_SELF_BONK + 0.05, T_HAT_UP + 0.1
    for i in range(3):
        o = _star_mesh("Star", mat)
        f0, f1 = F(t0, fps), F(t1, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            t = (f - 1) / fps
            c = R["hat_base"][f]
            a = TAU * (1.4 * (t - t0) + i / 3)
            s = sm((t - t0) / 0.15) * sm((t1 - t) / 0.15)
            key_obj(o, f, loc=(c.x + 0.2 * math.cos(a), c.y + 0.2 * math.sin(a),
                               c.z + 0.05 + 0.02 * math.sin(3 * a)),
                    rot=(0, 0, a), scale=(s, s, s))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def sweat_drop(scene, fps, R):
    m = T.glossy("Sweat", (0.55, 0.8, 1.0), rough=0.05, coat=0.0)
    o = T.ellipsoid("Sweat", (0.014, 0.014, 0.022), m, outline=False)
    f0, f1 = F(T_SWEAT, fps), F(T_SWEAT + 0.9, fps)
    key_obj(o, f0 - 1, scale=(0, 0, 0))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(f1 - f0, 1)
        p = R["brow"][f] + V((0, 0, -0.09 * sm(u)))
        s = sm(u / 0.2) * sm((1 - u) / 0.15)
        key_obj(o, f, loc=tuple(p), scale=(s, s, s))
    key_obj(o, f1 + 1, scale=(0, 0, 0))


# ================================================================== camera

def shoot(scene, fps, cam, R):
    def at(key, t):
        return R[key][min(F(t, fps), scene.frame_end)]

    head_end = at("gnome_head", 35.0)
    wx, wy = WAIT_AT
    shots = [
        # wide: the garden, Grumble polishing his prize
        (0.0, lambda t: ((0.75, -3.2 + 0.12 * t, 0.75), (0.75, 0.4, 0.42))),
        # medium: Dig pops up beside the tomato
        (3.3, lambda t: ((1.0, -2.35, 0.72), (0.95, 0.15, 0.36))),
        # wide: whack-a-mole
        (6.7, lambda t: ((0.25, -3.05, 1.4), (0.2, 0.2, 0.2))),
        # medium: the tap, the conk, the raspberry
        (13.3, lambda t: ((0.0, -2.15, 0.75), (-0.05, 0.15, 0.36))),
        # side-on: Dig taps him from behind; the shovel conks his own hat
        (13.45, lambda t: ((-2.0, -0.45, 0.62), (0.0, 0.62, 0.4))),
        # back to the front for the raspberry
        (14.75, lambda t: ((0.0, -2.15, 0.75), (-0.05, 0.15, 0.36))),
        # two-shot: waiting over the hole, the tomato behind him
        (15.9, lambda t: ((wx + 0.8, wy - 2.0 + 0.05 * (t - 15.9), 0.75),
                          (wx + 0.2, wy + 0.3, 0.4))),
        # reverse close-up: his face as he finds the stake empty
        (T_NOTICE - 0.15, lambda t: ((G.STAKE[0] + 0.18, G.STAKE[1] + 0.12, 0.62), (wx, wy, 0.48))),
        # wide: digging
        (23.8, lambda t: ((0.95, -2.7, 1.05), (0.6, 0.3, 0.25))),
        # close: the vine shoots up with Dig and the tomato on top
        (T_SPROUT - 0.35, lambda t: ((-1.75, -1.05, 1.35), (-2.12, 1.1, 1.08))),
        # close: the cherry drops onto his hat; deadpan
        (T_TOSS + 0.5, lambda t: (tuple(head_end + V((0.35, -1.25 + 0.05 * (t - T_STARE), 0.05))),
                                   tuple(head_end + V((0, 0, 0.12))))),
    ]
    events = [(T_SELF_BONK, 0.02), (T_SINK, 0.05), (T_SPROUT + 0.1, 0.03),
              (T_LAND_HAT, 0.008)]
    cam.rotation_mode = "XYZ"
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        fn = [s for s in shots if s[0] <= t + 1e-6][-1][1]
        loc, aim = fn(t)
        dx, dz = W.shake(t, events)
        loc = V(loc) + V((dx, 0, dz))
        rot = (V(aim) - loc + V((dx * 0.5, 0, dz * 0.5))).to_track_quat("-Z", "Y").to_euler()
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
    rng = random.Random(41)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    tt = lambda f: (f - 1) / fps
    _mats.clear()
    G.garden_set(scene, rng)

    gnome = G.gnome()
    mole = G.mole()
    tomato = G.tomato()
    cherry = G.cherry()
    vine = G.vine()
    key_holes(scene, fps)
    gnome_core = T.pivot("GnomeCore", gnome["body"], loc=(0, 0, 0.18))
    hat_base = T.pivot("HatRing", gnome["head"], loc=(0, 0, 0.1))
    brow = T.pivot("SweatSpot", gnome["head"], loc=(0.06, -0.09, 0.07))

    mole_hole = [-1] * (frames[-1] + 2)
    for f in frames:
        t = tt(f)
        pose_gnome(gnome, f, t)
        mole_hole[f] = pose_mole(mole, f, t)
    key_vine(vine, fps, scene)
    mole_hole[0], mole_hole[-1] = mole_hole[1], mole_hole[-2]

    R = record(scene, frames, {
        "hat_tip": (gnome["hat_tip"], (0, 0, 0)),
        "hat_base": (hat_base, (0, 0, 0)),
        "brow": (brow, (0, 0, 0)),
        "gnome_feet": (gnome["root"], (0, 0, 0)),
        "gnome_body": (gnome_core, (0, 0, 0)),
        "gnome_head": (gnome["head"], (0, 0, 0)),
        "shovel_tip": (gnome["shovel_tip"], (0, 0, 0)),
        "mole_head_top": (mole["head_top"], (0, 0, 0)),
        "mole_root": (mole["root"], (0, 0, 0)),
        "mole_paw": (mole["paws"][1], (0.1, 0, 0.04)),
        "vine_top": (vine["top"], (0, 0, 0)),
    })
    R["mole_hole"] = mole_hole

    key_tomato(tomato, fps, R, scene)
    key_cherry(cherry, fps, R, scene)
    R.update(record(scene, frames, {"tomato": (tomato, (0, 0, 0)),
                                    "cherry": (cherry, (0, 0, 0))}))

    for up, down, hi in POPS:
        dirt_burst(scene, fps, rng, hole_xy(hi), up, count=7)
    for s in STRIKES:
        dust_puff(scene, fps, R["shovel_tip"][F(s, fps)], s)
    dirt_burst(scene, fps, rng, SINK_HOLE, T_SINK + 0.05, count=10, power=1.2)
    dirt_burst(scene, fps, rng, G.PLANT_HOLE, T_SPROUT - 0.3, count=12, power=1.3)
    dig_fountain(scene, fps, rng)
    dizzy_stars(scene, fps, R)
    sweat_drop(scene, fps, R)

    cam = W.camera(scene, (0.45, -4.4, 1.25), (0.55, 0.5, 0.45), lens=30)
    shoot(scene, fps, cam, R)
    scene.frame_set(1)
    return dict(gnome=gnome, mole=mole, tomato=tomato, cherry=cherry, vine=vine, R=R)
