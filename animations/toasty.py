"""Wondoodle: "Toasty".

At a forest campsite at dusk, Ember the baby dragon sits on a log with a
marshmallow on a stick and a cold fire pit.  He tries to breathe fire:
a lazy smoke ring that hangs on the stick, a soap bubble that pops on the
marshmallow, a hiccup spark that fizzles.  He sighs.  Then he gets
serious: belly glowing, tail lashing, birds fleeing... FWOOSH.  When the
smoke clears the marshmallow is perfectly golden, and so is everything
else: the tent is a charred frame, the pine a smoking stick, his own tail
tip on fire.  He takes a happy bite, notices his tail, and puffs at it:
another useless smoke ring.

No dialogue.  Painterly look shared with the other Wondoodle shorts.
"""
import math
import random

import bpy  # noqa: F401  (also makes mathutils importable outside Blender)
from mathutils import Vector

from animations import waterhole_ep1 as W
from bvid import campsite as C
from bvid import toon as T

SECONDS = 36.0
sm, seq, lin, blink, during, key_obj = W.sm, W.seq, W.lin, W.blink, W.during, W.key_obj
TAU = math.tau
V = Vector

# ------------------------------------------------------------------ beats
T_TRY1 = 3.2            # big breath...
T_RING = 4.6            # ...a lazy smoke ring
T_TRY2 = 8.2
T_BUBBLE = 9.4          # a soap bubble...
T_POP = 10.6            # ...pops on the marshmallow
T_TRY3 = 13.2
T_HIC = 13.8
T_SPARK = 14.0          # a hiccup spark...
T_FIZZLE = 15.0         # ...tss
T_SIGH = 15.8
T_WIND = (18.0, 24.0)   # the wind-up
T_BIRDS = 21.4
T_FWOOSH = 24.2
T_FLASH = 25.0
T_SWAP = 25.15          # hidden by the flash: golden, burnt, burnt
T_CLEAR = 27.0
T_GRIN = 29.0
T_PULL = 31.0
T_BITE = 32.6
T_NOTICE = 33.8
T_PUFF = 34.8
T_DEADPAN = 35.5

STICK_LEN = 0.54
AIM_REST = V((0.73, 0.03, 0.62))        # where he holds the marshmallow
AIM_BITE = V((0.25, -0.04, 1.08))       # held straight up over his mouth
HEAD = V((0.06, 0.0, 0.5))
EMBER_BLINKS = [1.6, 6.7, 6.95, 10.9, 17.0, 20.0, 28.3, 31.8]


def F(t, fps):
    return 1 + round(t * fps)


def bump(t, t0, up, down):
    """0 → 1 over `up` s from t0, back to 0 over `down` s."""
    return sm((t - t0) / up) * sm((t0 + up + down - t) / down) if t > t0 else 0.0


def bite_amt(t):
    return seq(t, [(T_BITE - 0.9, 0.0), (T_BITE - 0.3, 1.0), (T_NOTICE - 0.2, 1.0),
                   (T_NOTICE + 0.35, 0.0)])


# ------------------------------------------------------------------ Ember

def belly_scale(t):
    inh1 = seq(t, [(T_TRY1, 0), (T_RING - 0.3, 1), (T_RING, 1), (T_RING + 0.4, 0)])
    inh2 = seq(t, [(T_TRY2, 0), (T_BUBBLE - 0.3, 1), (T_BUBBLE, 1), (T_BUBBLE + 0.4, 0)])
    inh3 = seq(t, [(T_TRY3, 0), (T_HIC - 0.1, 0.6), (T_HIC + 0.05, 0.35),
                   (T_SPARK, 0.4), (T_SPARK + 0.3, 0)])
    wind = seq(t, [(18.6, 0), (23.9, 1), (T_FWOOSH, 1), (T_FWOOSH + 0.45, -0.1),
                   (T_FWOOSH + 1.2, 0)])
    sigh = -0.08 * bump(t, T_SIGH, 0.3, 1.2)
    return 1 + 0.015 * math.sin(TAU * 0.4 * t) + 0.22 * inh1 + 0.3 * inh2 + 0.12 * inh3 \
        + 0.32 * wind + sigh


def jaw_open(t):
    j = 0.12 * during(t, T_RING - 0.1, T_RING + 0.45, 0.15)
    j += 0.16 * during(t, T_BUBBLE - 0.05, T_BUBBLE + 0.4, 0.15)
    j += 0.2 * bump(t, T_HIC - 0.08, 0.1, 0.2)
    j += 0.1 * bump(t, T_SIGH, 0.3, 0.8)
    j += 0.55 * during(t, T_FWOOSH - 0.05, T_FLASH + 0.4, 0.2)
    j += 0.25 * during(t, T_FLASH + 0.4, T_GRIN - 0.2, 0.35)
    j += 0.32 * during(t, T_GRIN, T_PULL - 0.2, 0.3)
    j += 0.45 * during(t, T_BITE - 0.5, T_BITE + 0.05, 0.2)
    j += 0.12 * during(t, T_BITE + 0.2, T_NOTICE - 0.2, 0.15) * abs(math.sin(TAU * 2.6 * t))
    j += 0.3 * during(t, T_NOTICE + 0.1, T_PUFF - 0.2, 0.2)
    j += 0.1 * during(t, T_PUFF - 0.05, T_PUFF + 0.35, 0.15)
    return j


