"""Cosy living-room cast and set for Wondoodle's "Bubble Trouble".

Pounce the tabby cat, Bloop the goldfish in a glass bowl, see-through
bubbles, and a living room: sofa, side table, floor lamp, rug and an open
window.  Episode 1 style: smooth simple shapes, markings painted into the
material, modest eyes.  Builders face +X and return a dict of parts.
"""
import math

import bmesh

from animations import waterhole_ep1 as W
from bvid import toon as T

TABLE = (0.55, 0.25)             # side table centre (floor x, y)
TABLE_Z = 0.25                   # coffee table top height
TABLE_R = 0.3
BOWL_R = 0.17
BOWL = (0.55, 0.25, TABLE_Z + BOWL_R)
BOWL_OPEN = 0.72                 # bowl opening height, fraction of BOWL_R
WATER_TOP = 0.55                 # water surface, fraction of BOWL_R
SOFA = (-1.05, 0.62)             # sofa centre; it faces -Y (the camera)
SOFA_TOP = (-1.05, 0.98, 0.68)   # top of the sofa back
WALL_Y = 1.4                     # back wall plane
WINDOW_PLANE = WALL_Y
WINDOW = (1.25, WALL_Y, 1.45)    # window centre
WINDOW_W, WINDOW_H = 1.2, 1.3
CEILING_Z = 2.9
LAMP = (0.3, 1.12)
LAMP_TOP = (0.3, 1.12, 1.72)

# cat
LEG_LEN = 0.30
THIGH, SHIN = 0.16, 0.16            # jointed legs: a little longer than LEG_LEN
PAW_DROP = 0.025                     # paw centre above the floor
CHEST = (0.14, 0.0, 0.03)            # spine joint, in the hips' frame
FRONT_ROOT = (0.15, 0.0, -0.05)      # shoulder, in the chest's frame
HIPS = (-0.13, 0.0, 0.32)
SHOULDER_X = 0.29
CAT_HEAD = (0.11, 0.12, 0.1)     # skull radii
CAT_EYE_R = 0.03

CHARCOAL = (0.13, 0.13, 0.16)
SOOT = (0.07, 0.07, 0.09)
CREAM = (0.97, 0.96, 0.93)
CAT_GREEN = (0.45, 0.8, 0.25)
PINK = (0.95, 0.55, 0.6)
GOLD = (1.0, 0.5, 0.08)
GOLD_LIGHT = (1.0, 0.75, 0.3)


def _bpy():
    import bpy
    return bpy


def see_through(name, color, alpha, rough=0.05, coat=1.0, emit=0.0):
    """Glass, water, bubble and fin material: glossy and partly clear."""
    mat = T.glossy(name, color, rough, coat)
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    else:
        mat.blend_method = "BLEND"
    mat.use_backface_culling = False
    if hasattr(mat, "use_transparency_overlap"):
        mat.use_transparency_overlap = True
    return mat


