"""Who's That?! (Wondoodle Ep 9) cast and set, in the furry film style.

Leo, a fluffy young lion with a half-grown mane, and a mirror-still savanna
pond. Real strand fur (particle hair, one system per colour region) and
Cycles, as in Night Owl. The pond is a near-mirror surface, so the
reflection is real; ripples are Blender Wave modifiers.

The lion faces +X; his root sits on the ground under his body centre.
Parts sit on pivots so the story can crouch, stretch, flinch and roar.
"""
import math

import bmesh

from bvid.forest import (_V, _bpy, _groups, _link, _mesh_obj, _ramp, blob_mesh, cone, ellipsoid,
                         film_settings, fur, hair_mat, leaf, mat, pivot)

# ------------------------------------------------------------------ the lion
HIP_Z = 0.36                 # leg pivots (shoulders and hips) above the ground
SHOULDER_Z = 0.52            # top of the shoulders
LEG_X = (0.2, -0.2)          # front, back
LEG_Y = 0.07
UPPER, LOWER = 0.18, 0.18    # leg segments: shoulder/hip to elbow/hock, then to the sole
NECK = (0.31, 0.0, 0.52)     # head pivot in the body
HEAD_HALF = 0.12             # half width of the head
EYE_R = 0.034
EYE_C = (0.09, 0.052, 0.072)    # eye centre in the head (y mirrored)

TAN, TAN_T = (0.22, 0.1, 0.025), (0.58, 0.32, 0.09)
MANE, MANE_T = (0.3, 0.13, 0.035), (0.07, 0.028, 0.008)   # dark-tipped, browner
CREAM, CREAM_T = (0.45, 0.32, 0.18), (0.8, 0.66, 0.46)
TUFT = (0.06, 0.025, 0.008)
IRIS = (0.62, 0.36, 0.05)
INK = (0.012, 0.012, 0.014)

# ------------------------------------------------------------------- the set
POND = (0.0, 0.0)
POND_R = 0.9
POND_Z = -0.04
ROCK = (-1.25, 0.55)
ROCK_TOP = 0.55