def head_rot(t):
    """(roll, pitch, yaw): pitch > 0 nods down, yaw < 0 turns to camera."""
    idle = 0.08 * math.sin(TAU * 0.3 * t) * (1 - during(t, T_TRY1, 36, 0.4))
    pitch = 0.05 \
        - 0.25 * seq(t, [(T_TRY1, 0), (T_RING - 0.3, 1), (T_RING, 1), (T_RING + 0.3, 0)]) \
        + 0.12 * during(t, T_RING + 0.6, 7.6, 0.4) \
        - 0.3 * seq(t, [(T_TRY2, 0), (T_BUBBLE - 0.3, 1), (T_BUBBLE, 1), (T_BUBBLE + 0.3, 0)]) \
        - 0.15 * seq(t, [(T_TRY3, 0), (T_HIC - 0.1, 1), (T_HIC + 0.2, 0)]) \
        + 0.18 * during(t, 14.5, T_FIZZLE + 0.2, 0.25) \
        + 0.3 * during(t, T_SIGH, 17.9, 0.45) \
        + 0.12 * during(t, 18.4, T_FWOOSH - 0.15, 0.4) \
        - 0.18 * during(t, T_FWOOSH - 0.1, T_FLASH + 0.3, 0.2) \
        + 0.08 * during(t, T_CLEAR, T_GRIN, 0.3) \
        - 0.75 * during(t, T_BITE - 0.6, T_NOTICE - 0.25, 0.35) \
        + 0.45 * during(t, T_NOTICE + 0.05, T_DEADPAN - 0.1, 0.3)
    yaw = idle - 0.85 * during(t, 11.0, 12.7, 0.3) \
        + 0.12 * during(t, T_CLEAR, T_GRIN, 0.3) \
        - 0.6 * during(t, T_GRIN + 0.2, T_PULL - 0.1, 0.3) \
        - 1.25 * during(t, T_NOTICE + 0.05, T_DEADPAN - 0.1, 0.3) \
        - 0.5 * during(t, T_DEADPAN, 37.0, 0.3)
    roll = 0.25 * during(t, 11.1, 12.7, 0.3) \
        + 0.02 * math.sin(TAU * 17 * t) * seq(t, [(20.5, 0), (24.1, 1), (24.2, 0)])
    return roll, pitch, yaw


def body_lean(t):
    return 0.04 * during(t, T_RING - 0.1, T_RING + 0.4, 0.15) \
        - 0.06 * seq(t, [(T_TRY2, 0), (T_BUBBLE - 0.3, 1), (T_BUBBLE, 1), (T_BUBBLE + 0.3, 0)]) \
        + 0.1 * during(t, 14.5, T_FIZZLE + 0.2, 0.25) \
        + 0.2 * during(t, T_SIGH, 17.9, 0.45) \
        + 0.15 * during(t, 18.6, T_FWOOSH - 0.1, 0.5) \
        - 0.18 * during(t, T_FWOOSH, T_FLASH + 0.2, 0.15) \
        - 0.1 * during(t, T_BITE - 0.6, T_NOTICE - 0.25, 0.35) \
        + 0.08 * during(t, T_NOTICE + 0.05, T_DEADPAN, 0.3)


def eye_scale(t):
    """(wide, squash): wide sizes the whole eye, squash flattens it."""
    wide = 1 + 0.22 * bump(t, T_HIC - 0.05, 0.12, 0.4) \
        + 0.22 * during(t, T_FWOOSH + 0.05, T_FLASH + 0.4, 0.2) \
        + 0.25 * during(t, T_CLEAR - 0.3, T_GRIN - 0.1, 0.3) \
        + 0.25 * during(t, T_NOTICE + 0.05, T_PUFF - 0.1, 0.2)
    squash = blink(t, EMBER_BLINKS)
    squash *= 1 - 0.85 * during(t, 21.9, T_FWOOSH - 0.05, 0.3)       # squeeze shut
    squash *= 1 - 0.42 * during(t, T_SIGH + 0.1, 17.9, 0.4)           # droopy
    squash *= 1 - 0.5 * during(t, T_GRIN + 0.15, T_PULL - 0.2, 0.25)  # happy squint
    squash *= 1 - 0.55 * during(t, T_BITE + 0.15, T_NOTICE - 0.2, 0.25)
    squash *= 1 - 0.45 * during(t, T_DEADPAN, 37.0, 0.3)             # deadpan
    return wide, squash