def _box(name, size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    o = T._object(name, bm, mat, outline=False, smooth=True)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 4
        m.limit_method = "NONE"
    return T.place(o, parent, loc, rot)


def _cap(name, r, z0, z1, mat, parent=None, loc=(0, 0, 0), segs=40, rings=20,
         close_top=False):
    """Part of a sphere of radius r between heights z0 and z1 (open top
    unless close_top); the bowl and the water inside it."""
    a0 = math.asin(max(-1.0, z0 / r))
    a1 = math.asin(min(1.0, z1 / r))
    prof = []
    for i in range(rings + 1):
        a = a0 + (a1 - a0) * i / rings
        prof.append((r * math.cos(a), r * math.sin(a)))
    if close_top:
        prof.append((0.0, z1))
    bm = T.lathe(prof, segs)
    if not close_top:
        top = [f for f in bm.faces if len(f.verts) == segs and
               all(abs(v.co.z - z1) < 1e-5 for v in f.verts)]
        bmesh.ops.delete(bm, geom=top, context="FACES_ONLY")
    return T.place(T._object(name, bm, mat, outline=False), parent, loc)


# ---------------------------------------------------------------------- cat

BLOB_K = 0.575          # surface radius of a lone metaball of radius 1


def blob(family, name, parent, loc, radii, mat, rot=(0, 0, 0)):
    """One soft piece of a body that melts into every other piece of the same
    family (Blender metaballs), so the body bends like one skin.  Returns a
    pivot that can be scaled freely (fur puff)."""
    bpy = _bpy()
    scene = bpy.context.scene
    if family not in bpy.data.objects:
        mb = bpy.data.metaballs.new(family)
        mb.threshold, mb.resolution, mb.render_resolution = 0.6, 0.02, 0.007
        mb.materials.append(mat)
        base = bpy.data.objects.new(family, mb)
        scene.collection.objects.link(base)
    n = sum(1 for o in bpy.data.objects if o.name.startswith(family + "."))
    pv = T.pivot(name, parent, loc=loc, rot=rot)
    mb = bpy.data.metaballs.new(f"{family}.{n + 1:03d}")
    e = mb.elements.new()
    e.type, e.radius, e.stiffness = "BALL", 1.0, 2.0
    o = bpy.data.objects.new(f"{family}.{n + 1:03d}", mb)
    scene.collection.objects.link(o)
    o.parent = pv
    o.scale = tuple(r / BLOB_K for r in radii)
    return pv


def cat(name="Pounce"):
    """A charcoal-and-white tuxedo cat on four legs, built like the Episode 1
    animals: smooth shapes, no stripes (so he can't pass for Episode 6's
    tiger), tall pointed ears, a thin tail and green slit-pupil eyes."""
    fur_x = T.toon(name + "FurX", CHARCOAL, rough=0.7, sheen=0.35)
    fur_z = fur_x
    fur_t = fur_x
    plain = fur_x
    cream = T.toon(name + "Cream", CREAM)
    dark = T.toon(name + "Dark", SOOT, rough=1.0, sheen=0.1)
    pink = T.toon(name + "Pink", PINK)
    iris = T.glossy(name + "Iris", CAT_GREEN, 0.2)
    mouth_m = T.toon(name + "MouthIn", (0.42, 0.1, 0.12))
    tongue = T.toon(name + "Tongue", (1.0, 0.5, 0.55))
    whisk = T.toon(name + "Whisker", (0.98, 0.96, 0.9))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root, loc=HIPS)
    chest = T.pivot(name + "Chest", body, loc=CHEST)
    # one soft skin (metaballs) over the spine, neck and leg tops, so the
    # cat bends and stretches like one body, not a stack of parts
    skin = name + "Skin"
    torso = blob(skin, name + "Torso", chest, (0.05, 0, 0.0), (0.17, 0.1, 0.105), fur_x)
    waist = blob(skin, name + "Waist", body, (0.1, 0, 0.012), (0.15, 0.092, 0.095), fur_x)
    T.ellipsoid(name + "Belly", (0.16, 0.08, 0.065), cream, body,
                loc=(0.14, 0, -0.045), outline=False)
    T.ellipsoid(name + "Bib", (0.085, 0.085, 0.115), cream, chest,
                loc=(0.185, 0, -0.005), outline=False)
    rump = blob(skin, name + "Rump", body, (-0.01, 0, 0.02), (0.11, 0.1, 0.1), fur_x)

    legs, knees, paws = [], [], []
    for key, front, y in (("FL", True, -0.065), ("FR", True, 0.065),
                          ("BL", False, -0.07), ("BR", False, 0.07)):
        if front:
            lg = T.pivot(name + "Leg" + key, chest,
                         loc=(FRONT_ROOT[0], y, FRONT_ROOT[2]))
            T.limb(name + "LegFur" + key, 0.042, 0.032, THIGH, fur_z, lg)
            blob(skin, name + "Shoulder" + key, lg, (0.0, 0, -0.03),
                 (0.05, 0.04, 0.075), fur_z)
        else:
            lg = T.pivot(name + "Leg" + key, body, loc=(0.0, y, -0.02))
            T.limb(name + "LegFur" + key, 0.05, 0.03, THIGH, fur_z, lg)
            blob(skin, name + "Haunch" + key, lg, (0.01, 0, -0.04),
                 (0.07, 0.045, 0.095), fur_z)
        kn = T.pivot(name + "Knee" + key, lg, loc=(0, 0, -THIGH))
        T.ellipsoid(name + "KneeBall" + key, (0.031, 0.031, 0.031), fur_z, kn,
                    outline=False)
        T.limb(name + "Shin" + key, 0.03, 0.03, SHIN - 0.02, cream, kn)
        T.limb(name + "ShinFur" + key, 0.0315, 0.031, SHIN * 0.45, fur_z, kn,
               outline=False)
        p = T.ellipsoid(name + "Paw" + key, (0.045, 0.036, 0.025), cream, kn,
                        loc=(0.015, 0, -(SHIN - PAW_DROP)))
        # rest pose: soft knees with the paw on the floor
        l2, dd = SHIN - PAW_DROP, LEG_LEN - PAW_DROP
        al = math.acos((THIGH ** 2 + dd ** 2 - l2 ** 2) / (2 * THIGH * dd))
        kk = math.pi - math.acos((THIGH ** 2 + l2 ** 2 - dd ** 2) / (2 * THIGH * l2))
        sg = -1 if front else 1
        lg.rotation_euler.y, kn.rotation_euler.y = sg * al, -sg * kk
        p.rotation_euler.y = -sg * (al - kk)
        legs.append(lg)
        knees.append(kn)
        paws.append(p)

    blob(skin, name + "Neck", chest, (0.2, 0, 0.08), (0.075, 0.07, 0.1), fur_x,
         rot=(0, -0.5, 0))
    head = T.pivot(name + "Head", chest, loc=(0.26, 0, 0.18))
    T.ellipsoid(name + "Skull", CAT_HEAD, plain, head)
    T.ellipsoid(name + "Blaze", (0.03, 0.022, 0.05), cream, head,
                loc=(0.085, 0, 0.02), rot=(0, -0.5, 0), outline=False)
    muzzle = T.ellipsoid(name + "Muzzle", (0.05, 0.07, 0.04), cream, head,
                         loc=(0.085, 0, -0.035))
    nose = T.ellipsoid(name + "Nose", (0.016, 0.022, 0.012), pink, head,
                       loc=(0.132, 0, -0.012), outline=0.004)
    T.ellipsoid(name + "MouthIn", (0.03, 0.038, 0.018), mouth_m, head,
                loc=(0.075, 0, -0.05), outline=False)
    T.ellipsoid(name + "Tongue", (0.025, 0.028, 0.01), tongue, head,
                loc=(0.1, 0, -0.072), outline=False)
    jaw = T.pivot(name + "Jaw", head, loc=(0.04, 0, -0.055))
    T.ellipsoid(name + "Chin", (0.048, 0.05, 0.02), cream, jaw,
                loc=(0.04, 0, -0.012))
    whiskers = T.pivot(name + "Whiskers", head, loc=(0.11, 0, -0.03))
    for s in (-1, 1):
        for k in (-1, 0, 1):
            T.limb(name + "Whisker", 0.0025, 0.001, 0.1, whisk, whiskers,
                   axis="X", loc=(0, 0.04 * s, 0.0),
                   rot=(0, 0.12 * k, (1.25 + 0.15 * k) * s), outline=False)
    eyes = [T.eye(name + "Eye" + side, head, (0.075, 0.062 * s, 0.025), CAT_EYE_R,
                  toward=(0.8, 0.55 * s, 0.05))
            for side, s in (("L", -1), ("R", 1))]
    lids, pupils = [], []
    for e in eyes:
        T.ellipsoid(e.name + "Iris", (CAT_EYE_R * 0.22, CAT_EYE_R * 0.66,
                                      CAT_EYE_R * 0.66), iris, e,
                    loc=(CAT_EYE_R * 0.78, 0, 0), outline=False)
        for c in e.children:
            if c.name.startswith(e.name + "Pupil"):
                c.scale = (1.0, 0.38, 1.0)
                c.location.x = CAT_EYE_R * 0.84
                pupils.append(c)
        # upper eyelid in fur colour: a half shell over the eye.  Rotate it
        # about the eye's sideways axis to open/close, about the look axis
        # to tilt (angry: inner corner down; worried: inner corner up)
        lid = T.pivot(e.name + "Lid", e)
        lr = CAT_EYE_R * 1.13
        _cap(e.name + "LidShell", lr, 0.0, lr, plain, lid, close_top=True)
        lid.rotation_euler = (0, -0.6, 0)
        lids.append(lid)
    # a little cat mouth on the white muzzle: a line down from the nose
    # and two strokes that curl up (smile) or droop (frown)
    T.ellipsoid(name + "Philtrum", (0.004, 0.0035, 0.011), mouth_m, head,
                loc=(0.1345, 0, -0.03), outline=False)
    mouth = []
    for s_ in (-1, 1):
        mp = T.pivot(name + "MouthCorner" + ("L" if s_ < 0 else "R"), head,
                     loc=(0.1335, 0, -0.04), rot=(0, 0, 0.45 * s_))
        T.ellipsoid(name + "MouthLine", (0.006, 0.024, 0.0042), mouth_m, mp,
                    loc=(0, 0.022 * s_, 0), outline=False)
        mouth.append(mp)
    brows = []
    for side, s in (("L", -1), ("R", 1)):
        b = T.pivot(name + "Brow" + side, head, loc=(0.08, 0.062 * s, 0.062))
        T.ellipsoid(name + "BrowMark", (0.01, 0.024, 0.006), dark, b,
                    outline=False)
        brows.append(b)
    ears = []
    for side, s in (("L", -1), ("R", 1)):
        e = T.pivot(name + "Ear" + side, head, loc=(-0.01, 0.065 * s, 0.07),
                    rot=(0.3 * s, 0, 0))
        o = T.solid(name + "Ear", [(0.046, 0.0), (0.03, 0.055), (0.0, 0.115)],
                    plain, e, segs=16)
        o.scale = (0.45, 1, 1)
        i = T.solid(name + "EarIn", [(0.03, 0.0), (0.0, 0.085)], pink, e,
                    loc=(0.014, 0, 0.008), segs=16, outline=False)
        i.scale = (0.3, 1, 1)
        ears.append(e)

    tail = []
    parent, loc = body, (-0.1, 0, 0.04)
    radii = (0.021, 0.02, 0.019, 0.018, 0.017, 0.016, 0.015, 0.015, 0.016)
    for k, r in enumerate(radii):
        seg = T.pivot(name + f"Tail{k}", parent, loc=loc,
                      rot=(0, -0.5, math.pi) if k == 0 else (0, -0.15, 0))
        T.limb(name + "TailSeg", r, radii[k + 1] if k + 1 < len(radii) else r * 0.8,
               0.062, fur_t, seg, axis="X", outline=0.006)
        T.ellipsoid(name + "TailJoint", (r, r, r), fur_t, seg, outline=False)
        tail.append(seg)
        parent, loc = seg, (0.06, 0, 0)
    return dict(root=root, body=body, chest=chest, head=head, muzzle=muzzle,
                jaw=jaw, ears=ears, eyes=eyes, brows=brows, nose=nose,
                whiskers=whiskers, lids=lids, pupils=pupils, mouth=mouth,
                legs=legs, knees=knees, paws=paws, tail=tail,
                fur=[torso, rump, waist])