def lion(name="Leo"):
    """A young lion, film style (not a plush toy): short sleek coat, real
    anatomy (shoulders, deep chest, tucked waist, haunches), jointed legs,
    a proper snout, and a shaggy half-grown mane as the only fluffy part."""
    from mathutils import noise
    V = _V
    root = pivot(name)
    body = pivot(name + "Body", root)               # lower it to crouch, tilt it to lean
    skin = mat(name + "Skin", (0.34, 0.17, 0.05), 0.85)
    coat = hair_mat("HLionCoat", TAN, TAN_T, rough=0.28, rand=0.25)
    back = hair_mat("HLionBack", (0.2, 0.1, 0.03), (0.58, 0.36, 0.13), rough=0.28)
    cream_h = hair_mat("HLionCream", CREAM, CREAM_T, rough=0.3)

    torso = blob_mesh(name + "Torso", [
        ((0.03, 0, 0.375), (0.19, 0.115, 0.115)),      # ribcage
        ((-0.15, 0, 0.39), (0.11, 0.09, 0.085)),       # waist, tucked up
        ((-0.25, 0, 0.385), (0.12, 0.11, 0.115)),      # haunches
        ((-0.24, 0, 0.31), (0.08, 0.1, 0.08)),         # thighs
        ((0.15, 0, 0.46), (0.1, 0.11, 0.075)),         # withers
        ((0.25, 0, 0.47), (0.09, 0.08, 0.09)),         # neck
        ((0.16, 0, 0.33), (0.09, 0.1, 0.1)),           # deep chest
    ], skin, body)

    def torso_w(p):
        belly = _ramp(0.33 - p.z, 0, 0.04) * _ramp(0.2 - p.x, 0, 0.1)
        spine = _ramp(p.z, 0.46, 0.5) * (1 - belly)
        return {"coat": max(0.0, 1 - belly - spine), "belly": belly, "spine": spine}
    _groups(torso, torso_w)
    fur(torso, "LionCoat", "coat", 14000, 0.016, coat, down=-0.85, normal=0.3, kids=12, thick=0.0011,
        clump=0.35, rough=0.004)
    fur(torso, "LionSpine", "spine", 3500, 0.016, back, down=-0.85, normal=0.3, kids=12, thick=0.0011,
        clump=0.35, rough=0.004)
    fur(torso, "LionBelly", "belly", 2500, 0.022, cream_h, down=-0.8, normal=0.4)

    chest = pivot(name + "Chest", body, (0.18, 0, 0.36))      # scale it to puff the chest out
    cm = ellipsoid(name + "ChestSkin", (0.1, 0.1, 0.11), skin, chest, (0, 0, 0))
    fur(cm, "LionChest", None, 2200, 0.016, cream_h, down=-0.7, normal=0.4)

    legs, knees, paws = {}, {}, {}
    for k, x, s in (("FL", LEG_X[0], 1), ("FR", LEG_X[0], -1), ("BL", LEG_X[1], 1), ("BR", LEG_X[1], -1)):
        hind = k[0] == "B"
        lp = pivot(f"{name}Leg{k}", body, (x, s * LEG_Y, HIP_Z))           # rot Y swings the leg
        up = ellipsoid(f"{name}Upper{k}", (0.075 if hind else 0.06, 0.05, 0.11), skin, lp,
                       (-0.015 if hind else 0.0, 0, -0.07), segs=24)
        kp = pivot(f"{name}Knee{k}", lp, (0, 0, -UPPER))                    # rot Y bends the joint
        lo = cone(f"{name}Lower{k}", 0.034, 0.028, LOWER + 0.02, skin, kp, (0, 0, -LOWER - 0.01))
        pp = pivot(f"{name}Paw{k}", kp, (0.0, 0, -LOWER))                   # paw sole at the ground
        pm = blob_mesh(f"{name}PawSkin{k}", [((0.03, 0, 0.026), (0.055, 0.042, 0.026)),
                                            ((0.0, 0, 0.045), (0.035, 0.034, 0.04))], skin, pp)
        for ob, nm, n, ln in ((up, "Upper", 1500, 0.011), (lo, "Lower", 900, 0.01), (pm, "Paw", 700, 0.009)):
            fur(ob, f"Lion{nm}{k}", None, int(n * 1.4), ln * 1.4, coat, down=-0.85, normal=0.3, kids=10,
                thick=0.001, clump=0.35, rough=0.003)
        legs[k], knees[k], paws[k] = lp, kp, pp

    tail = []
    parent, loc = body, (-0.34, 0, 0.43)
    for i in range(3):
        tp = pivot(f"{name}Tail{i}", parent, loc, rot=(0, math.radians(-35 if i == 0 else 15), 0))
        tm = cone(f"{name}TailSkin{i}", 0.018 - i * 0.003, 0.014 - i * 0.003, 0.15, skin, tp,
                  rot=(0, -math.pi / 2, 0))
        fur(tm, f"LionTail{i}", None, 400, 0.008, coat, down=-0.9, normal=0.3, kids=8, thick=0.0008)
        tail.append(tp)
        parent, loc = tp, (-0.15, 0, 0)
    tuft = ellipsoid(name + "TuftSkin", (0.025, 0.02, 0.02), skin, tail[-1], (-0.02, 0, 0))
    fur(tuft, "LionTuft", None, 600, 0.045, hair_mat("HLionTuft", TUFT, (0.2, 0.1, 0.04)), down=0.0,
        normal=1.0, clump=0.7, rough=0.01)

    # ---------------------------------------------------------------- head
    head = pivot(name + "Head", body, NECK)                     # rot Z turns, rot Y nods, rot X tilts
    eyes_c = [V(EYE_C[0], s * EYE_C[1], EYE_C[2]) for s in (1, -1)]
    hm = blob_mesh(name + "HeadSkin", [
        ((0.0, 0, 0.06), (0.1, HEAD_HALF * 0.85, 0.085)),      # cranium
        ((0.08, 0, 0.1), (0.045, 0.085, 0.03)),                # strong brow ridge
        ((0.08, 0.055, 0.005), (0.07, 0.06, 0.06)),            # cheeks
        ((0.08, -0.055, 0.005), (0.07, 0.06, 0.06)),
        ((0.15, 0, 0.04), (0.085, 0.045, 0.038)),              # long straight nose bridge
        ((0.19, 0, 0.0), (0.06, 0.07, 0.048)),                 # broad snout
    ], skin, head)

    def head_w(p):
        if min((p - e).length for e in eyes_c) < EYE_R + 0.004:
            return {}
        under = 0.0
        for e in eyes_c:                         # pale patch under each eye
            d = V(0, p.y - e.y, p.z - (e.z - EYE_R * 1.4)).length
            if p.x > e.x - 0.02:
                under = max(under, _ramp(0.022 - d, 0, 0.01))
        snout = _ramp(p.x, 0.15, 0.19) * _ramp(0.03 - p.z, 0, 0.02)
        pale = max(under, snout)
        ruff = _ramp(abs(p.y), 0.065, 0.09) * _ramp(0.04 - p.z, 0, 0.03) * _ramp(0.13 - p.x, 0, 0.04)
        crown = _ramp(p.z, 0.09, 0.12) * _ramp(0.07 - p.x, 0, 0.04)        # mane tuft over the crown
        return {"htan": max(0.0, 1 - pale - crown), "hpale": pale, "ruff": ruff, "crown": crown}
    _groups(hm, head_w)
    fur(hm, "LionHead", "htan", 6500, 0.011, coat, down=-0.6, normal=0.5, kids=10, thick=0.0009, clump=0.3)
    fur(hm, "LionCheekRuff", "ruff", 1800, 0.04, coat, down=-0.7, normal=0.6, kids=10, clump=0.6, rough=0.01)
    fur(hm, "LionCrown", "crown", 1500, 0.06, hair_mat("HLionMane", MANE, MANE_T, rough=0.3), down=-0.3,
        normal=0.9, kids=12, clump=0.7, rough=0.025, thick=0.0014)
    throat = ellipsoid(name + "Throat", (0.075, 0.075, 0.05), skin, head, (0.08, 0, -0.07))
    fur(throat, "LionThroat", None, 1800, 0.045, coat, down=-0.8, normal=0.6, kids=10, clump=0.6, rough=0.01)
    fur(hm, "LionFacePale", "hpale", 2000, 0.008, cream_h, down=-0.4, normal=0.6, kids=8, thick=0.0008)

    muzzle = pivot(name + "Muzzle", head, (0.19, 0, 0.0))
    dark = mat("LionLipLine", (0.04, 0.02, 0.015), 0.5)
    for s_ in (1, -1):                             # whisker pads with dark whisker spots
        side = "LR"[s_ < 0]
        pad = ellipsoid(f"{name}Pad{side}", (0.045, 0.042, 0.034), skin, muzzle, (0.03, s_ * 0.033, -0.012))
        fur(pad, f"LionPad{side}", None, 700, 0.007, cream_h, down=-0.2, normal=0.8, kids=6, thick=0.0007)
        for r_ in range(3):
            for c_ in range(3):
                ellipsoid(f"{name}Spot{side}{r_}{c_}", (0.003,) * 3, dark, muzzle,
                          (0.045 + 0.008 * c_ - 0.004 * r_, s_ * (0.03 + 0.009 * c_), -0.004 - 0.009 * r_), segs=8)
    nose_m = mat("LionNose", (0.3, 0.12, 0.09), 0.6)
    nose = blob_mesh(name + "Nose", [((0.0, 0, 0.0), (0.01, 0.026, 0.011)), ((-0.004, 0, -0.01), (0.007, 0.008, 0.009))],
                     nose_m, muzzle)
    nose.location = (0.052, 0, 0.036)
    nose.rotation_euler = (0, math.radians(25), 0)
    ellipsoid(name + "NoseRim", (0.011, 0.028, 0.009), dark, muzzle, (0.05, 0, 0.033))
    mouth_m = mat("LionMouth", (0.18, 0.03, 0.035), 0.6)
    ellipsoid(name + "Mouth", (0.035, 0.032, 0.014), mouth_m, muzzle, (0.005, 0, -0.022))
    ellipsoid(name + "LipLine", (0.04, 0.05, 0.004), dark, muzzle, (0.035, 0, -0.035))
    jaw = pivot(name + "Jaw", muzzle, (-0.03, 0, -0.03))          # rot Y > 0 drops it open
    jm = ellipsoid(name + "JawSkin", (0.05, 0.038, 0.017), skin, jaw, (0.055, 0, -0.01))
    fur(jm, "LionChin", None, 700, 0.009, cream_h, down=-0.6, normal=0.6, kids=8, thick=0.0008)
    for s in (1, -1):                                              # little fangs
        cone(f"{name}Fang{'LR'[s < 0]}", 0.006, 0.001, 0.012, mat("Fang", (0.9, 0.87, 0.8), 0.3),
             muzzle, (0.05, s * 0.022, -0.028), rot=(math.pi, 0, 0))
    tongue = pivot(name + "Tongue", jaw, (-0.01, 0, 0.004))           # scale X / move X sticks it out
    ellipsoid(name + "TongueSkin", (0.05, 0.03, 0.009), mat("LionTongue", (0.75, 0.25, 0.28), 0.35, coat=0.4),
              tongue, (0.03, 0, 0.0))

    iris_m = mat("LionIris", IRIS, 0.05, coat=1.0)
    white_m = mat("LionEyeWhite", (0.7, 0.6, 0.45), 0.1, coat=1.0)
    ink = mat("LionPupil", INK, 0.05, coat=1.0)
    lid_m = mat("LionLid", (0.34, 0.17, 0.05), 0.8, sheen=1.0)
    eyes, pupils, lids, brows = [], [], [], []
    for i, e in enumerate(eyes_c):
        s = 1 if i == 0 else -1
        side = "LR"[i]
        ep = pivot(f"{name}Eye{side}", head, e, rot=(0, 0, math.radians(14 * s)))
        ellipsoid(f"{name}EyeWhite{side}", (EYE_R,) * 3, white_m, ep)
        ellipsoid(f"{name}EyeRim{side}", (EYE_R * 0.9, EYE_R * 1.14, EYE_R * 1.08), dark, ep, (-EYE_R * 0.12, 0, 0))
        ir = ellipsoid(f"{name}Iris{side}", (EYE_R * 0.92,) * 3, iris_m, ep, (EYE_R * 0.5, 0, 0))
        ir.scale = (0.5, 1, 1)
        eyes.append(ep)
        pp = pivot(f"{name}PupilP{side}", ep, (EYE_R * 0.93, 0, 0))   # scale it for big/small pupils
        ellipsoid(f"{name}Pupil{side}", (EYE_R * 0.4,) * 3, ink, pp).scale = (0.35, 1, 1)
        pupils.append(pp)
        lp = pivot(f"{name}Lid{side}", ep)          # upper lid shell; rot Y > 0 closes it
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=EYE_R * 1.16)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < EYE_R * 0.05], context="VERTS")
        lo = _mesh_obj(f"{name}LidShell{side}", bm, lid_m, lp)
        fur(lo, f"LionLid{side}", None, 700, 0.005, coat, down=0.0, normal=1.0, kids=6, thick=0.0007)
        lids.append(lp)
        bp = pivot(f"{name}Brow{side}", head, e + V(-0.004, 0, EYE_R * 1.2))    # rot X tilts it
        bo = ellipsoid(f"{name}BrowSkin{side}", (0.014, 0.03, 0.009), lid_m, bp)
        fur(bo, f"LionBrow{side}", None, 400, 0.008, hair_mat("HLionBrow", MANE, TAN_T),
            down=0.3, normal=0.8, kids=6, thick=0.0008)
        brows.append(bp)

    ears = []
    for s in (1, -1):
        side = "LR"[s < 0]
        ep = pivot(f"{name}Ear{side}", head, (-0.015, s * 0.085, 0.14),
                   rot=(math.radians(-40 * s), 0, math.radians(25 * s)))
        em = ellipsoid(f"{name}EarSkin{side}", (0.012, 0.027, 0.027), skin, ep, (0, 0, 0.02))
        fur(em, f"LionEar{side}", None, 400, 0.007, back, down=0.2, normal=0.9, kids=6, thick=0.0008)
        ellipsoid(f"{name}EarIn{side}", (0.006, 0.016, 0.016), mat("LionEarIn", (0.3, 0.17, 0.1), 0.8),
                  ep, (0.009, 0, 0.02))
        ears.append(ep)

    # mane: a lumpy shell round the back of the head, the cheeks and the neck
    mane = pivot(name + "Mane", head, (0.0, 0, 0.0))


    def face_win(p):
        # a window for the face: the mane frames it, round the cheeks and under the chin
        win = math.hypot(p.y / 1.15, (p.z - 0.03) / 0.95)
        return _ramp(p.x, -0.02, 0.03) * _ramp(0.1 - win, 0, 0.02)

    def mane_w(p):
        n = 0.5 + 0.5 * noise.noise(p * 30)
        return {"mane": max(0.0, 1 - face_win(p)) * (0.7 + 0.3 * n)}

    def mane_shell(nm, scale):
        mo = ellipsoid(nm, (0.13 * scale, 0.165 * scale, 0.185 * scale), skin, None, (-0.035, 0, -0.04))
        for v in mo.data.vertices:
            c = v.co.copy()
            v.co = c * (1 + 0.25 * max(0.0, noise.noise(c * 16)) + 0.08 * noise.noise(c * 40))
        bm = bmesh.new()                       # open the face window so no bare shell shows
        bm.from_mesh(mo.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if face_win(v.co) > 0.5], context="VERTS")
        bm.to_mesh(mo.data)
        bm.free()
        return mo
    mm = mane_shell(name + "ManeSkin", 1.0)
    mm.parent = mane
    _groups(mm, mane_w)
    fur(mm, "LionMane", "mane", 6500, 0.1, hair_mat("HLionMane", MANE, MANE_T, rough=0.3), down=-0.35,
        normal=0.85, clump=0.75, rough=0.03, thick=0.0015, kids=14)
    _scruffy(mm.particle_systems[-1].settings)
    mane_wet = pivot(name + "ManeWet", head, (0.0, 0, 0.0))
    mw = mane_shell(name + "ManeWetSkin", 0.95)
    mw.parent = mane_wet
    _groups(mw, mane_w)
    fur(mw, "LionManeWet", "mane", 3500, 0.065, hair_mat("HLionManeWet", (0.06, 0.025, 0.008), (0.28, 0.13, 0.04),
                                                         rough=0.12),
        down=-1.0, normal=0.12, clump=0.95, rough=0.002, thick=0.0014, kids=10)
    for o in [mane_wet] + list(mane_wet.children):
        o.hide_render = True

    return dict(root=root, body=body, chest=chest, head=head, mane=mane, mane_wet=mane_wet,
                muzzle=muzzle, jaw=jaw, tongue=tongue, ears=ears, eyes=eyes, lids=lids, brows=brows,
                pupils=pupils, legs=legs, knees=knees, paws=paws, tail=tail, torso=torso)