def pose_ember(e, f, t):
    turn = -0.7 * during(t, T_NOTICE + 0.05, T_DEADPAN - 0.1, 0.35) \
        - 0.3 * during(t, T_DEADPAN - 0.1, 37.0, 0.35)
    key_obj(e["root"], f, loc=(C.SEAT[0], C.SEAT[1], C.LOG_TOP), rot=(0, 0, turn))
    hic = bump(t, T_HIC - 0.05, 0.07, 0.18)
    tremble = 0.006 * math.sin(TAU * 19 * t) * seq(t, [(20.5, 0), (24.1, 1), (24.2, 0)])
    bounce = 0.015 * abs(math.sin(TAU * 2.2 * t)) * during(t, T_GRIN + 0.1, T_PULL, 0.3)
    key_obj(e["body"], f, loc=(tremble, 0, 0.035 * hic + bounce),
            rot=(0.6 * tremble, body_lean(t), 0))
    b = belly_scale(t)
    key_obj(e["belly"], f, scale=(b, 1 + 0.6 * (b - 1), 1 + 0.4 * (b - 1)))

    roll, pitch, yaw = head_rot(t)
    key_obj(e["head"], f, rot=(roll, pitch, yaw))
    key_obj(e["jaw"], f, rot=(0, jaw_open(t), 0))
    puff = 0.25 * during(t, T_RING - 0.15, T_RING + 0.4, 0.12) \
        + 0.6 * seq(t, [(8.9, 0), (T_BUBBLE - 0.1, 1), (T_BUBBLE + 0.1, 1), (T_BUBBLE + 0.35, 0)]) \
        + 0.45 * seq(t, [(22.4, 0), (23.9, 1), (T_FWOOSH, 1), (T_FWOOSH + 0.15, 0)]) \
        + 0.2 * during(t, T_GRIN, T_PULL - 0.2, 0.3) \
        + 0.35 * during(t, T_BITE + 0.1, T_NOTICE - 0.3, 0.2) \
        + 0.3 * during(t, T_PUFF - 0.2, T_PUFF + 0.15, 0.1)
    for c, s in zip(e["cheeks"], (-1, 1)):
        key_obj(c, f, loc=(0.1, 0.12 * s, -0.06 + 0.02 * during(t, T_GRIN, T_PULL - 0.2, 0.3)),
                scale=(1 + puff, 1 + puff, 1 + puff))

    wide, squash = eye_scale(t)
    for ey in e["eyes"]:
        key_obj(ey, f, scale=(wide, wide, wide * squash))
    angry = 0.5 * during(t, 18.2, T_FWOOSH - 0.05, 0.3)
    sad = 0.4 * during(t, T_SIGH, 17.9, 0.4)
    up = 0.025 * max(during(t, T_CLEAR - 0.3, T_GRIN - 0.1, 0.3),
                     during(t, T_NOTICE + 0.05, T_PUFF, 0.2), bump(t, T_HIC - 0.05, 0.1, 0.4))
    for br, s in zip(e["brows"], (-1, 1)):
        quiz = 0.02 * s * during(t, 11.1, 12.7, 0.3)             # one brow up
        key_obj(br, f, loc=(0.11, 0.075 * s, 0.1 + up + quiz - 0.012 * angry + 0.01 * sad),
                rot=((angry - sad) * s, 0, 0))

    # wings: perk on the hiccup, droop on the sigh, spread for the wind-up,
    # blown back by the blast, a happy flutter at the grin
    flap = 0.25 * math.sin(TAU * 4 * t) * during(t, T_GRIN + 0.1, T_PULL, 0.3) \
        + 0.12 * math.sin(TAU * 9 * t) * during(t, 22.0, T_FWOOSH, 0.3)
    droop = -0.9 * during(t, T_SIGH, 17.9, 0.45) + 0.35 * bump(t, T_HIC - 0.05, 0.08, 0.4) \
        + 0.3 * during(t, 18.6, T_FWOOSH - 0.1, 0.4) - 0.5 * during(t, T_FWOOSH, T_FLASH + 0.2, 0.15) \
        + 0.15 * during(t, T_GRIN + 0.1, T_PULL, 0.3)
    spread = 0.35 * during(t, 18.6, T_FWOOSH, 0.4)
    for w, s in zip(e["wings"], (-1, 1)):
        key_obj(w, f, rot=((0.5 + spread + flap) * s, droop, 0))

    # right arm holds the stick; for the bite it drops so the stick stands up
    biting = bite_amt(t)
    key_obj(e["arms"][1], f, rot=(0.2, -1.0 + 0.75 * biting, 0))
    clench = during(t, 18.6, T_FWOOSH, 0.4)
    key_obj(e["arms"][0], f, rot=(-0.15 - 0.25 * clench, -0.55 - 0.5 * clench
                                  - 0.25 * during(t, T_SIGH, 17.9, 0.4) * -1, 0))

    # tail: lazy sway, lashing in the wind-up, a flick when he notices it
    lash = 0.06 + 0.3 * during(t, 18.6, T_FWOOSH, 0.6)
    freq = 0.5 + 2.2 * during(t, 18.6, T_FWOOSH, 0.6)
    for k, seg in enumerate(e["tail"]):
        base = (math.pi + 0.6) if k == 0 else 0.45
        wag = lash * math.sin(TAU * freq * t - 0.8 * k)
        flick = 0.25 * bump(t, T_NOTICE + 0.1, 0.12, 0.5) * (1 if k else 0)
        key_obj(seg, f, rot=(0, 0, base + wag + flick))
    kick = 0.25 * math.sin(TAU * 0.7 * t) * (1 - during(t, 15.8, 27.0, 0.4))
    for ft, s in zip(e["feet"], (-1, 1)):
        key_obj(ft, f, rot=(0, kick * s, 0))