# ----------------------------------------------------------------- goldfish

def goldfish(name="Bloop"):
    """A round goldfish with flowing see-through fins; root at its centre."""
    gold = T.toon(name + "Gold", GOLD, rough=0.4, sheen=0.5)
    light = T.toon(name + "Belly", GOLD_LIGHT, rough=0.4)
    fin = see_through(name + "Fin", (1.0, 0.6, 0.25), 0.7, rough=0.3, coat=0.3,
                      emit=0.15)
    lipm = T.toon(name + "Lip", (1.0, 0.45, 0.35), rough=0.4)

    root = T.pivot(name)
    body = T.pivot(name + "Body", root)
    T.ellipsoid(name + "BodyMesh", (0.045, 0.032, 0.04), gold, body, outline=False)
    T.ellipsoid(name + "BellyMesh", (0.034, 0.026, 0.022), light, body,
                loc=(0.006, 0, -0.02), outline=False)
    tail = T.pivot(name + "Tail", body, loc=(-0.038, 0, 0.0))
    for s in (-1, 1):
        T.ellipsoid(name + "TailFin", (0.03, 0.003, 0.022), fin, tail,
                    loc=(-0.024, 0, 0.014 * s), rot=(0, 0.45 * s, 0), outline=False)
    fins = []
    for key, loc, r, rot in (("L", (0.008, -0.03, -0.012), (0.018, 0.003, 0.011), (0.4, 0, -0.5)),
                             ("R", (0.008, 0.03, -0.012), (0.018, 0.003, 0.011), (-0.4, 0, 0.5)),
                             ("Top", (-0.005, 0, 0.036), (0.026, 0.003, 0.018), (0, 0.3, 0))):
        p = T.pivot(name + "Fin" + key, body, loc=loc, rot=rot)
        T.ellipsoid(name + "FinMesh", r, fin, p, loc=(-r[0] * 0.7, 0, r[2] * 0.4),
                    outline=False)
        fins.append(p)
    lips = T.pivot(name + "Lips", body, loc=(0.044, 0, -0.006))
    for s in (-1, 1):
        T.ellipsoid(name + "Lip", (0.007, 0.011, 0.005), lipm, lips,
                    loc=(0, 0, 0.004 * s), outline=False)
    cheeks = []
    for s in (-1, 1):
        c = T.pivot(name + "Cheek", body, loc=(0.024, 0.022 * s, -0.008))
        T.ellipsoid(name + "CheekMesh", (0.016, 0.011, 0.013), gold, c, outline=False)
        cheeks.append(c)
    eyes = [T.eye(name + "Eye" + side, body, (0.026, 0.024 * s, 0.012), 0.011,
                  toward=(0.5, 1.0 * s, 0.05))
            for side, s in (("L", -1), ("R", 1))]
    return dict(root=root, body=body, lips=lips, cheeks=cheeks, tail=tail,
                fins=fins, eyes=eyes)