def leg_pose(L, k, swing=0.0, bend=0.0):
    """Swing a leg from its shoulder/hip and bend its middle joint; the paw
    stays level. Front legs bend back at the elbow, hind legs forward at the hock."""
    sgn = 1 if k[0] == "F" else -1
    L["legs"][k].rotation_euler = (0, swing - sgn * bend, 0)
    L["knees"][k].rotation_euler = (0, 2 * sgn * bend, 0)
    L["paws"][k].rotation_euler = (0, -swing - sgn * bend, 0)


def leg_drop(bend):
    """How much a leg of the given bend shortens (lower the body by this)."""
    return (UPPER + LOWER) * (1 - math.cos(bend))


def _scruffy(s):
    """Uneven, tufty mane: random child lengths and coarse waves."""
    s.child_length, s.child_length_threshold = 0.55, 0.45
    s.roughness_2, s.roughness_2_size, s.roughness_2_threshold = 0.025, 1.0, 0.3
    s.clump_shape = 0.4


def set_wet(L, wet):
    """Swap the fluffy mane for the soaked, flat one."""
    for o in [L["mane"]] + list(L["mane"].children):
        o.hide_render = bool(wet)
    for o in [L["mane_wet"]] + list(L["mane_wet"].children):
        o.hide_render = not wet