# ------------------------------------------------------------------ stick

def aim(t):
    a = AIM_REST + V((0.0, 0.0, 0.02 * math.sin(TAU * 0.35 * t)))
    a += V((0.03, 0, 0.05)) * during(t, T_CLEAR, T_PULL, 0.4)          # proud display
    return a.lerp(AIM_BITE, sm(bite_amt(t)))


def key_stick(st, fps, R, scene):
    st["root"].rotation_mode = "QUATERNION"
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        hand = R["hand_R"][f]
        d = (aim(t) - hand).normalized()
        key_obj(st["root"], f, loc=tuple(hand), quat=d.to_track_quat("X", "Z"))
    f_swap = F(T_SWAP, fps)
    key_obj(st["marsh"], f_swap - 1, scale=(1, 1, 1))
    key_obj(st["marsh"], f_swap, scale=(0, 0, 0))
    key_obj(st["marsh_gold"], f_swap - 1, scale=(0, 0, 0))
    key_obj(st["marsh_gold"], f_swap, scale=(1, 1, 1))
    fb = F(T_BITE, fps)
    key_obj(st["marsh_gold"], fb, loc=(0, 0, 0), scale=(1, 1, 1))
    key_obj(st["marsh_gold"], fb + 1, loc=(-0.018, 0, 0), scale=(0.6, 1, 1))


# ------------------------------------------------------------------ effects

_mats = {}


def _mat(name, make):
    if name not in _mats:
        _mats[name] = make()
    return _mats[name]


def smoke_mat():
    return _mat("Smoke", lambda: T.toon("Smoke", (0.8, 0.78, 0.84), rough=1.0,
                                        sheen=0.0, fuzz=0.5))