# ------------------------------------------------------------------ bubbles

_bubble_mats = {}


def bubble(name, r, parent=None):
    """A see-through soap bubble with a soft shine; scale it to grow/pop."""
    try:                       # cached materials die with a scene reset
        [m.name for m in _bubble_mats.values()]
    except ReferenceError:
        _bubble_mats.clear()
    if not _bubble_mats:
        _bubble_mats["skin"] = see_through("BubbleSkin", (0.8, 0.92, 1.0), 0.14,
                                           rough=0.02, coat=1.0, emit=0.05)
        _bubble_mats["rim"] = see_through("BubbleRim", (0.95, 0.75, 1.0), 0.18,
                                          rough=0.02, coat=1.0, emit=0.1)
        _bubble_mats["shine"] = T.flat("BubbleShine", (1, 1, 1), 2.5)
    o = T.ellipsoid(name, (r, r, r), _bubble_mats["skin"], parent, outline=False)
    T.ellipsoid(name + "Shine", (r * 0.16, r * 0.1, r * 0.12),
                _bubble_mats["shine"], o, loc=(-0.35 * r, -0.62 * r, 0.62 * r),
                rot=(0.6, 0, 0.5), outline=False)
    T.ellipsoid(name + "Shine2", (r * 0.06, r * 0.04, r * 0.05),
                _bubble_mats["shine"], o, loc=(0.45 * r, -0.7 * r, -0.4 * r),
                outline=False)
    return o