def _blob_or_ellipsoids(name, elements, m, parent):
    from bvid.forest import blob_mesh
    return blob_mesh(name, elements, m, parent)


# ------------------------------------------------------------------- the set

def _polar_disc(name, r, rings, segs, z, m, parent=None):
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    prev = None
    for i in range(1, rings + 1):
        rr = r * i / rings
        ring = [bm.verts.new((rr * math.cos(2 * math.pi * j / segs), rr * math.sin(2 * math.pi * j / segs), 0))
                for j in range(segs)]
        for j in range(segs):
            k = (j + 1) % segs
            if prev is None:
                bm.faces.new((c, ring[j], ring[k]))
            else:
                bm.faces.new((prev[j], ring[j], ring[k], prev[k]))
        prev = ring
    return _mesh_obj(name, bm, m, parent, (POND[0], POND[1], z))


def _water_mat():
    bpy = _bpy()
    m = bpy.data.materials.new("PondWater")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.08, 0.07, 1)
    b.inputs["Metallic"].default_value = 0.65
    b.inputs["Roughness"].default_value = 0.015
    b.inputs["IOR"].default_value = 1.33
    return m


def add_ripple(pond, x, y, t0, amp, fps, life=3.0):
    """A ring ripple from (x, y) (world) starting at t0 s, gone after `life` s."""
    w = pond.modifiers.new(f"ripple{len(pond.modifiers)}", "WAVE")
    w.use_x = w.use_y = True
    w.use_normal = False
    w.start_position_x, w.start_position_y = x - pond.location.x, y - pond.location.y
    w.time_offset = t0 * fps
    w.height = amp
    w.width = 0.09
    w.narrowness = 2.5 / w.width          # Blender's bump: exp(-(x*narrow)^2) over |x| < width
    w.speed = 0.35 / fps * 0.9
    w.lifetime = life * fps * 0.35
    w.damping_time = life * fps * 0.6
    w.falloff_radius = POND_R * 1.2
    return w


