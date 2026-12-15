"""Wondoodle: "The Last Fish".

On a frozen shore at golden hour, Pip the penguin finally catches one
tiny fish.  Gulliver the seagull swoops in and grabs the other end; their
tug-of-war spins across the ice and slams into Bruno, a sleeping walrus.
Bruno wakes, glares, and belly-flops into the sea.  The splash launches
everyone, the fish falls straight into Bruno's open mouth... and he burps
it back onto Pip's head.  Pip stares at us.

No dialogue.  Painterly look shared with the Waterhole episodes.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Vector

from animations import waterhole_ep1 as W
from bvid import arctic as X
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau
V = Vector

# ------------------------------------------------------------------ beats
T_LEAP = 3.2            # the fish jumps out of the hole...
T_CATCH = 4.0           # ...snap
T_SHOW = (5.0, 7.8)
T_SWOOP = 8.2
T_GRAB = 8.9            # both beaks on the fish
T_TUG = (9.0, 17.6)
T_SPIN = (12.6, 15.0)
T_CRASH = 18.2
T_WAKE = 19.2
T_BACKOFF = (20.4, 21.2)
T_TURN = (21.0, 21.8)
T_FLOP = 22.8
T_HIT = 23.45           # Bruno hits the water
T_SPLASH = 23.47        # spray, foam and shake start as he hits
T_LAUNCH = 23.85        # the wave reaches them
T_PIP_LAND = 26.7
T_GULL_LAND = 26.9
T_SURFACE = (25.0, 25.8)
T_GULP = 28.6
T_BURP = 31.2
T_ON_HEAD = 32.05
T_STARE = 33.4

# ------------------------------------------------------------------ places
P_FISH = (-1.75, -0.05)     # Pip's fishing spot, facing the hole (+X)
B0 = (1.9, 2.05)            # Bruno asleep, facing -X
B_EDGE = (1.9, 2.45)        # where he rears up, facing the sea (+Y)
B_SEA = (1.9, 4.2)          # where he floats, facing us
PIP_LAND = (-0.6, -0.55)
GULL_LAND = (1.05, -0.75)
PIP_GRIP = (0.23, 0.565)    # Pip's grip at rest: forward, up (from root)
GULL_GRIP = (0.32, 0.435)
GAP = 0.2                   # between the two beaks on the fish
HOPS = (21.1, 21.5, 21.95, 22.3)   # Bruno's hops as he turns to the sea
HOP_LEN = 0.28
HOP_PUFF_DELAY = HOP_LEN           # snow kicks up as each hop lands
FLOAT_Z = X.SEA_Z - 0.25     # head and shoulders clear of the ice edge


def F(t, fps):
    return 1 + round(t * fps)


# ============================================================== tug path

def tug_theta(t):
    """Direction from Pip to the gull during the tug (Pip's yaw)."""
    return seq(t, [(T_GRAB, -math.pi), (T_SPIN[0], -math.pi),
                   (T_SPIN[1], 1.5 * math.pi), (T_BACKOFF[0], 1.5 * math.pi),
                   (T_BACKOFF[1], 2.0 * math.pi)])


def tug_center(t):
    """Midpoint between the two beaks (x, y)."""
    base = seq(t, [(T_GRAB, (-2.08, -0.05)), (10.4, (-2.3, -0.55)),
                   (12.4, (-0.9, -0.85)), (T_SPIN[1], (0.3, -0.4)),
                   (17.6, (1.6, 0.55)), (T_CRASH, (1.6, 0.78)),
                   (18.7, (1.55, 0.3)), (T_BACKOFF[0], (1.55, 0.3)),
                   (T_BACKOFF[1], (0.5, 0.15))])
    # see-saw while they pull
    k = during(t, T_GRAB + 0.2, 17.5, 0.4)
    th = tug_theta(t)
    jig = 0.13 * math.sin(TAU * 1.1 * (t - T_GRAB)) * k
    return (base[0] + jig * math.cos(th), base[1] + jig * math.sin(th))


def pip_place(t):
    """Pip's root (x, y, z) and yaw, before the splash."""
    if t < T_GRAB - 0.3:
        yaw = seq(t, [(5.0, 0.0), (5.45, -math.pi / 2), (8.6, -math.pi / 2)])
        hop = 0.0
        for th in (5.8, 6.5, 7.2):
            u = (t - th) / 0.32
            if 0 <= u <= 1:
                hop = 0.13 * 4 * u * (1 - u)
        return V((P_FISH[0], P_FISH[1], hop)), yaw
    th = tug_theta(t)
    c = tug_center(t)
    a = PIP_GRIP[0] + GAP / 2
    tug = V((c[0] - a * math.cos(th), c[1] - a * math.sin(th), 0.0))
    if t < T_GRAB:
        u = sm((t - (T_GRAB - 0.3)) / 0.3)
        p = V((P_FISH[0], P_FISH[1], 0)).lerp(tug, u)
        return p, -math.pi / 2 + (th + math.pi / 2) * u
    # lifted off his feet while they spin
    tug.z = 0.22 * during(t, T_SPIN[0] + 0.3, T_SPIN[1] - 0.2, 0.3)
    # thrown back into Bruno's belly
    tug.z += 0.08 * during(t, 17.7, 18.4, 0.15)
    return tug, th


def gull_place(t, corr):
    """Gull root and yaw while it holds the fish (before the splash)."""
    th = tug_theta(t)
    c = tug_center(t)
    a = GULL_GRIP[0] + GAP / 2
    z = PIP_GRIP[1] - GULL_GRIP[1] + 0.03 * math.sin(TAU * 3 * t)
    p = V((c[0] + a * math.cos(th), c[1] + a * math.sin(th), z))
    return p + corr(t), th + math.pi


def arc(p0, p1, u, h):
    p = p0.lerp(p1, u)
    p.z += 4 * h * u * (1 - u)
    return p


def bezier(p0, p1, p2, u):
    return p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u


# ============================================================== Pip

PIP_BLINKS = [1.4, 2.9, 4.6, 9.6, 16.1, 19.7, 22.2, 28.1, 35.2]


def pose_pip(p, f, t, launch_from):
    body_pitch = head_pitch = head_yaw = roll = 0.0
    beak = 0.0
    flap = 0.25
    sq = 1.0
    eye_s = blink(t, PIP_BLINKS)
    eye_big = 1.0

    if t < T_LAUNCH:
        loc, yaw = pip_place(t)
    elif t < T_PIP_LAND:
        u = (t - T_LAUNCH) / (T_PIP_LAND - T_LAUNCH)
        loc = arc(launch_from, V((PIP_LAND[0], PIP_LAND[1], 0)), u, 3.6)
        yaw = launch_from_yaw(t) * (1 - sm(u)) + (-math.pi / 2 - 2 * TAU) * sm(u)
        roll = 0.9 * math.sin(math.pi * u)
        k = sm(u * 5)                       # ease out of the tug pose
        flap = 0.6 + (0.8 + 0.5 * math.sin(TAU * 4 * t)) * k * (1 - sm((u - 0.85) / 0.15))
        eye_big = 1.45 - 0.15 * k
        body_pitch = tug_body(T_LAUNCH) * (1 - sm(u * 4))
    else:
        loc, yaw = V((PIP_LAND[0], PIP_LAND[1], 0)), -math.pi / 2

    # ---- fishing and the catch
    if t < T_LEAP:
        head_pitch = 0.4
        flap = 0.25 + 0.05 * math.sin(TAU * 0.5 * t)
    elif t < T_SHOW[0]:
        head_pitch = seq(t, [(T_LEAP, 0.4), (3.55, -0.25), (3.92, 0.05),
                             (T_CATCH, 0.12), (4.4, -0.05)])
        body_pitch = 0.18 * during(t, 3.85, 4.15, 0.08)
        beak = seq(t, [(3.4, 0.0), (3.6, 1.0), (3.93, 1.0), (T_CATCH, 0.0)])
        eye_big = 1.0 + 0.3 * during(t, 3.3, 4.7, 0.1)
    elif t < T_GRAB:
        # proud: chest out, flippers flapping, eyes closed with joy
        body_pitch = -0.15 * during(t, 5.6, 7.7)
        flap = 0.25 + 0.9 * during(t, 5.7, 7.6) * (0.6 + 0.4 * math.sin(TAU * 3 * t))
        joy = during(t, 6.0, 7.45, 0.12)
        eye_s = min(eye_s, 1 - 0.9 * joy)
        head_pitch = -0.2 * joy
        # hears the gull: looks up to the left
        look = during(t, 7.95, 8.75, 0.15)
        head_yaw = pip_look_yaw(t)
        head_pitch -= 0.35 * look
        eye_big = 1.0 + 0.35 * look
    elif t < T_LAUNCH:
        # tug: leaning back, feet scrabbling
        pull = 0.5 + 0.5 * math.sin(TAU * 1.1 * (t - T_GRAB) + math.pi)
        k = sm((t - T_GRAB) / 0.3)          # ease into the tug
        body_pitch = tug_body(t) * k
        roll = 0.1 * math.sin(TAU * 2.2 * t) * during(t, T_GRAB, 17.6)
        flap = 0.25 + (0.25 + 0.7 * pull) * k
        eye_s = min(eye_s, 1 - 0.75 * during(t, 10.0, 12.3, 0.15))  # straining
        # crash, then the slow look back at what he hit
        sq = 1 - 0.12 * during(t, 18.15, 18.35, 0.06)
        look = during(t, 18.9, T_BACKOFF[0], 0.35)
        head_yaw = 1.3 * look
        head_pitch -= 0.3 * look
        eye_big = 1.0 + 0.45 * during(t, 19.3, T_LAUNCH + 1, 0.15)
        # watching Bruno over his shoulder while they back off
        w = during(t, T_BACKOFF[1] - 0.2, T_LAUNCH, 0.3)
        head_yaw += 1.0 * w
        head_pitch -= 0.25 * w
        still = during(t, 18.8, T_LAUNCH + 1, 0.3)
        flap = flap * (1 - still) + 0.6 * still
    elif t >= T_PIP_LAND:
        land = t - T_PIP_LAND
        sq = 1 - 0.3 * math.exp(-land / 0.12) * math.cos(land * 25)
        # dazed wobble, then looks up for the fish
        roll = 0.15 * math.sin(TAU * 1.3 * land) * math.exp(-land / 0.8)
        up = during(t, 27.2, 28.7, 0.25)
        head_pitch = -0.6 * up
        eye_big = 1.0 + 0.3 * max(up, 1 - sm(land / 0.3))
        # SPLAT: fish on the head, then the deadpan stare
        hit = t - T_ON_HEAD
        if hit >= 0:
            sq *= 1 - 0.14 * math.exp(-hit / 0.1) * math.cos(hit * 30)
            eye_s = min(eye_s, seq(t, [(T_ON_HEAD, 1.0), (T_ON_HEAD + 0.08, 0.08),
                                       (32.7, 0.08), (33.1, 0.55)]))
        flap = 0.12 + 0.48 * (1 - sm(land / 0.3))
        head_yaw = 0.0
    key_obj(p["root"], f, loc=tuple(loc), rot=(roll, 0, yaw))
    key_obj(p["body"], f, rot=(0, body_pitch, 0), scale=(1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
    key_obj(p["head"], f, rot=(0, head_pitch, head_yaw))
    key_obj(p["beak_bot"], f, rot=(0, 0.75 * beak, 0))
    key_obj(p["beak_top"], f, rot=(0, -0.25 * beak, 0))
    for s, fl in zip((-1, 1), p["flippers"]):
        key_obj(fl, f, rot=(s * (0.18 + flap), 0, 0))
    # waddle: feet lift in turn while sliding or walking
    step = during(t, T_GRAB, 17.6) + during(t, T_BACKOFF[0], T_BACKOFF[1], 0.15)
    for k, (s, ft) in enumerate(zip((-1, 1), p["feet"])):
        lift = max(0.0, math.sin(TAU * 2.2 * t + k * math.pi)) * 0.05 * step
        tap = 0.0
        if k == 0 and t < T_LEAP:
            tap = 0.3 * max(0.0, math.sin(TAU * 2.0 * t)) * during(t, 1.0, 2.6)
        key_obj(ft, f, loc=(0.04, 0.09 * s, lift), rot=(0, -tap, 0))
    for e in p["eyes"]:
        key_obj(e, f, scale=(eye_big, eye_big, eye_big * eye_s))


_launch = {}


def tug_body(t):
    """Pip leaning back on the fish (body pitch) during the tug."""
    pull = 0.5 + 0.5 * math.sin(TAU * 1.1 * (t - T_GRAB) + math.pi)
    return -0.18 - 0.12 * pull + 0.25 * during(t, 17.9, 18.5, 0.12)


def pip_look_yaw(t):
    """Pip's glance up at the gull before it grabs the fish."""
    return -0.8 * during(t, 7.95, 8.75, 0.15)


def launch_from_yaw(t):
    return _launch.get("pip_yaw", -math.pi / 2)


# ============================================================== Gulliver

GULL_BLINKS = [9.3, 12.0, 15.7, 20.9, 27.9, 30.2]
GULL_HIDE = V((-9.0, -3.0, 7.0))


def pose_gull(g, f, t, corr, launch_from):
    flap = fold = 0.0
    pitch = roll = 0.0
    head_pitch = head_yaw = 0.0
    beak = 0.0
    legs = 0.0
    eye_s = blink(t, GULL_BLINKS)
    eye_big = 1.0
    if t < 7.7:
        loc, yaw = GULL_HIDE, 0.0
        pitch, eye_big, legs = 0.35, 1.2, 0.8     # as it starts its swoop
    elif t < T_GRAB:
        u = sm((t - 7.7) / (T_GRAB - 7.7))
        end, yaw = gull_place(T_GRAB, corr)
        loc = bezier(V((-6.0, -2.2, 4.4)), V((-4.6, -0.4, 0.5)), end, u)
        yaw = 0.0
        pitch = 0.35 * (1 - u) - 0.2 * u
        flap = 0.25 * math.sin(TAU * 1.5 * t) * (1 - u) + 0.8 * math.sin(TAU * 5 * t) * u
        beak = seq(t, [(8.3, 0.0), (8.55, 1.0), (8.85, 1.0), (T_GRAB, 0.0)])
        legs = 0.8
        eye_big = 1.2 - 0.2 * u
    elif t < T_LAUNCH:
        loc, yaw = gull_place(t, corr)
        pull = 0.5 + 0.5 * math.sin(TAU * 1.1 * (t - T_GRAB))
        pitch = -0.25 - 0.15 * pull
        flap = 0.95 * math.sin(TAU * 5.5 * t)
        legs = 0.6 + 0.3 * pull
        eye_s = min(eye_s, 1 - 0.5 * during(t, 13.0, 15.0, 0.2))
        # sees Bruno first: eyes pop
        shock = during(t, 19.0, T_LAUNCH + 1, 0.25)
        eye_big = 1.0 + 0.6 * shock
        head_pitch = -0.3 * shock
        w = during(t, T_BACKOFF[1] - 0.2, T_LAUNCH, 0.3)
        head_yaw = -1.0 * w
        flap *= 1 - 0.3 * shock
    elif t < T_GULL_LAND:
        u = (t - T_LAUNCH) / (T_GULL_LAND - T_LAUNCH)
        loc = arc(launch_from, V((GULL_LAND[0], GULL_LAND[1], 0)), u, 4.2)
        yaw = math.pi + (0.5 + TAU) * sm(u)      # ends facing where it lands
        roll = TAU * 2 * sm(u)
        flap = 1.0 * math.sin(TAU * 7 * t)
        eye_big = 1.6 - 0.2 * sm(u * 4)
        pull = 0.5 + 0.5 * math.sin(TAU * 1.1 * (T_LAUNCH - T_GRAB))
        pitch = (-0.25 - 0.15 * pull) * (1 - sm(u * 4))
        legs = 1.0
    else:
        loc, yaw = V((GULL_LAND[0], GULL_LAND[1], 0)), math.pi + 0.5
        land = t - T_GULL_LAND
        fold = sm(land / 0.4)
        eye_big = 1.0 + 0.4 * (1 - sm(land / 0.4))
        pitch = 0.2 * math.exp(-land / 0.2) * math.cos(land * 20)
        roll = 0.2 * math.sin(TAU * 1.1 * land) * math.exp(-land / 0.9)
        up = during(t, 27.2, 28.7, 0.25)
        head_pitch = -0.6 * up
        # laughs at Pip: head back, beak open, shaking
        laugh = during(t, 32.15, 35.3, 0.2)
        head_pitch -= 0.5 * laugh
        beak = laugh * (0.6 + 0.4 * math.sin(TAU * 7 * t))
        pitch -= 0.15 * laugh * (1 + math.sin(TAU * 7 * t)) * 0.5
        eye_s = min(eye_s, 1 - 0.85 * laugh)
        yaw = math.pi + 0.5 - 0.9 * during(t, 31.6, 36.5, 0.3)
    key_obj(g["root"], f, loc=tuple(loc), rot=(roll, 0, yaw))
    key_obj(g["body"], f, rot=(0, pitch, 0))
    key_obj(g["head"], f, rot=(0, head_pitch, head_yaw))
    key_obj(g["beak_bot"], f, rot=(0, 0.7 * beak, 0))
    key_obj(g["beak_top"], f, rot=(0, -0.2 * beak, 0))
    for k, (s, w) in enumerate(zip((-1, 1), g["wings"])):
        a = s * (0.25 + 0.75 * flap) * (1 - fold)
        key_obj(w["inner"], f, rot=(a, 0, s * 1.5 * fold))
        b = s * 0.5 * flap * (1 - fold)
        key_obj(w["outer"], f, rot=(b, 0, -s * 2.9 * fold))
    for k, lg in enumerate(g["legs"]):
        key_obj(lg, f, rot=(0, 0.9 * legs + 0.1 * math.sin(TAU * 3 * t + k) * legs, 0))
    for e in g["eyes"]:
        key_obj(e, f, scale=(eye_big, eye_big, eye_big * eye_s))


# ============================================================== Bruno

def bruno_place(t):
    """Root location, (pitch, yaw)."""
    if t < T_TURN[0]:
        return V((B0[0], B0[1], 0)), 0.0, math.pi
    if t < T_FLOP:
        yaw = seq(t, [(T_TURN[0], math.pi), (T_TURN[1], math.pi / 2)])
        y = seq(t, [(T_TURN[1], B0[1]), (22.5, B_EDGE[1])])
        hop = 0.0
        for th in HOPS:
            u = (t - th) / HOP_LEN
            if 0 <= u <= 1:
                hop = 0.09 * 4 * u * (1 - u)
        pitch = seq(t, [(22.2, 0.0), (22.7, -0.45)])
        return V((B0[0], y, hop)), pitch, yaw
    if t < T_HIT:
        u = (t - T_FLOP) / (T_HIT - T_FLOP)
        p = arc(V((B_EDGE[0], B_EDGE[1], 0)), V((B_SEA[0], B_SEA[1], X.SEA_Z - 0.45)), u, 1.0)
        pitch = -0.45 + 0.75 * sm(u)
        return p, pitch, math.pi / 2
    if t < T_SURFACE[0]:
        u = sm((t - T_HIT) / 0.8)
        z = (X.SEA_Z - 0.45) + (X.SEA_Z - 1.9 - (X.SEA_Z - 0.45)) * u
        yaw = seq(t, [(24.0, math.pi / 2), (24.8, -math.pi / 2)])
        return V((B_SEA[0], B_SEA[1], z)), 0.3 * (1 - u), yaw
    z = seq(t, [(T_SURFACE[0], X.SEA_Z - 1.9), (T_SURFACE[1], FLOAT_Z + 0.08),
                (26.3, FLOAT_Z)]) + 0.04 * math.sin(TAU * 0.4 * t) * during(t, 26.0, 40, 0.5)
    return V((B_SEA[0], B_SEA[1], z)), 0.0, -math.pi / 2


def pose_bruno(b, f, t):
    loc, pitch, yaw = bruno_place(t)
    head_pitch = 0.0
    head_yaw = 0.0
    jaw = 0.0
    lid_dz = 0.05          # lids up (open)
    eye_s = 1.0
    breathe = 0.0
    sx = sy = sz = 1.0
    asleep = t < T_WAKE
    if asleep:
        head_pitch = 0.3
        eye_s = 0.06
        lid_dz = -0.01
        breathe = math.sin(TAU * t / 3.0)
        sy = 1 + 0.025 * breathe
        sz = 1 + 0.035 * breathe
        # Pip slams into his side: the belly wobbles
        hit = t - T_CRASH
        if hit >= 0:
            w = 0.1 * math.exp(-hit / 0.25) * math.sin(hit * 28)
            sy *= 1 - w
            sx *= 1 + w * 0.5
    elif t < T_TURN[0]:
        u = t - T_WAKE
        eye_s = seq(t, [(T_WAKE, 0.06), (T_WAKE + 0.12, 1.0)])
        head_pitch = seq(t, [(T_WAKE + 0.2, 0.3), (19.9, -0.1)])
        head_yaw = seq(t, [(19.5, 0.0), (20.0, 0.75)])
        lid_dz = seq(t, [(T_WAKE, -0.01), (T_WAKE + 0.3, 0.05), (19.9, 0.0),
                         (20.4, -0.005)])  # grumpy
        sz = 1 + 0.05 * during(t, 20.2, 20.9, 0.2) * math.sin(TAU * 4 * u)  # grumble
    elif t < T_HIT:
        head_yaw = seq(t, [(T_TURN[0], 0.75), (T_TURN[1], 0.0)])
        head_pitch = seq(t, [(22.2, -0.1), (22.7, -0.35), (23.2, 0.2)])
        lid_dz = 0.0
        jaw = 0.25 * during(t, 22.5, 23.3, 0.15)
    else:
        eye_s = 0.06 if t < 26.0 else 1.0
        lid_dz = seq(t, [(T_HIT, 0.0), (T_HIT + 0.5, 0.05)])
        # content float, then the fish
        content = t < 27.6
        if content:
            eye_s = 0.06
        look = during(t, 27.6, 28.75, 0.25)
        head_pitch = -0.75 * look
        jaw = seq(t, [(28.0, 0.0), (28.4, 0.75), (T_GULP, 0.75), (T_GULP + 0.07, 0.0)])
        # gulp, smug
        g = during(t, T_GULP + 0.1, 29.0, 0.12)
        sz = 1 + 0.06 * g
        smug = during(t, 29.0, 30.85, 0.2)
        eye_s = min(eye_s, 1 - 0.92 * smug) if not content else eye_s
        # hic... BURP
        build_up = during(t, 30.85, T_BURP + 0.05, 0.15)
        sx = sy = 1 + 0.06 * build_up
        burp = during(t, T_BURP - 0.03, 31.65, 0.08)
        jaw = max(jaw, 0.6 * burp)
        head_pitch += -0.25 * burp
        after = during(t, 31.9, 40.0, 0.3)
        eye_s = min(eye_s, 1 - 0.92 * after) if t > 31.9 else eye_s
    key_obj(b["root"], f, loc=tuple(loc), rot=(0, pitch, yaw))
    key_obj(b["body"], f, scale=(sx, sy, sz))
    key_obj(b["head"], f, rot=(0, head_pitch, head_yaw))
    key_obj(b["jaw"], f, rot=(0, jaw, 0))
    for s, lid in zip((-1, 1), b["lids"]):
        key_obj(lid, f, loc=(0.2, 0.2 * s, 0.16 + lid_dz))
    for e in b["eyes"]:
        key_obj(e, f, scale=(1, 1, eye_s))
    flip = 0.35 * math.sin(TAU * 2.2 * t) * during(t, T_TURN[0], 22.7, 0.2)
    for s, fl in zip((-1, 1), b["flippers"]):
        key_obj(fl, f, rot=(0, 0, s * flip))
    wag = 1 - sm((t - T_WAKE) / 0.6)        # dozy tail flicks settle as he wakes
    key_obj(b["tail"], f, rot=(0, -0.2 * math.sin(TAU * 0.33 * t) * wag, 0))


# ============================================================== the fish

def key_fish(fish, fps, R, scene):
    hole = V((X.HOLE[0], X.HOLE[1], -0.05))
    fc = F(T_CATCH, fps)
    f_launch = F(T_LAUNCH, fps)
    f_gulp = F(T_GULP, fps)
    f_burp = F(T_BURP + 0.05, fps)
    f_head = F(T_ON_HEAD, fps)
    launch_p = (R["pip_grip"][f_launch] + R["gull_grip"][f_launch]) / 2
    mouth_open = R["bruno_mouth"][f_gulp]
    yaw_head = R["pip_yaw"][f_head] + math.pi / 2

    def held(f):
        """Crosswise in Pip's beak, wriggling."""
        t = (f - 1) / fps
        wig = 0.5 * math.sin(TAU * 4 * t) * during(t, T_CATCH, 5.2, 0.1)
        return (0, 0.3 * math.sin(TAU * 2 * t),
                R["pip_yaw"][f] + pip_look_yaw(t) + math.pi / 2 + wig)

    def tugged(f):
        """Lengthwise between the beaks, head towards Pip."""
        d = R["gull_grip"][f] - R["pip_grip"][f]
        yaw = math.atan2(d.y, d.x) + math.pi
        tilt = math.atan2(d.z, max(math.hypot(d.x, d.y), 1e-4))
        return (0, tilt, yaw)

    fish.rotation_mode = "XYZ"
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        s = 1.0
        rot = (0, 0, 0)
        if t < T_LEAP:
            p, s = hole, 0.0
        elif t < T_CATCH:
            u = (t - T_LEAP) / (T_CATCH - T_LEAP)
            p = arc(hole, R["pip_grip"][fc], u, 0.55)
            # one somersault, turning to lie crosswise in his beak
            rot = (0, -TAU * u, held(fc)[2] * sm(u))
        elif t < T_GRAB - 0.25:
            p = R["pip_grip"][f]
            rot = held(f)
        elif t < T_LAUNCH:
            a, b = R["pip_grip"][f], R["gull_grip"][f]
            mid = (a + b) / 2
            u = sm((t - (T_GRAB - 0.25)) / 0.25)
            p = a.lerp(mid, u)
            # until both beaks are on it, turn towards its pose at the grab
            g = tugged(f) if t >= T_GRAB else tugged(F(T_GRAB, fps))
            h = held(f)
            dyaw = (g[2] - h[2] + math.pi) % TAU - math.pi
            rot = (0, h[1] + (g[1] - h[1]) * u, h[2] + dyaw * u)
            if t >= T_GRAB:
                rot = (0, g[1], h[2] + dyaw)
        elif t < T_GULP:
            u = (t - T_LAUNCH) / (T_GULP - T_LAUNCH)
            p = arc(launch_p, mouth_open, u, 13.0)
            r0 = tugged(f_launch - 1)
            rot = (TAU * 3 * u, r0[1] + TAU * 2 * u, r0[2])
        elif t < T_BURP + 0.05:
            p = R["bruno_mouth"][f]
            r0 = tugged(f_launch - 1)
            rot = (0, r0[1], r0[2])          # as it went in
            s = 0.0 if t > T_GULP + 0.04 else 1.0
        elif t < T_ON_HEAD:
            u = (t - (T_BURP + 0.05)) / (T_ON_HEAD - T_BURP - 0.05)
            p = arc(R["bruno_mouth"][f_burp], R["pip_head_top"][f_head], u, 1.6)
            rot = (0, TAU * sm(u), -math.pi / 2 + (yaw_head + math.pi / 2) * sm(u))
        else:
            p = R["pip_head_top"][f] + V((0, 0, 0.03))
            flop = 0.35 * during(t, 34.55, 34.85, 0.1) * math.sin(TAU * 6 * t)
            rot = (0, 0, R["pip_yaw"][f] + math.pi / 2 + flop)
        key_obj(fish, f, loc=tuple(p), rot=rot, scale=(s, s, s))


# ============================================================== effects

def snow_puff(scene, fps, center, t0, count=10, spread=0.7, size=0.16):
    mat = _mat("SnowPuff", (1.0, 0.98, 0.98))
    for i in range(count):
        a = TAU * i / count
        dirv = (math.cos(a), math.sin(a) * 0.8)
        o = T._object("Puff", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        f0, f1 = F(t0, fps), F(t0 + 0.9, fps)
        key_obj(o, f0 - 1, loc=(center.x, center.y, 0.05), scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            rad = 0.15 + spread * (1 - (1 - u) ** 3)
            sc = size * math.sin(math.pi * min(u * 1.3, 1)) + 0.01
            key_obj(o, f, loc=(center.x + dirv[0] * rad, center.y + dirv[1] * rad,
                               0.06 + 0.18 * u), scale=(sc, sc, sc * 0.8))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


_mats = {}


def _mat(name, col):
    if name not in _mats:
        _mats[name] = T.toon(name, col, rough=1.0, sheen=0.0, fuzz=0)
    return _mats[name]


def splash(scene, fps, rng, pip_p, gull_p):
    """Bruno hits the sea: a column of spray, a wave over the shelf."""
    mat = W.drop_mat()
    foam = _mat("Foam", (0.92, 0.97, 1.0))
    c = V((B_SEA[0], B_SEA[1] - 0.4, X.SEA_Z))

    def landed(p, dt):
        on_ice = p[1] < X.shelf_edge(p[0])
        return dt > 0.15 and p[2] < (0.02 if on_ice else X.SEA_Z)

    for i in range(70):
        a = rng.uniform(0, TAU)
        h = rng.uniform(0.3, 2.6)
        v = (h * math.cos(a), h * math.sin(a), rng.uniform(5.0, 9.5))
        d = T._object("Spray", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        d["r"] = rng.uniform(0.06, 0.16)
        p0 = c + V((rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.4), 0))
        W.fly(d, fps, T_SPLASH + rng.uniform(0, 0.15), tuple(p0), v, 9.8, landed, scene)
    # the wave that throws them: drops aimed at Pip and Gulliver
    for target in (pip_p, gull_p):
        for i in range(16):
            ft = 0.25
            tgt = target + V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.0, 0.5)))
            p0 = c + V((rng.uniform(-0.5, 0.5), -0.2, 0.3))
            v = ((tgt.x - p0.x) / ft, (tgt.y - p0.y) / ft,
                 (tgt.z - p0.z + 0.5 * 9.8 * ft * ft) / ft)
            d = T._object("Wave", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
            d["r"] = rng.uniform(0.1, 0.2)
            W.fly(d, fps, T_LAUNCH - ft + rng.uniform(-0.03, 0.03), tuple(p0), v, 9.8,
                  lambda p, dt: dt >= ft + 0.05, scene)
    # foam ring spreading on the water
    for k in range(12):
        a = TAU * k / 12
        o = T._object("FoamRing", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), foam, outline=False)
        f0, f1 = F(T_SPLASH, fps), F(T_SPLASH + 1.6, fps)
        key_obj(o, f0 - 1, loc=tuple(c), scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / (f1 - f0)
            r = 0.6 + 1.8 * (1 - (1 - u) ** 2)
            sc = 0.35 * (1 - u) + 0.02
            key_obj(o, f, loc=(c.x + r * math.cos(a), c.y + r * math.sin(a), X.SEA_Z + 0.02),
                    scale=(sc * 1.4, sc * 1.4, sc * 0.5))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def surface_ripple(scene, fps, rng):
    mat = W.drop_mat()
    c = V((B_SEA[0], B_SEA[1], X.SEA_Z))
    for i in range(14):
        a = rng.uniform(0, TAU)
        v = (1.0 * math.cos(a), 1.0 * math.sin(a), rng.uniform(1.5, 2.6))
        d = T._object("Ripple", T.ellipsoid_bm(1, 1, 1, segs=8, rings=5), mat, outline=False)
        d["r"] = rng.uniform(0.04, 0.08)
        W.fly(d, fps, T_SURFACE[1] - 0.25 + rng.uniform(0, 0.1),
              (c.x + 0.6 * math.cos(a), c.y - 0.6 + 0.6 * math.sin(a), X.SEA_Z), v, 9.8,
              lambda p, dt: dt > 0.1 and p[2] < X.SEA_Z, scene)


def burp_puff(scene, fps, mouth, rng):
    mat = _mat("BurpAir", (0.86, 0.95, 0.78))
    f0 = F(T_BURP, fps)
    p0 = mouth[f0]
    for i in range(9):
        d = V((rng.uniform(-0.5, 0.5), -1.0, rng.uniform(0.1, 0.7))).normalized()
        o = T._object("Burp", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        key_obj(o, f0 - 1, loc=tuple(p0), scale=(0, 0, 0))
        n = F(T_BURP + 1.0, fps) - f0
        for k in range(n + 1):
            u = k / n
            p = p0 + d * (1.1 * (1 - (1 - u) ** 3))
            sc = 0.2 * math.sin(math.pi * min(u * 1.2, 1)) + 0.01
            key_obj(o, f0 + k, loc=tuple(p), scale=(sc, sc, sc))
        key_obj(o, f0 + n + 1, scale=(0, 0, 0))


def zzz(scene, fps, head_top):
    """Snore bubbles drifting up from sleeping Bruno."""
    mat = T.flat("Zzz", (1.0, 0.95, 0.85), 1.0)
    for i in range(6):
        o = T._object("Zzz", T.ellipsoid_bm(1, 1, 1, segs=10, rings=6), mat, outline=False)
        t0 = 0.6 + i * 3.0
        f0, f1 = F(t0, fps), F(min(t0 + 2.4, T_CRASH), fps)
        key_obj(o, f0 - 1, loc=tuple(head_top[f0]), scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(f1 - f0, 1)
            p = head_top[f0] + V((0.15 * math.sin(TAU * u), -0.2 * u, 0.8 * u))
            sc = 0.06 * math.sin(math.pi * u)
            key_obj(o, f, loc=tuple(p), scale=(sc, sc, sc))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


# ============================================================== camera

def shoot(scene, fps, cam, R):
    def at(key, t):
        return R[key][min(F(t, fps), scene.frame_end)]

    bhead_sea = at("bruno_head", 28.0)
    pip_end = at("pip_head_top", 34.0) - V((0, 0, 0.12))
    bhead_wake = at("bruno_head", 19.8)

    def tug_shot(t):
        c = tug_center(t)
        return ((c[0] + 0.2, c[1] - 3.5, 1.05), (c[0], c[1] + 0.2, 0.45))

    shots = [
        # wide: the icy shore, Pip at the hole, Bruno asleep
        (0.0, lambda t: ((-0.1 + 0.05 * t, -6.9, 1.7), (0.05, 1.0, 0.55))),
        # close: the catch
        (2.9, lambda t: ((-1.25, -2.35, 0.85), (-1.42, 0.0, 0.42))),
        # medium: proud Pip
        (5.0, lambda t: ((-1.62, -2.7 + 0.1 * (t - 5), 0.72), (-1.75, -0.05, 0.5))),
        # wider: the gull swoops in
        (7.75, lambda t: ((-1.6, -5.2, 1.5), (-2.1, 0.0, 1.1 - 0.5 * sm((t - 7.75) / 1.1)))),
        # two-shot: tug of war
        (9.0, tug_shot),
        # wide: they spin across the ice towards Bruno
        (12.6, lambda t: ((0.1, -7.2, 1.9), (0.3, 0.6, 0.6))),
        # crash
        (17.3, lambda t: ((1.0, -4.0, 1.25), (1.5, 1.3, 0.6))),
        # close: an eye opens
        (19.05, lambda t: (tuple(bhead_wake + V((-1.6, -1.8, 0.25))), tuple(bhead_wake))),
        # wide: he turns, rears up and FLOPS
        (20.9, lambda t: ((0.5, -7.6, 2.2), (1.2, 2.2, 0.9))),
        # wider: the splash launches them
        (T_SPLASH - 0.1, lambda t: ((0.3, -9.6, 2.6), (0.5, 1.2, 1.9))),
        # landing
        (26.2, lambda t: ((0.3, -5.6, 1.35), (0.3, 0.2, 0.55))),
        # close: Bruno floats... the fish drops in. GULP.
        (27.75, lambda t: (tuple(bhead_sea + V((0.15, -2.7, 0.35))), tuple(bhead_sea + V((0, 0, 0.1))))),
        # wide: BURP, the fish flies back
        (30.9, lambda t: ((-1.25, -3.1, 1.4), (1.0, 3.2, 0.3))),
        # close: fish on Pip's head; deadpan stare
        (32.3, lambda t: (tuple(pip_end + V((0.0, -1.75 + 0.06 * (t - 32.3), 0.08))),
                          tuple(pip_end))),
    ]
    events = [(T_CRASH, 0.04), (T_SPLASH, 0.14), (T_ON_HEAD, 0.015)]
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

def record(scene, frames, objs, mats=()):
    out = {k: [None] * (frames[-1] + 2) for k in list(objs) + list(mats)}
    for f in frames:
        scene.frame_set(f)
        for k, (obj, local) in objs.items():
            out[k][f] = obj.matrix_world @ V(local)
        for k in mats:
            out[k][f] = mats[k].matrix_world.copy()
    for k in out:
        out[k][0] = out[k][1]
        out[k][-1] = out[k][-2]
    return out


def build(scene, fmt, **_):
    rng = random.Random(23)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    tt = lambda f: (f - 1) / fps
    _mats.clear()
    X.ice_set(scene, rng)

    pip = X.penguin()
    gull = X.seagull()
    bruno = X.walrus()
    fish = X.fish()
    gull_feet = T.pivot("GullFeet", gull["legs"][0], loc=(0, 0, -0.22))
    gull_core = T.pivot("GullCore", gull["body"])
    pip_core = T.pivot("PipCore", pip["body"], loc=(0, 0, 0.3))
    pip_feet = T.pivot("PipFeet", pip["root"])
    bhead_top = T.pivot("BrunoHeadTop", bruno["head"], loc=(0.1, 0, 0.3))

    zero = lambda t: V((0, 0, 0))
    _launch.clear()

    # pass 1: everybody posed, the gull from its estimated grip offset
    for f in frames:
        t = tt(f)
        pose_pip(pip, f, t, V((0, 0, 0)))
        pose_gull(gull, f, t, zero, V((0, 0, 0)))
        pose_bruno(bruno, f, t)
    A_ = record(scene, frames, {"pip_grip": (pip["grip"], (0, 0, 0)),
                                "gull_grip": (gull["grip"], (0, 0, 0)),
                                "pip_root": (pip["root"], (0, 0, 0)),
                                "gull_root": (gull["root"], (0, 0, 0))})

    # pass 2: shift the gull so both beaks sit exactly GAP apart on the fish
    corr_by_f = {}
    for f in frames:
        t = tt(f)
        if T_GRAB <= t < T_LAUNCH:
            th = tug_theta(t)
            want = A_["pip_grip"][f] + V((math.cos(th), math.sin(th), 0)) * GAP
            corr_by_f[f] = want - A_["gull_grip"][f]
    c_grab = corr_by_f[F(T_GRAB, fps)]

    def corr(t):
        f = F(t, fps)
        if f in corr_by_f:
            return corr_by_f[f]
        return c_grab * sm((t - 7.7) / (T_GRAB - 7.7)) if t < T_GRAB else V((0, 0, 0))

    f_l = F(T_LAUNCH, fps) - 1
    pip_from = A_["pip_root"][f_l].copy()
    pip_from.z = max(pip_from.z, 0.0)
    gull_from = A_["gull_root"][f_l] + corr_by_f[f_l]
    _launch["pip_yaw"] = pip_place(T_LAUNCH - 1 / fps)[1]
    for f in frames:
        t = tt(f)
        pose_pip(pip, f, t, pip_from)
        pose_gull(gull, f, t, corr, gull_from)

    R = record(scene, frames, {
        "pip_grip": (pip["grip"], (0, 0, 0)), "gull_grip": (gull["grip"], (0, 0, 0)),
        "bruno_mouth": (bruno["mouth"], (0, 0, 0)),
        "pip_head_top": (pip["head_top"], (0, 0, 0)),
        "pip_feet": (pip_feet, (0, 0, 0)), "gull_feet": (gull_feet, (0, 0, 0)),
        "pip_body": (pip_core, (0, 0, 0)), "gull_body": (gull_core, (0, 0, 0)),
        "bruno_body": (bruno["body"], (-0.2, 0, 0.55)),
        "bruno_head": (bruno["head"], (0.1, 0, 0.0)),
        "bruno_head_top": (bhead_top, (0, 0, 0)),
    }, mats={"bruno_body_m": bruno["body"]})
    R["pip_yaw"] = [None] * len(R["pip_grip"])
    for f in frames:
        scene.frame_set(f)
        R["pip_yaw"][f] = pip["root"].matrix_world.to_euler().z
    R["pip_yaw"][0] = R["pip_yaw"][1]
    R["pip_yaw"][-1] = R["pip_yaw"][-2]

    key_fish(fish, fps, R, scene)
    R["fish"] = record(scene, frames, {"fish": (fish, (0, 0, 0))})["fish"]

    f_hit = F(T_LAUNCH, fps)
    splash(scene, fps, rng, R["pip_body"][f_hit], R["gull_body"][f_hit])
    surface_ripple(scene, fps, rng)
    burp_puff(scene, fps, R["bruno_mouth"], rng)
    zzz(scene, fps, R["bruno_head_top"])
    snow_puff(scene, fps, R["pip_body"][F(T_CRASH, fps)], T_CRASH, 8, 0.5, 0.12)
    snow_puff(scene, fps, R["pip_feet"][F(T_PIP_LAND, fps)], T_PIP_LAND - 0.03, 10, 0.6)
    snow_puff(scene, fps, R["gull_feet"][F(T_GULL_LAND, fps)], T_GULL_LAND - 0.03, 8, 0.5, 0.12)
    for th in HOPS:
        tb = th + HOP_PUFF_DELAY
        p = R["bruno_body"][F(tb, fps)]
        snow_puff(scene, fps, V((p.x, p.y - 0.6, 0)), tb, 6, 0.5, 0.14)

    cam = W.camera(scene, (0, -6.6, 1.7), (0, 1.0, 0.55), lens=30)
    shoot(scene, fps, cam, R)
    scene.frame_set(1)
    return dict(pip=pip, gull=gull, bruno=bruno, fish=fish, R=R)