def _torus(name, R_, r, mat):
    verts, faces = [], []
    n, m = 28, 10
    for i in range(n):
        a = TAU * i / n
        for j in range(m):
            b = TAU * j / m
            rr = R_ + r * math.cos(b)
            verts.append((r * math.sin(b), rr * math.cos(a), rr * math.sin(a)))
    for i in range(n):
        for j in range(m):
            faces.append((i * m + j, ((i + 1) % n) * m + j,
                          ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    return T.mesh_object(name, verts, faces, mat, smooth=True)


def smoke_ring(scene, fps, R, t0, t_end, path, name="Ring"):
    """A torus whose axis (+X) follows its travel.  `path(t, f)` returns
    (position, axis, size) for t in [t0, t_end]."""
    o = _torus(name, 0.062, 0.02, smoke_mat())
    o.rotation_mode = "QUATERNION"
    f0, f1 = F(t0, fps), F(t_end, fps)
    key_obj(o, f0 - 1, scale=(0, 0, 0))
    for f in range(f0, f1 + 1):
        t = (f - 1) / fps
        p, ax, s = path(t, f)
        key_obj(o, f, loc=tuple(p), quat=ax.to_track_quat("X", "Z"), scale=(s, s, s))
    key_obj(o, f1 + 1, scale=(0, 0, 0))
    return o


def ring_one(scene, fps, R):
    """Drifts from his snout to the marshmallow, then slips over it and
    hangs on the stick like a hoop until the blast."""
    t_arrive, t_hang = T_RING + 1.6, T_RING + 2.4

    def path(t, f):
        tip, grip = R["stick_tip"][f], R["stick_grip"][f]
        d = (tip - grip).normalized()
        hang = grip + d * (STICK_LEN * 0.78) - V((0, 0, 0.045))
        start = R["snout_tip"][F(T_RING, fps)] + V((0.03, 0, 0))
        grow = sm((t - T_RING) / 0.35)
        if t < t_arrive:
            u = sm((t - T_RING) / (t_arrive - T_RING))
            p = start.lerp(tip + d * 0.05, u) + V((0, 0, 0.03 * math.sin(math.pi * u)))
            ax = (tip - start).normalized()
        else:
            u = sm((t - t_arrive) / (t_hang - t_arrive))
            p = (tip + d * 0.05).lerp(hang, u)
            p += V((0, 0, -0.012 * math.sin(TAU * 1.6 * (t - t_hang)) *
                    math.exp(-1.5 * max(t - t_hang, 0)) * (t > t_hang)))
            ax = d
        fade = 1 - sm((t - T_FWOOSH) / 0.15)
        return p, ax, max(grow * fade, 0.0)
    smoke_ring(scene, fps, R, T_RING, T_FWOOSH + 0.2, path, "RingOne")


def ring_two(scene, fps, R):
    """The final puff: drifts towards his burning tail, grows and fades."""
    t0, t1 = T_PUFF, SECONDS

    def path(t, f):
        start = R["snout_tip"][F(t0, fps)]
        goal = R["tail_tip"][F(t0, fps)] + V((0, 0, 0.12))
        u = (t - t0) / (t1 - t0)
        p = start.lerp(goal, sm(min(u * 1.4, 1))) + V((0, 0, 0.06 * u))
        s = sm((t - t0) / 0.3) * (1 + 0.5 * u)
        return p, (goal - start).normalized(), s
    smoke_ring(scene, fps, R, t0, t1, path, "RingTwo")


def bubble(scene, fps, R, rng):
    mat = bpy.data.materials.new("Bubble")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.75, 0.9, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 1.0
    if "Thin Film Thickness" in b.inputs:
        b.inputs["Thin Film Thickness"].default_value = 450.0
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    o = T.ellipsoid("Bubble", (0.075, 0.075, 0.075), mat, outline=False)
    T.ellipsoid("BubbleShine", (0.016, 0.012, 0.012),
                T.flat("BubbleShineM", (1, 1, 1), 3.0), o, loc=(0.03, -0.04, 0.045),
                outline=False)
    f0, f1 = F(T_BUBBLE, fps), F(T_POP, fps)
    key_obj(o, f0 - 1, scale=(0, 0, 0))
    hit = T_POP - 0.12
    for f in range(f0, f1):
        t = (f - 1) / fps
        mouth = R["mouth"][f0]
        marsh = R["marsh"][f]
        goal = marsh - V((0.1, 0.0, -0.01))
        u = sm((t - T_BUBBLE - 0.25) / (hit - T_BUBBLE - 0.25))
        p = mouth + V((0.06, 0, 0)) * sm((t - T_BUBBLE) / 0.25)
        p = p.lerp(goal, u) + V((0, 0, 0.05 * math.sin(math.pi * u)))
        s = sm((t - T_BUBBLE) / 0.3)
        sq = 1 - 0.25 * bump(t, hit - 0.02, 0.05, 0.08)
        key_obj(o, f, loc=tuple(p), scale=(s * sq, s / max(sq, 0.5) ** 0.5, s / max(sq, 0.5) ** 0.5))
    key_obj(o, f1, scale=(0, 0, 0))
    drop = T.glossy("Droplet", (0.7, 0.88, 1.0), rough=0.05, coat=0.5)
    c = R["marsh"][f1] - V((0.08, 0, 0))
    for i in range(9):
        a = TAU * i / 9
        d = T.ellipsoid("Droplet", (1, 1, 1), drop, outline=False)
        d["r"] = 0.009
        v = (0.5 * math.cos(a) - 0.3, 0.6 * math.sin(a), rng.uniform(0.6, 1.3))
        W.fly(d, fps, T_POP, tuple(c), v, 9.8, lambda p, dt: dt > 0.45, scene)


def _blob(name, r, mat):
    return T._object(name, T.ellipsoid_bm(r, r, r, segs=14, rings=9), mat, outline=False)


def spark(scene, fps, R):
    hot = _mat("Spark", lambda: T.flat("Spark", (1.0, 0.8, 0.25), 8.0))
    o = _blob("Spark", 0.03, hot)
    f0, f_land, f1 = F(T_SPARK, fps), F(T_SPARK + 0.55, fps), F(T_FIZZLE + 0.15, fps)
    key_obj(o, f0 - 1, scale=(0, 0, 0))
    for f in range(f0, f1 + 1):
        t = (f - 1) / fps
        top = R["marsh"][f] + V((0, 0, 0.05))
        if f <= f_land:
            u = (f - f0) / (f_land - f0)
            p = R["snout_tip"][f0].lerp(top, u) + V((0, 0, 0.12 * math.sin(math.pi * u)))
        else:
            p = top
        flick = 1 + 0.3 * math.sin(41 * t) * math.sin(17 * t)
        s = flick * (1 - sm((t - T_FIZZLE) / 0.15))
        key_obj(o, f, loc=tuple(p), scale=(s, s, s))
    key_obj(o, f1 + 1, scale=(0, 0, 0))
    # tss: a wisp of smoke
    for i in range(3):
        puff(scene, fps, R["marsh"][F(T_FIZZLE, fps)] + V((0.0, 0, 0.06)),
             T_FIZZLE + 0.08 * i, 1.0, 0.03 + 0.01 * i, V((0.02, 0, 0.25)), smoke_mat())


def puff(scene, fps, p0, t0, dur, size, drift, mat):
    o = _blob("Puff", 1.0, mat)
    f0, f1 = F(t0, fps), F(t0 + dur, fps)
    key_obj(o, f0 - 1, scale=(0, 0, 0))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(f1 - f0, 1)
        s = size * (0.4 + u) * sm(u / 0.15) * sm((1 - u) / 0.35)
        key_obj(o, f, loc=tuple(p0 + drift * (1 - (1 - u) ** 2)), scale=(s, s, s))
    key_obj(o, f1 + 1, scale=(0, 0, 0))
    return o


def fireball(scene, fps, R, rng):
    cols = [("FireCore", (1.0, 0.72, 0.22), 2.2), ("FireMid", (1.0, 0.42, 0.06), 2.0),
            ("FireOut", (0.85, 0.16, 0.03), 1.7)]
    mats = [_mat(n, lambda n=n, c=c, s=s: T.flat(n, c, s)) for n, c, s in cols]
    mouth = R["mouth"][F(T_FWOOSH, fps)]
    t_end = T_FLASH + 0.45
    for i in range(34):
        layer = 0 if i < 6 else (1 if i < 18 else 2)
        o = _blob("Fire", 1.0, mats[layer])
        ti = T_FWOOSH + 0.012 * i
        yaw, pit = rng.uniform(-0.35, 0.35), rng.uniform(-0.25, 0.3)
        d = V((math.cos(pit) * math.cos(yaw), math.cos(pit) * math.sin(yaw), math.sin(pit)))
        reach = rng.uniform(0.6, 1.7) * (0.8 if layer == 0 else 1.0)
        rmax = rng.uniform(0.18, 0.42) * (0.7, 1.0, 1.25)[layer]
        f0, f1 = F(ti, fps), F(t_end, fps)
        key_obj(o, f0 - 1, scale=(0, 0, 0))
        for f in range(f0, f1 + 1):
            t = (f - 1) / fps
            u = sm((t - ti) / 0.55)
            boil = 1 + 0.12 * math.sin(23 * t + i)
            s = rmax * (0.15 + 0.85 * u) * boil * (1 - sm((t - T_FLASH - 0.1) / 0.35))
            p = mouth + d * (0.08 + reach * u) + V((0, 0, 0.15 * u * u))
            key_obj(o, f, loc=tuple(p), scale=(s, s, s * 0.9))
        key_obj(o, f1 + 1, scale=(0, 0, 0))


def flash(cam, fps):
    m = C.glow_mat("FlashM")
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    em.inputs["Color"].default_value = (1.0, 0.97, 0.88, 1)
    em.inputs["Strength"].default_value = 3.0
    o = T.mesh_object("Flash", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)],
                      [(0, 1, 2, 3)], m, smooth=False)
    o.parent = cam
    o.location = (0, 0, -0.2)
    val = m.node_tree.nodes["Glow"].outputs[0]
    for t, v in ((T_FLASH - 0.08, 0.0), (T_FLASH, 1.0), (T_FLASH + 0.35, 1.0),
                 (T_FLASH + 0.75, 0.0)):
        val.default_value = v
        val.keyframe_insert("default_value", frame=F(t, fps))