def ripple_height(pond, scene, frame):
    """Largest |dz| of the evaluated pond surface at this frame."""
    bpy = _bpy()
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    me = pond.evaluated_get(dg).to_mesh()
    h = max(abs(v.co.z) for v in me.vertices)
    pond.evaluated_get(dg).to_mesh_clear()
    return h


def savanna_lights(scene):
    bpy = _bpy()
    w = bpy.data.worlds.new("SavannaSky")
    scene.world = w
    w.use_nodes = True
    sky = w.node_tree.nodes.new("ShaderNodeTexSky")
    sky.sun_elevation, sky.sun_rotation = math.radians(14), math.radians(150)
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0])
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.15
    for nm, kind, energy, col, loc, rot, size in (
            ("Sun", "SUN", 7.0, (1.0, 0.75, 0.48), (0, 0, 5), (math.radians(64), 0, math.radians(-125)), 3),
            ("Key", "AREA", 45, (1.0, 0.84, 0.62), (1.6, -2.0, 1.8), None, 1.2),
            ("Fill", "AREA", 35, (0.75, 0.85, 1.0), (-1.8, -1.6, 1.4), None, 2.0)):
        d = bpy.data.lights.new(nm, kind)
        d.energy, d.color = energy, col
        if kind == "SUN":
            d.angle = math.radians(size)
        else:
            d.size = size
        o = bpy.data.objects.new(nm, d)
        scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = rot if rot else \
            (_V(-0.8, 0, 0.35) - _V(*loc)).to_track_quat("-Z", "Y").to_euler()