# --------------------------------------------------------------------- room

def room_lights():
    bpy = _bpy()
    from mathutils import Vector
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(2)
    sun.color = (1.0, 0.8, 0.55)
    so = bpy.data.objects.new("Sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = Vector((0.35, 1.0, 0.75)).to_track_quat("Z", "Y").to_euler()
    # Only the sun casts shadows: shadowed fills made a frame take ~70 s.
    # Unshadowed fill leaks through walls, so it runs at 0.85x to match.
    for nm, loc, energy, size, col in (
            ("Fill", (-1.5, -4.0, 2.4), 187, 4, (1.0, 0.92, 0.85)),
            ("Top", (0.0, -0.2, 2.8), 102, 3, (1.0, 0.95, 0.88)),
            ("Warm", (3.5, -2.0, 1.6), 42.5, 3, (1.0, 0.7, 0.45))):
        d = bpy.data.lights.new(nm, "AREA")
        d.energy, d.size, d.color = energy, size, col
        d.use_shadow = False
        o = bpy.data.objects.new(nm, d)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((0, 0.3, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    lp = bpy.data.lights.new("LampGlow", "POINT")
    lp.energy, lp.color, lp.shadow_soft_size = 6.8, (1.0, 0.75, 0.45), 0.1
    lp.use_shadow = False
    lo = bpy.data.objects.new("LampGlow", lp)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (LAMP[0], LAMP[1], LAMP_TOP[2] - 0.15)


def room_set(scene, rng):
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    scene.eevee.taa_render_samples = 10
    W.sky_painterly(scene)
    room_lights()

    wood = T.toon("Floor", (0.66, 0.45, 0.27), rough=0.8, sheen=0.2)
    floor = W.disc("Floor", wood, r=9.0)
    plank = T.toon("PlankLine", (0.5, 0.33, 0.19), rough=1.0, sheen=0.0)
    for k in range(-14, 15):
        T.mesh_object("Plank", [(k * 0.28, -5, 0.001), (k * 0.28 + 0.008, -5, 0.001),
                                (k * 0.28 + 0.008, WALL_Y, 0.001), (k * 0.28, WALL_Y, 0.001)],
                      [(0, 1, 2, 3)], plank, smooth=False)
    rugm = T.toon("Rug", (0.25, 0.55, 0.6), rough=1.0, sheen=0.1, fuzz=0.4)
    rug = W.disc("Rug", rugm, r=1.0, z=0.004)
    rug.scale = (1.3, 0.75, 1)
    rug.location = (-0.25, 0.05, 0)
    rim = T.toon("RugRim", (0.95, 0.85, 0.6), rough=1.0, sheen=0.1, fuzz=0.4)
    r2 = W.disc("RugRim", rim, r=1.06, inner=1.0, z=0.005)
    r2.scale = (1.3, 0.75, 1)
    r2.location = (-0.25, 0.05, 0)

    # back wall with a window hole, skirting board
    paint = T.toon("WallPaint", (0.75, 0.83, 0.7), rough=0.95, sheen=0.1)
    x0, x1 = WINDOW[0] - WINDOW_W / 2, WINDOW[0] + WINDOW_W / 2
    z0, z1 = WINDOW[2] - WINDOW_H / 2, WINDOW[2] + WINDOW_H / 2
    Y, H = WALL_Y, 6.0
    for (a, b, c, d) in ((-4, x0, 0, H), (x1, 5, 0, H), (x0, x1, 0, z0), (x0, x1, z1, H)):
        T.mesh_object("Wall", [(a, Y, c), (b, Y, c), (b, Y, d), (a, Y, d)],
                      [(0, 1, 2, 3)], paint, smooth=False)
    ceil = T.toon("Ceiling", (0.95, 0.93, 0.88), rough=1.0, sheen=0.0)
    T.mesh_object("Ceiling", [(-6, -8, CEILING_Z), (6, -8, CEILING_Z), (6, Y, CEILING_Z),
                              (-6, Y, CEILING_Z)], [(0, 3, 2, 1)], ceil, smooth=False)
    T.mesh_object("SideWall", [(-3.0, -8, 0), (-3.0, Y, 0), (-3.0, Y, CEILING_Z),
                               (-3.0, -8, CEILING_Z)], [(0, 1, 2, 3)], paint, smooth=False)
    skirt = T.toon("Skirting", (0.96, 0.95, 0.9))
    _box("Skirting", (9, 0.03, 0.1), skirt, loc=(0.5, Y - 0.015, 0.05), bevel=0.005)

    # window frame, sill, curtains, outside view
    white = T.toon("Frame", (0.97, 0.96, 0.92))
    fr = 0.045
    _box("FrameTop", (WINDOW_W + 2 * fr, 0.08, fr), white, loc=(WINDOW[0], Y, z1 + fr / 2), bevel=0.01)
    _box("FrameBot", (WINDOW_W + 2 * fr, 0.14, fr), white, loc=(WINDOW[0], Y - 0.03, z0 - fr / 2), bevel=0.01)
    for x in (x0 - fr / 2, x1 + fr / 2):
        _box("FrameSide", (fr, 0.08, WINDOW_H), white, loc=(x, Y, WINDOW[2]), bevel=0.01)
    window = _box("FrameMid", (0.025, 0.05, WINDOW_H), white, loc=(WINDOW[0] + WINDOW_W * 0.47, Y, WINDOW[2]), bevel=0.005)
    curtain = T.toon("Curtain", (0.95, 0.5, 0.42), rough=1.0, sheen=0.2, fuzz=0.3)
    for s in (-1, 1):
        cx = WINDOW[0] + s * (WINDOW_W / 2 + 0.17)
        for k in range(3):
            T.ellipsoid("Curtain", (0.075, 0.05, 0.95), curtain,
                        loc=(cx + s * (k - 1) * 0.07, Y - 0.08, z1 - 0.75 + 0.15),
                        rot=(0, s * 0.03 * (k - 1), 0), outline=False)
    _box("CurtainRod", (WINDOW_W + 0.8, 0.03, 0.03), T.toon("Rod", (0.35, 0.25, 0.18)),
         loc=(WINDOW[0], Y - 0.1, z1 + 0.12), bevel=0.01)
    grass = T.toon("Garden", (0.4, 0.68, 0.3), rough=0.95, fuzz=0.4)
    g = W.disc("Garden", grass, r=30.0, z=-0.02)
    g.location = (0, 30 + Y + 0.3, 0)
    hedge = T.toon("Hedge", (0.25, 0.5, 0.25))
    bark = T.toon("TreeBark", (0.45, 0.3, 0.2))
    for k in range(7):
        T.ellipsoid("Hedge", (0.6, 0.4, 0.55), hedge,
                    loc=(-1.0 + 0.9 * k, Y + 4.2 + rng.uniform(-0.2, 0.2), 0.45))
    T.limb("OutTrunk", 0.12, 0.09, 2.2, bark, loc=(2.2, Y + 6, 0), axis="Z")
    for k in range(5):
        T.ellipsoid("OutLeaves", (0.8, 0.8, 0.7), hedge,
                    loc=(2.2 + rng.uniform(-0.6, 0.6), Y + 6 + rng.uniform(-0.3, 0.3),
                         2.4 + rng.uniform(-0.2, 0.6)))
    cloud = T.toon("Cloud", (1.0, 0.97, 0.95), rough=1.0, sheen=0.0)
    for k in range(4):
        T.ellipsoid("Cloud", (1.2, 0.5, 0.35), cloud,
                    loc=(-2 + 2.2 * k, Y + 22, 5.5 + rng.uniform(0, 2.5)), outline=False)

    # sofa facing the camera
    fabric = T.toon("Sofa", (0.35, 0.42, 0.7), rough=1.0, sheen=0.25, fuzz=0.3)
    cush = T.toon("Cushion", (0.42, 0.5, 0.78), rough=1.0, sheen=0.25, fuzz=0.3)
    sx, sy = SOFA
    sofa = _box("SofaBase", (1.3, 0.75, 0.3), fabric, loc=(sx, sy, 0.2), bevel=0.06)
    for k in (-1, 1):
        _box("SofaSeat", (0.6, 0.62, 0.12), cush, loc=(sx + 0.31 * k, sy - 0.04, 0.4), bevel=0.05)
        _box("SofaArm", (0.16, 0.75, 0.55), fabric, loc=(sx + k * 0.72, sy, 0.3), bevel=0.07)
    _box("SofaBack", (1.45, 0.2, 0.62), fabric, loc=(sx, SOFA_TOP[1] - 0.1, SOFA_TOP[2] - 0.31), bevel=0.08)
    pillow = T.toon("Pillow", (0.98, 0.78, 0.35), rough=1.0, sheen=0.2, fuzz=0.3)
    T.ellipsoid("Pillow", (0.16, 0.07, 0.15), pillow, loc=(sx - 0.45, sy + 0.18, 0.6),
                rot=(0.2, 0, 0.3), outline=False)
    legm = T.toon("SofaLeg", (0.3, 0.2, 0.12))
    for kx in (-1, 1):
        for ky in (-1, 1):
            T.limb("SofaLeg", 0.025, 0.02, 0.06, legm,
                   loc=(sx + kx * 0.7, sy + ky * 0.33, 0.06), axis="-Z", outline=False)

    # side table, bowl, water, gravel, plant
    tw = T.toon("TableWood", (0.5, 0.32, 0.18), rough=0.6, sheen=0.3)
    tx, ty = TABLE
    table = T.limb("TableTop", TABLE_R, TABLE_R, 0.0, tw, loc=(tx, ty, TABLE_Z - 0.03),
                   axis="Z", outline=False, segs=40)
    table.scale = (1, 1, 0.11)
    T.limb("TableLeg", 0.035, 0.03, TABLE_Z - 0.04, tw, loc=(tx, ty, TABLE_Z - 0.03),
           axis="-Z", outline=False)
    base = T.limb("TableFoot", 0.18, 0.18, 0.0, tw, loc=(tx, ty, 0.0), axis="Z",
                  outline=False, segs=32)
    base.scale = (1, 1, 0.08)
    glass = see_through("BowlGlass", (0.85, 0.95, 1.0), 0.12, rough=0.02)
    waterm = see_through("BowlWater", (0.35, 0.7, 0.85), 0.28, rough=0.05, coat=0.5)
    bowl = _cap("Bowl", BOWL_R, -BOWL_R * 0.94, BOWL_R * BOWL_OPEN, glass, loc=BOWL)
    lip = T.ellipsoid("BowlLip", (BOWL_R * 0.7, BOWL_R * 0.7, 0.008), glass,
                      loc=(BOWL[0], BOWL[1], BOWL[2] + BOWL_R * BOWL_OPEN), outline=False)
    lip.scale = (1, 1, 1)
    water = _cap("BowlWaterBody", BOWL_R * 0.96, -BOWL_R * 0.9, BOWL_R * WATER_TOP,
                 waterm, loc=BOWL, close_top=True)
    pebble = [T.toon("Pebble" + str(k), c) for k, c in
              enumerate(((0.95, 0.6, 0.6), (0.6, 0.8, 0.95), (0.95, 0.9, 0.6), (0.7, 0.9, 0.7)))]
    for k in range(40):
        a, rr = rng.uniform(0, 6.3), rng.uniform(0, BOWL_R * 0.55)
        T.ellipsoid("Gravel", (0.009, 0.008, 0.006), pebble[k % 4],
                    loc=(BOWL[0] + rr * math.cos(a), BOWL[1] + rr * math.sin(a),
                         BOWL[2] - BOWL_R * 0.84 + 0.004), outline=False)
    weed = T.toon("Weed", (0.3, 0.7, 0.35))
    for k in range(3):
        T.limb("Weed", 0.007, 0.004, 0.11 + 0.03 * k, weed,
               loc=(BOWL[0] - 0.06 + 0.02 * k, BOWL[1] + 0.06, BOWL[2] - BOWL_R * 0.84),
               rot=(0.15 * (k - 1), 0.1, 0), axis="Z", outline=False)

    # floor lamp
    brass = T.glossy("Brass", (0.8, 0.6, 0.3), rough=0.3, coat=0.3)
    shade_m = T.toon("Shade", (1.0, 0.9, 0.7), rough=1.0, sheen=0.2)
    lamp = T.limb("LampPole", 0.015, 0.015, LAMP_TOP[2] - 0.2, brass,
                  loc=(LAMP[0], LAMP[1], 0.0), axis="Z", outline=False)
    foot = T.limb("LampFoot", 0.16, 0.16, 0.0, brass, loc=(LAMP[0], LAMP[1], 0.0),
                  axis="Z", outline=False)
    foot.scale = (1, 1, 0.1)
    T.solid("LampShade", [(0.0, 0.0), (0.2, 0.0), (0.13, 0.26), (0.0, 0.26)],
            shade_m, loc=(LAMP[0], LAMP[1], LAMP_TOP[2] - 0.26), segs=32, outline=False)

    # pictures on the wall
    for k, (x, z, w, h, c) in enumerate(((-1.35, 1.55, 0.42, 0.32, (0.95, 0.75, 0.4)),
                                         (-0.75, 1.62, 0.3, 0.42, (0.5, 0.75, 0.9)),
                                         (-0.3, 1.45, 0.24, 0.24, (0.9, 0.55, 0.5)))):
        _box("PicFrame", (w, 0.025, h), T.toon("PicFrame", (0.35, 0.25, 0.18)),
             loc=(x, Y - 0.015, z), bevel=0.008)
        _box("PicArt", (w * 0.8, 0.02, h * 0.8), T.toon("PicArt%d" % k, c),
             loc=(x, Y - 0.025, z), bevel=0.0)
    # a potted plant in the corner
    pot = T.toon("Pot", (0.85, 0.45, 0.3))
    T.solid("Pot", [(0.0, 0.0), (0.12, 0.0), (0.16, 0.28), (0.0, 0.28)], pot,
            loc=(-2.1, 1.05, 0.0), segs=24, outline=False)
    leafm = T.toon("PlantLeaf", (0.25, 0.6, 0.3))
    for k in range(9):
        a = 2 * math.pi * k / 9
        T.ellipsoid("PlantLeaf", (0.05, 0.02, 0.25), leafm,
                    loc=(-2.1 + 0.08 * math.cos(a), 1.05 + 0.08 * math.sin(a), 0.5),
                    rot=(0.45 * math.sin(a), -0.45 * math.cos(a), 0), outline=False)
    return dict(bowl=bowl, water=water, table=table, sofa=sofa, lamp=lamp,
                window=window, floor=floor, rug=rug, lip=lip)