def smoke_clear(scene, fps, R, rng):
    dark = _mat("SootSmoke", lambda: T.toon("SootSmoke", (0.42, 0.4, 0.42), rough=1.0,
                                            sheen=0.0, fuzz=0.5))
    c = R["mouth"][F(T_FWOOSH, fps)] + V((0.55, 0, 0.1))
    for i in range(22):
        a = rng.uniform(0, TAU)
        b = rng.uniform(-0.6, 0.9)
        d = V((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        p0 = c + d * rng.uniform(0.1, 0.6)
        puff(scene, fps, p0, T_FLASH + 0.1 + rng.uniform(0, 0.4), rng.uniform(2.0, 2.6),
             rng.uniform(0.22, 0.36), d * 1.2 + V((0, 0, 0.6)), dark)


def tail_flame(e, fps, scene):
    """A cheerful flame on the tip of his tail from the smoke onwards.
    Returns its base scale per frame."""
    outer = _mat("FlameOut", lambda: T.flat("FlameOut", (1.0, 0.45, 0.1), 5.0))
    inner = _mat("FlameIn", lambda: T.flat("FlameIn", (1.0, 0.88, 0.4), 7.0))
    root = T.pivot("TailFlame", e["tail_tip"], loc=(0, 0, 0.02))
    root.rotation_mode = "QUATERNION"
    T.solid("FlameOuter", [(0.0, 0.0), (0.035, 0.02), (0.04, 0.05), (0.0, 0.14)],
            outer, root, outline=False)
    T.solid("FlameInner", [(0.0, 0.005), (0.02, 0.02), (0.022, 0.04), (0.0, 0.09)],
            inner, root, loc=(0.012, 0, 0), outline=False)
    base = [0.0] * (scene.frame_end + 2)
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        b = sm((t - T_CLEAR) / 0.6) if t > T_CLEAR else 0.0
        base[f] = b
        fl = 1 + 0.15 * math.sin(29 * t) * math.sin(11 * t)
        # keep the flame upright whatever the tail does
        scene.frame_set(f)
        up = root.parent.matrix_world.to_quaternion().inverted()
        key_obj(root, f, quat=up, scale=(b * fl, b * fl, b * (1 + 0.25 * (fl - 1))))
    base[0], base[-1] = base[1], base[-2]
    return base


def tree_smoke(scene, fps, rng):
    m = smoke_mat()
    t = T_SWAP + 0.6
    while t < SECONDS:
        for base, h in (((C.PINE[0], C.PINE[1]), 1.9), ((C.TENT[0], C.TENT[1]), 0.75)):
            p0 = V((base[0] + rng.uniform(-0.05, 0.05), base[1] + rng.uniform(-0.05, 0.05), h))
            puff(scene, fps, p0, t, 2.6, rng.uniform(0.07, 0.11),
                 V((rng.uniform(0.1, 0.3), 0.1, 1.0)), m)
        t += 0.45


def birds_flee(scene, fps, rng):
    perches = [V((C.PINE[0] - 0.42, C.PINE[1] - 0.25, 0.98)),
               V((C.PINE[0] + 0.36, C.PINE[1] - 0.3, 1.42)),
               V((C.PINE[0] - 0.18, C.PINE[1] - 0.22, 1.82))]
    for k, (b, p) in enumerate(zip(C.birds(3), perches)):
        b.scale = (1.8, 1.8, 1.8)
        wings = [c for c in b.children if "Wing" in c.name]
        go = T_BIRDS + 0.18 * k
        away = V((rng.uniform(0.8, 1.6) * (1 if k != 1 else -0.6), 2.5, 1.8))
        for f in range(1, scene.frame_end + 1):
            t = (f - 1) / fps
            if t < go:
                hop = 0.02 * max(0.0, math.sin(TAU * (0.6 + 0.2 * k) * t + k))
                key_obj(b, f, loc=tuple(p + V((0, 0, hop))), rot=(0, 0, -1.9 + 0.3 * k))
                for w, s in zip(wings, (-1, 1)):
                    key_obj(w, f, rot=(0.0, 0, 0))
            else:
                u = t - go
                q = p + away * (u * u * 0.35 + 0.4 * u)
                key_obj(b, f, loc=tuple(q), rot=(0, -0.3, math.atan2(away.y, away.x)))
                for w, s in zip(wings, (-1, 1)):
                    key_obj(w, f, rot=(1.1 * s * math.sin(TAU * 7 * u), 0, 0))


def swap_burnt(site, fps):
    fs = F(T_SWAP, fps)
    for k, v0, v1 in (("tent", 1, 0), ("tent_burnt", 0, 1), ("pine", 1, 0),
                      ("pine_burnt", 0, 1)):
        key_obj(site[k], fs - 1, scale=(v0, v0, v0))
        key_obj(site[k], fs, scale=(v1, v1, v1))


def key_firelight(light, fps, R, scene):
    o = light
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        chest = R["chest"][f]
        fire = R["mouth"][F(T_FWOOSH, fps)] + V((0.9, 0, 0.2))
        tail = R["tail_tip"][f] + V((0, 0, 0.12))
        w_chest = sm((t - 19.5) / 4.0) * (1 - sm((t - T_FWOOSH) / 0.2))
        e = 25 * w_chest * (1 + 0.15 * math.sin(31 * t))
        burst = sm((t - T_FWOOSH) / 0.25) * (1 - sm((t - T_FLASH) / 1.5))
        e += 500 * burst
        tl = sm((t - T_CLEAR) / 0.6) if t > T_CLEAR else 0.0
        e += 12 * tl * (1 + 0.2 * math.sin(27 * t))
        p = chest if t < T_FWOOSH else (fire if t < T_FLASH + 1.0 else tail)
        if T_FLASH + 1.0 <= t < T_FLASH + 1.0 + 1 / fps:
            p = tail
        o.location = p
        o.keyframe_insert("location", frame=f)
        o.data.energy = e
        o.data.keyframe_insert("energy", frame=f)


def key_glow(e, fps, scene):
    mat = e["glow"].active_material
    val = mat.node_tree.nodes["Glow"].outputs[0]
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        g = sm((t - 19.4) / 4.4) * (1 - sm((t - T_FWOOSH) / 0.35))
        g *= 1 + 0.12 * math.sin(37 * t) * math.sin(13 * t)
        val.default_value = min(max(g, 0.0), 1.0)
        val.keyframe_insert("default_value", frame=f)


# ================================================================== camera

def shoot(scene, fps, cam, R):
    def push(a0, a1, b0, b1, ts, te):
        return lambda t: (tuple(V(a0).lerp(V(a1), sm((t - ts) / (te - ts)))),
                          tuple(V(b0).lerp(V(b1), sm((t - ts) / (te - ts)))))

    two = ((0.33, -1.65, 0.82), (0.33, 0.0, 0.7))
    gold = R["marsh"][F(T_CLEAR + 0.5, fps)]
    wide = ((0.85, -3.0, 1.2), (0.24, 0.74, 0.6))
    shots = [
        # establishing: Ember, his stick, the cold pit, the tent and the pine
        (0.0, push((0.95, -3.3, 1.25), (0.8, -2.85, 1.15), wide[1], (0.24, 0.6, 0.6), 0, 3), 24),
        # two-shot: his face and the marshmallow
        (3.0, lambda t: two, 30),
        # a little wider for the sigh
        (15.5, lambda t: ((0.5, -1.9, 0.85), (0.3, 0.0, 0.62)), 30),
        # wind-up: slow push in
        (18.0, push((0.7, -1.95, 0.82), (0.45, -1.2, 0.76), (0.15, 0.0, 0.64), (0.15, 0.0, 0.7), 18.0, 21.3), 30),
        # cutaway: birds flee the pine
        (21.3, lambda t: ((1.05, 0.45, 1.15), (1.3, 1.85, 1.4)), 30),
        (22.25, push((0.45, -1.2, 0.76), (0.38, -0.88, 0.74), (0.15, 0.0, 0.7), (0.15, 0.0, 0.72), 22.25, 24.15), 30),
        # FWOOSH, straight down the barrel
        (T_FWOOSH - 0.04, lambda t: ((2.25, -0.85, 0.88), (0.5, 0.0, 0.7)), 30),
        # close: the golden marshmallow
        (T_CLEAR - 0.3, lambda t: (tuple(gold + V((0.24, -0.42, 0.06))), tuple(gold)), 32),
        # two-shot: stunned... grin
        (28.4, lambda t: ((0.33, -1.5, 0.85), (0.3, 0.0, 0.72)), 30),
        # pull back: the burnt campsite
        (T_PULL, push((0.33, -1.5, 0.85), wide[0], (0.3, 0.0, 0.72), wide[1], T_PULL, T_PULL + 1.2), 26),
        # medium: he notices his tail; the last puff
        (T_NOTICE - 0.15, lambda t: ((0.2, -1.65, 0.85), (-0.05, -0.2, 0.55)), 30),
    ]
    cam.rotation_mode = "XYZ"
    events = [(T_FWOOSH, 0.06), (T_FLASH, 0.02)]
    for f in range(1, scene.frame_end + 1):
        t = (f - 1) / fps
        _, fn, lens = [s for s in shots if s[0] <= t + 1e-6][-1]
        loc, aim_ = fn(t)
        if scene.render.resolution_x > scene.render.resolution_y:
            lens *= W.LANDSCAPE_ZOOM
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        dx, dz = W.shake(t, events)
        rumble = 0.012 * seq(t, [(19.0, 0), (24.1, 1), (24.2, 0)])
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


def build(scene, fmt, **_):
    rng = random.Random(55)
    fps = fmt.fps
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    _mats.clear()
    site = C.campsite_set(scene, rng)

    ember = C.dragon()
    st = C.stick()
    mouth = T.pivot("MouthSpot", ember["head"], loc=(0.24, 0, -0.1))
    snout_tip = T.pivot("SnoutTip", ember["head"], loc=(0.28, 0, -0.04))
    chest = T.pivot("ChestSpot", ember["body"], loc=(0.25, 0, 0.22))
    for f in frames:
        pose_ember(ember, f, (f - 1) / fps)
    key_glow(ember, fps, scene)

    R = record(scene, frames, {
        "root": (ember["root"], (0, 0, 0)),
        "hand_R": (ember["hand_R"], (0, 0, 0)),
        "mouth": (mouth, (0, 0, 0)),
        "snout_tip": (snout_tip, (0, 0, 0)),
        "chest": (chest, (0, 0, 0)),
        "tail_tip": (ember["tail_tip"], (0, 0, 0)),
        "head": (ember["head"], (0, 0, 0)),
    })
    key_stick(st, fps, R, scene)
    R.update(record(scene, frames, {
        "stick_grip": (st["root"], (0, 0, 0)),
        "stick_tip": (st["tip"], (0, 0, 0)),
        "marsh": (st["marsh_gold"].parent, (0, 0, 0)),
    }))

    n = frames[-1] + 2
    fs = F(T_SWAP, fps)
    R["marsh_mix"] = [1.0 if f >= fs else 0.0 for f in range(n)]
    for k, before in (("tent_scale", 1), ("tent_burnt_scale", 0), ("pine_scale", 1),
                      ("pine_burnt_scale", 0)):
        R[k] = [float(before) if f < fs else float(1 - before) for f in range(n)]
    swap_burnt(site, fps)

    ring_one(scene, fps, R)
    bubble(scene, fps, R, rng)
    spark(scene, fps, R)
    fireball(scene, fps, R, rng)
    smoke_clear(scene, fps, R, rng)
    R["tail_flame_scale"] = tail_flame(ember, fps, scene)
    ring_two(scene, fps, R)
    tree_smoke(scene, fps, rng)
    birds_flee(scene, fps, rng)
    key_firelight(site["firelight"], fps, R, scene)

    cam = W.camera(scene, (1.55, -2.6, 1.05), (0.3, 0.45, 0.55), lens=30)
    shoot(scene, fps, cam, R)
    flash(cam, fps)
    scene.frame_set(1)
    return dict(ember=ember, stick=st, site=site, R=R)