def _backdrop_mat():
    bpy = _bpy()
    m = bpy.data.materials.new("SavannaHaze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.95, 0.62, 0.3, 1)        # warm horizon
    ramp.color_ramp.elements[1].color = (0.55, 0.68, 0.85, 1)       # soft blue above
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def savanna_set(scene, rng):
    """A small round pond with reeds and a hiding rock, golden grass, an acacia."""
    bpy = _bpy()
    film_settings(scene)
    savanna_lights(scene)

    pond = _polar_disc("Pond", POND_R + 0.08, 90, 128, POND_Z, _water_mat())
    _polar_disc("PondBed", POND_R + 0.1, 6, 48, -0.3, mat("PondBed", (0.03, 0.035, 0.02), 0.9))

    # ground: flat at z = 0 with a bowl for the pond and a soft muddy bank
    dirt = mat("Dirt", (0.32, 0.2, 0.09), 0.95)
    bm = bmesh.new()
    rings, segs = 80, 128
    rad = [POND_R - 0.06 + (i / rings) ** 2 * 22 for i in range(rings + 1)]
    grid = []
    for rr in rad:
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            d = rr - POND_R
            z = 0.0 if d > 0.12 else -0.08 + 0.08 * _smooth((d + 0.06) / 0.18)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        grid.append(ring)
    for i in range(rings):
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][k], grid[i][k]))
    ground = _mesh_obj("Ground", bm, dirt, None, (POND[0], POND[1], 0))
    _groups(ground, lambda p: {"grass": _ramp(math.hypot(p.x, p.y), POND_R + 0.15, POND_R + 0.5)
                               * (1 if math.hypot(p.x, p.y) < 6 else 0)})
    fur(ground, "Grass", "grass", 30000, 0.16, hair_mat("HGrass", (0.25, 0.17, 0.05), (0.85, 0.66, 0.3), rand=0.4),
        down=0.0, normal=1.0, kids=10, clump=0.1, rough=0.03, thick=0.0025)

    # reeds round the far side of the pond
    reed_m = mat("Reed", (0.2, 0.25, 0.06), 0.7)
    for i in range(46):
        a = rng.uniform(0.35, 2.75) if i < 34 else rng.uniform(3.8, 5.2)
        r = POND_R + rng.uniform(-0.02, 0.1)
        h = rng.uniform(0.25, 0.55)
        cone(f"Reed{i}", 0.008, 0.001, h, reed_m, None, (r * math.cos(a), r * math.sin(a), -0.03),
             rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0))

    # the hiding rock
    rock_m = mat("Rock", (0.3, 0.25, 0.2), 0.85)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    from mathutils import noise
    for v in bm.verts:
        n = 1 + 0.12 * noise.noise(v.co * 2.2) + 0.05 * noise.noise(v.co * 6)
        v.co.x *= 0.5 * n
        v.co.y *= 0.42 * n
        v.co.z *= ROCK_TOP * n
    rock = _mesh_obj("Rock", bm, rock_m, None, (ROCK[0], ROCK[1], 0.0))
    lo = min(v.co.z for v in rock.data.vertices)
    hi = max(v.co.z for v in rock.data.vertices)
    rock.location.z = -0.08
    rock.scale.z = (ROCK_TOP + 0.08) / hi

    # an acacia far back: trunk and a flat crown of tiny leaves
    bark = mat("AcaciaBark", (0.12, 0.08, 0.05), 0.9)
    tree = pivot("Acacia", None, (2.6, 5.5, 0))
    cone("AcaciaTrunk", 0.12, 0.07, 2.6, bark, tree, rot=(0, 0.12, 0))
    for k, (dx, dz) in enumerate(((-0.6, 2.4), (0.5, 2.5))):
        cone(f"AcaciaLimb{k}", 0.06, 0.03, 1.0, bark, tree, (0.3, 0, 2.0), rot=(0, dx, 0))
    core = mat("AcaciaCore", (0.05, 0.08, 0.02), 0.9)
    proto = leaf("AcaciaLeafProto", 0.06)
    proto.location = (0, 0, -50)
    for k in range(3):
        cr = ellipsoid(f"AcaciaCrown{k}", (1.3 - 0.3 * k, 1.0, 0.28), core, tree,
                       (0.3 + rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3), 2.85 + 0.15 * k), segs=24)
        cr.modifiers.new("leaves", "PARTICLE_SYSTEM")
        s = cr.particle_systems[-1].settings
        s.type, s.count, s.hair_length = "HAIR", 1500, 1.0
        s.render_type, s.instance_object = "OBJECT", proto
        s.particle_size, s.size_random = 1.2, 0.5
        s.use_rotations, s.rotation_mode = True, "NOR"
        s.phase_factor_random, s.rotation_factor_random = 2.0, 0.6

    # particle hair off in the viewport keeps frame_set fast
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type == "PARTICLE_SYSTEM":
                md.show_viewport = False
    return dict(pond=pond, rock=rock, ground=ground, tree=tree)


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)
