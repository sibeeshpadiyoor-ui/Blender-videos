"""Night Owl (Wondoodle Ep 8) cast and set, in the feathered film style.

Hoot the owl and Rat-a-tat the woodpecker have real strand feathers
(particle hair, one hair system per colour region, regions chosen by
vertex-group density) and are rendered in Cycles with warm golden-hour
light, like the user's reference video and the approved Canva pictures.

Builders face +X and put the root at the foot contact. Parts sit on pivots
so the story can squash, puff, turn, flap and drum them; fur hides joins.
"""
import math

import bmesh

from bvid import toon as T

# ------------------------------------------------------------------ the tree
TRUNK_R = 0.45
HOLLOW = (0.0, -TRUNK_R + 0.12, 1.45)      # owl's feet in the hollow
HOLLOW_SIZE = (0.2, 0.3)                  # half width, half height of the opening
BRANCH_Z = HOLLOW[2]                      # branch top height
BRANCH_X = (TRUNK_R - 0.05, 1.75)         # branch from the trunk side to its tip
BRANCH_R = (0.07, 0.07)                   # even thickness, so its top is flat at BRANCH_Z
_A = math.radians(85)                     # where Rat-a-tat clings: on the +X side, seen in profile
RAT_CLING = (TRUNK_R * math.sin(_A), -TRUNK_R * math.cos(_A), HOLLOW[2] + 0.62)

# ------------------------------------------------------------------ the birds
OWL_EYE_R = 0.05
OWL_FACE_HALF = 0.13                      # half width of the face disc
OWL_NECK = (0.0, 0.0, 0.29)               # head pivot (owl local, facing -Y)
RAT_HEAD_R = 0.034
RAT_EYE_R = 0.009

BROWN = (0.1, 0.05, 0.02)
BROWN_T = (0.32, 0.17, 0.07)
DARK = (0.05, 0.025, 0.01)
DARK_T = (0.24, 0.13, 0.05)
CREAM = (0.55, 0.42, 0.28)
CREAM_T = (0.85, 0.75, 0.6)
AMBER = (1.0, 0.55, 0.06)
INK = (0.012, 0.012, 0.014)
SNOW = (0.62, 0.6, 0.56)
SNOW_T = (0.9, 0.89, 0.86)
RED = (0.5, 0.02, 0.01)
RED_T = (0.85, 0.06, 0.03)


def _bpy():
    import bpy
    return bpy


def _V(*a):
    from mathutils import Vector
    return Vector(a)


# ----------------------------------------------------------------- materials
_mats = {}


def _cached(name, make):
    m = _mats.get(name)
    try:
        if m is not None:
            m.name                          # raises if a scene reset removed it
            return m
    except ReferenceError:
        pass
    m = _mats[name] = make()
    return m


def mat(name, color, rough=0.5, sheen=0.0, coat=0.0, emit=0.0):
    def make():
        m = _bpy().data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Coat Weight"].default_value = coat
        if emit:
            b.inputs["Emission Color"].default_value = (*color, 1)
            b.inputs["Emission Strength"].default_value = emit
        return m
    return _cached(name, make)


def hair_mat(name, root, tip, rough=0.35, rand=0.15):
    """Strand colour from root to tip, with a little per-strand variation."""
    def make():
        m = _bpy().data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
        h.parametrization = "COLOR"
        info = nt.nodes.new("ShaderNodeHairInfo")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*root, 1)
        ramp.color_ramp.elements[1].color = (*tip, 1)
        var = nt.nodes.new("ShaderNodeValToRGB")
        var.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = rand
        nt.links.new(info.outputs["Intercept"], ramp.inputs["Fac"])
        nt.links.new(info.outputs["Random"], var.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
        nt.links.new(var.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], h.inputs["Color"])
        h.inputs["Roughness"].default_value = rough
        h.inputs["Coat"].default_value = 0.0
        nt.links.new(h.outputs[0], out.inputs[0])
        return m
    return _cached(name, make)


# ------------------------------------------------------------------ geometry

def _link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    _bpy().context.scene.collection.objects.link(o)
    return T.place(o, parent, loc, rot)


def pivot(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    return T.pivot(name, parent, loc, rot)


def _mesh_obj(name, bm, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    bpy = _bpy()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    if m is not None:
        me.materials.append(m)
    return _link(o, parent, loc, rot)


def ellipsoid(name, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=40):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1)
    for v in bm.verts:
        v.co.x *= r[0]
        v.co.y *= r[1]
        v.co.z *= r[2]
    return _mesh_obj(name, bm, m, parent, loc, rot)


def cone(name, r0, r1, length, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A cone along +Z from its base (z=0) to its tip (z=length)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r0, radius2=r1, depth=length)
    for v in bm.verts:
        v.co.z += length / 2
    o = _mesh_obj(name, bm, m, parent, loc, rot)
    o.modifiers.new("smooth", "SUBSURF").levels = 2
    return o


def blob_mesh(name, elements, m, parent=None, loc=(0, 0, 0)):
    """Melt ellipsoids (centre, radii) into one soft skin mesh via metaballs."""
    bpy = _bpy()
    mb = bpy.data.metaballs.new(name + "MB")
    mb.resolution = mb.render_resolution = 0.01
    mbo = bpy.data.objects.new(name + "MB", mb)
    bpy.context.scene.collection.objects.link(mbo)
    for c, r in elements:
        e = mb.elements.new()
        e.type, e.co, e.radius = "ELLIPSOID", c, 0.6
        e.size_x, e.size_y, e.size_z = (ri / 0.6 * 1.75 for ri in r)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg))
    bpy.data.objects.remove(mbo)
    bpy.data.metaballs.remove(mb)
    me.name = name
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    me.materials.append(m)
    return _link(o, parent, loc)


def fur(ob, name, group, count, length, m, down=-0.6, normal=0.5, kids=12,
        clump=0.3, rough=0.004, thick=0.0012):
    """Add one hair system to ob, dense where vertex group `group` is."""
    ob.data.materials.append(m)
    ob.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = ob.particle_systems[-1]
    if group:
        ps.vertex_group_density = group
    s = ps.settings
    s.name = name
    s.type, s.count = "HAIR", count
    s.use_advanced_hair = True
    s.normal_factor, s.object_align_factor[2] = normal, 0.0
    s.hair_length = length
    unit = s.normal_factor / length              # factor per metre of hair
    k = math.hypot(normal, down)
    s.normal_factor = unit * length * normal / k
    s.object_align_factor[2] = unit * length * down / k
    s.material = len(ob.data.materials)
    s.child_type, s.rendered_child_count, s.child_percent = "INTERPOLATED", kids, 3
    s.clump_factor, s.roughness_1, s.roughness_endpoint = clump, rough, rough * 0.6
    s.root_radius, s.tip_radius, s.radius_scale = 0.6, 0.05, thick
    s.display_step, s.render_step, s.use_hair_bspline = 2, 4, True
    s.emit_from, s.use_emit_random = "FACE", True
    return s


def _groups(ob, weigh):
    """weigh(co) -> {group: weight}; builds the vertex groups."""
    gs = {}
    for v in ob.data.vertices:
        for k, w in weigh(v.co).items():
            if k not in gs:
                gs[k] = ob.vertex_groups.new(name=k)
            if w > 0:
                gs[k].add([v.index], min(1.0, w), "REPLACE")
    return gs


def _ramp(x, a, b):
    return max(0.0, min(1.0, (x - a) / (b - a)))


# ----------------------------------------------------------------------- owl

def owl(name="Hoot"):
    """Round fluffy brown owl, 0.45 m tall. Local build faces -Y; the
    `orient` pivot turns it to face +X."""
    from mathutils import noise
    V = _V
    root = pivot(name)
    orient = pivot(name + "Orient", root, rot=(0, 0, math.pi / 2))
    body = pivot(name + "Body", orient)                       # squash / puff about the feet
    skin = mat(name + "Skin", (0.2, 0.11, 0.05), 0.9)

    trunk = blob_mesh(name + "Torso", [((0, 0, 0.17), (0.15, 0.13, 0.17)),
                                       ((0, 0.02, 0.07), (0.12, 0.11, 0.08))], skin, body)

    def torso_w(p):
        belly = _ramp(0.11 - abs(p.x), 0, 0.03) if p.y < -0.05 and 0.02 < p.z < 0.3 else 0.0
        fleck = belly if noise.noise(p * 60) > 0.25 else 0.0
        return {"brown": 1 - belly, "belly": belly, "fleck": fleck}
    _groups(trunk, torso_w)
    fur(trunk, "OwlBrown", "brown", 5000, 0.03, hair_mat("HOwlBrown", BROWN, BROWN_T))
    fur(trunk, "OwlBelly", "belly", 5000, 0.026, hair_mat("HOwlBelly", CREAM, CREAM_T), down=-0.7)
    fur(trunk, "OwlFleck", "fleck", 900, 0.03, hair_mat("HOwlFleck", DARK, (0.14, 0.07, 0.03)),
        down=-0.7, clump=0.8)

    head = pivot(name + "Head", body, OWL_NECK)
    hm = blob_mesh(name + "HeadSkin", [((0, -0.01, 0.08), (0.145, 0.13, 0.12))], skin, head)
    eyes_c = [V(s * 0.058, -0.112, 0.095) for s in (-1, 1)]

    def head_w(p):
        if min((p - e).length for e in eyes_c) < OWL_EYE_R + 0.008:
            return {}
        face = 0.0
        if p.y < -0.04 and p.z > 0.0:
            for e in eyes_c:
                d = V(p.x - e.x, 0, p.z - e.z).length
                face = max(face, _ramp(0.085 - d, 0, 0.02))
        return {"face": face, "hbrown": 1 - face}
    _groups(hm, head_w)
    fur(hm, "OwlHead", "hbrown", 3500, 0.026, hair_mat("HOwlBrown", BROWN, BROWN_T))
    fur(hm, "OwlFace", "face", 4000, 0.016, hair_mat("HOwlFace", CREAM, CREAM_T), down=0.0, normal=0.9)

    iris_m = mat("OwlIris", AMBER, 0.05, coat=1.0)
    ink = mat("BirdPupil", INK, 0.05, coat=1.0)
    lid_m = mat("OwlLid", (0.07, 0.035, 0.015), 0.8, sheen=1.0)
    eyes, pupils, lids, brows = [], [], [], []
    for i, e in enumerate(eyes_c):
        s = -1 if i == 0 else 1
        ep = pivot(f"{name}Eye{'LR'[i]}", head, e)
        eyes.append(ellipsoid(f"{name}Iris{'LR'[i]}", (OWL_EYE_R,) * 3, iris_m, ep))
        pp = pivot(f"{name}PupilP{'LR'[i]}", ep, (0.004 * s, -0.04, 0))
        ellipsoid(f"{name}Pupil{'LR'[i]}", (OWL_EYE_R * 0.62,) * 3, ink, pp, (0, 0, 0)).scale = (1.0, 0.45, 1.0)
        pupils.append(pp)
        # upper lid: a feathered shell over the top of the eye; rot X closes it
        lp = pivot(f"{name}Lid{'LR'[i]}", ep, rot=(math.radians(14), math.radians(16 * s), 0))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=OWL_EYE_R * 1.08)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < OWL_EYE_R * 0.05], context="VERTS")
        lo = _mesh_obj(f"{name}LidShell{'LR'[i]}", bm, lid_m, lp)
        fur(lo, f"OwlLid{'LR'[i]}", None, 1500, 0.008, hair_mat("HOwlLid", (0.16, 0.09, 0.04), (0.45, 0.3, 0.16)),
            down=0.0, normal=1.0, kids=6, thick=0.0009)
        lids.append(lp)
        # brow: a little ridge of dark feathers above the eye that tilts with the mood
        bp = pivot(f"{name}Brow{'LR'[i]}", head, e + V(0, 0.005, OWL_EYE_R * 1.05))
        bo = ellipsoid(f"{name}BrowSkin{'LR'[i]}", (0.04, 0.015, 0.012), lid_m, bp)
        fur(bo, f"OwlBrow{'LR'[i]}", None, 600, 0.012, hair_mat("HOwlBrow", DARK, BROWN_T),
            down=0.3, normal=0.8, kids=6, thick=0.0009)
        brows.append(bp)

    beak_m = mat("OwlBeak", (0.55, 0.5, 0.38), 0.35, coat=0.3)
    beak_top = pivot(name + "BeakTop", head, (0, -0.138, 0.06))
    cone(name + "BeakUpper", 0.02, 0.002, 0.045, beak_m, beak_top, rot=(math.radians(200), 0, 0))
    beak_low = pivot(name + "BeakLow", head, (0, -0.128, 0.042))      # rot X opens it
    cone(name + "BeakLower", 0.014, 0.002, 0.025, beak_m, beak_low, rot=(math.radians(160), 0, 0))
    mouth = ellipsoid(name + "Mouth", (0.016, 0.012, 0.01), mat("OwlMouth", (0.25, 0.04, 0.04), 0.6),
                      head, (0, -0.125, 0.045))
    mouth.hide_render = False

    tufts = []
    for s in (-1, 1):
        tp = pivot(f"{name}Tuft{'LR'[(s + 1) // 2]}", head, (s * 0.085, -0.01, 0.15),
                   rot=(0, s * 0.35, 0))
        tm = cone(f"{name}TuftSkin{'LR'[(s + 1) // 2]}", 0.025, 0.006, 0.05, skin, tp)
        fur(tm, f"OwlTuft{'LR'[(s + 1) // 2]}", None, 400, 0.03, hair_mat("HOwlBrown", BROWN, BROWN_T),
            down=0.8, normal=0.6, clump=0.5, rough=0.008)
        tufts.append(tp)

    wings = []
    for s in (-1, 1):
        wp = pivot(f"{name}Wing{'LR'[(s + 1) // 2]}", body, (s * 0.13, 0.015, 0.29))   # shoulder; rot Y lifts
        wm = ellipsoid(f"{name}WingSkin{'LR'[(s + 1) // 2]}", (0.035, 0.1, 0.14), skin, wp,
                       (s * 0.005, 0, -0.11), rot=(math.radians(-12), math.radians(-8 * s), 0))
        fur(wm, f"OwlWing{'LR'[(s + 1) // 2]}", None, 2500, 0.03, hair_mat("HOwlWing", DARK, DARK_T),
            down=-0.95, normal=0.3, clump=0.7, thick=0.0016, kids=10)
        wings.append(wp)

    tail = pivot(name + "Tail", body, (0, 0.1, 0.09), rot=(math.radians(-30), 0, 0))
    tm = ellipsoid(name + "TailSkin", (0.06, 0.02, 0.05), skin, tail, (0, 0.01, -0.03))
    fur(tm, "OwlTail", None, 800, 0.03, hair_mat("HOwlWing", DARK, DARK_T), down=-0.9, normal=0.3, clump=0.7)

    toe_m = mat("OwlToes", (0.75, 0.62, 0.3), 0.5)
    feet = []
    for s in (-1, 1):
        fp = pivot(f"{name}Foot{'LR'[(s + 1) // 2]}", orient, (s * 0.05, -0.05, 0.0))
        for k in (-1, 0, 1):
            ellipsoid(f"{name}Toe{'LR'[(s + 1) // 2]}{k + 1}", (0.0096, 0.024, 0.0096), toe_m, fp,
                      (k * 0.016, -(0.012 if k == 0 else 0), 0.004), rot=(math.radians(35), 0, k * 0.4))
        feet.append(fp)

    return dict(root=root, orient=orient, body=body, head=head, face_disc=hm, tufts=tufts,
                eyes=eyes, lids=lids, brows=brows, pupils=pupils, beak_top=beak_top,
                beak_low=beak_low, wings=wings, feet=feet, tail=tail, torso=trunk)


# ---------------------------------------------------------------- woodpecker

def woodpecker(name="Rat"):
    """Small black-and-white woodpecker with a red cap, ~0.22 m tall when
    clinging. +X is towards the bark he clings to; root at his feet."""
    from mathutils import noise
    V = _V
    root = pivot(name)
    body = pivot(name + "Body", root, (-0.05, 0, 0.0))
    skin = mat(name + "Skin", (0.05, 0.05, 0.05), 0.9)
    bm = blob_mesh(name + "Torso", [((0, 0, 0.07), (0.04, 0.034, 0.075)),
                                    ((0.005, 0, 0.12), (0.028, 0.026, 0.03))], skin, body)

    def body_w(p):
        belly = _ramp(p.x, -0.005, 0.015)
        back = 1 - belly
        bar = back if (math.sin(p.z * 140) > 0.6 and abs(p.y) > 0.02 and p.x < -0.02) else 0.0
        return {"rback": back - bar, "rbar": bar, "rbelly": belly}
    _groups(bm, body_w)
    fur(bm, "RatBack", "rback", 4000, 0.007, hair_mat("HRatBlack", INK, (0.025, 0.025, 0.03), rough=0.55), down=-0.9, kids=10,
        thick=0.0008)
    fur(bm, "RatBar", "rbar", 1500, 0.007, hair_mat("HRatWhite", SNOW, SNOW_T), down=-0.9, kids=10, thick=0.0008)
    fur(bm, "RatBelly", "rbelly", 4000, 0.007, hair_mat("HRatWhite", SNOW, SNOW_T), down=-0.8, kids=10,
        thick=0.0008)

    neck = pivot(name + "Neck", body, (0.005, 0, 0.125), rot=(0, -0.35, 0))   # rot Y drums the beak on the bark
    head = pivot(name + "Head", neck, (0.0, 0, 0.04))
    hm = ellipsoid(name + "HeadSkin", (RAT_HEAD_R, RAT_HEAD_R * 0.9, RAT_HEAD_R), skin, head)

    def head_w(p):
        cap = _ramp(p.z, 0.006, 0.014)
        stripe = (1 - cap) * (1.0 if abs(p.z + 0.002) < 0.004 and p.x < 0.02 else 0.0)
        white = max(0.0, 1 - cap - stripe)
        return {"cap": cap, "stripe": stripe, "white": white}
    _groups(hm, head_w)
    fur(hm, "RatCap", "cap", 1200, 0.008, hair_mat("HRatRed", RED, RED_T), down=-0.2, normal=0.9, kids=10,
        thick=0.0008)
    fur(hm, "RatStripe", "stripe", 500, 0.007, hair_mat("HRatBlack", INK, (0.025, 0.025, 0.03), rough=0.55), down=-0.2,
        normal=0.9, kids=8, thick=0.0007)
    fur(hm, "RatFace", "white", 2000, 0.005, hair_mat("HRatWhite", SNOW, SNOW_T), down=-0.2, normal=0.9,
        kids=8, thick=0.0007)
    cap = hm

    beak_m = mat("RatBeak", (0.3, 0.3, 0.32), 0.3, coat=0.4)
    beak = cone(name + "Beak", 0.008, 0.0012, 0.045, beak_m, head, (RAT_HEAD_R * 0.8, 0, -0.002),
                rot=(0, math.pi / 2, 0))
    eye_m = mat("RatEye", INK, 0.05, coat=1.0)
    lid_m = mat("RatLid", (0.04, 0.04, 0.045), 0.8, sheen=0.6)
    eyes, lids, pupils = [], [], []
    for i, s in enumerate((-1, 1)):
        ep = pivot(f"{name}Eye{'LR'[i]}", head, (0.008, s * RAT_HEAD_R * 0.78, 0.005))
        eyes.append(ellipsoid(f"{name}EyeBall{'LR'[i]}", (RAT_EYE_R,) * 3, eye_m, ep))
        pp = pivot(f"{name}Glint{'LR'[i]}", ep, (0.002, s * RAT_EYE_R * 0.8, 0.003))
        ellipsoid(f"{name}GlintDot{'LR'[i]}", (0.0018,) * 3, mat("RatGlint", (1, 1, 1), 0.2, emit=2.0), pp)
        pupils.append(pp)
        lp = pivot(f"{name}Lid{'LR'[i]}", ep, rot=(0, -0.9, 0))    # rot Y closes it (towards +0.6)
        b2 = bmesh.new()
        bmesh.ops.create_uvsphere(b2, u_segments=24, v_segments=12, radius=RAT_EYE_R * 1.15)
        bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.co.z < 0], context="VERTS")
        _mesh_obj(f"{name}LidShell{'LR'[i]}", b2, lid_m, lp, rot=(s * math.pi / 2, 0, 0))
        lids.append(lp)

    wings = []
    for i, s in enumerate((-1, 1)):
        wp = pivot(f"{name}Wing{'LR'[i]}", body, (-0.012, s * 0.036, 0.11))
        wm = ellipsoid(f"{name}WingSkin{'LR'[i]}", (0.02, 0.006, 0.065), skin, wp, (0, -s * 0.004, -0.055),
                       rot=(0, -0.15, 0))
        _groups(wm, lambda p: {"wb": 1.0, "ww": 1.0 if (math.sin(p.z * 180) > 0.7 and abs(p.y) > 0.003) else 0.0})
        fur(wm, f"RatWing{'LR'[i]}", "wb", 1500, 0.008, hair_mat("HRatBlack", INK, (0.025, 0.025, 0.03), rough=0.55),
            down=-0.95, normal=0.25, kids=8, clump=0.6, thick=0.0009)
        fur(wm, f"RatWingBar{'LR'[i]}", "ww", 700, 0.008, hair_mat("HRatWhite", SNOW, SNOW_T),
            down=-0.95, normal=0.25, kids=8, clump=0.6, thick=0.0009)
        wings.append(wp)

    tail = pivot(name + "Tail", body, (-0.01, 0, 0.005), rot=(0, -0.35, 0))   # braces on the bark
    tm = cone(name + "TailSkin", 0.016, 0.004, 0.075, skin, tail, rot=(math.pi, 0, 0))
    fur(tm, "RatTail", None, 600, 0.02, hair_mat("HRatBlack", INK, (0.025, 0.025, 0.03), rough=0.55),
        down=-1.0, normal=0.2, kids=8, clump=0.8, thick=0.0012)

    toe_m = mat("RatToes", (0.25, 0.24, 0.24), 0.5)
    feet = pivot(name + "Feet", root)
    for i, s in enumerate((-1, 1)):
        for k in (-1, 1):
            ellipsoid(f"{name}Toe{i}{k}", (0.012, 0.004, 0.004), toe_m, feet,
                      (-0.006, s * 0.012, k * 0.008), rot=(0, k * 0.5, 0))

    return dict(root=root, body=body, neck=neck, head=head, cap=cap, beak=beak, eyes=eyes,
                lids=lids, pupils=pupils, wings=wings, tail=tail, feet=feet, torso=bm)


# ---------------------------------------------------------------------- leaf

def _leaf_mat():
    def make():
        bpy = _bpy()
        m = bpy.data.materials.new("ForestLeaf")
        m.use_nodes = True
        m.use_backface_culling = False
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.2, 0.42, 0.06, 1)
        b.inputs["Roughness"].default_value = 0.55
        b.inputs["Sheen Weight"].default_value = 0.3
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        tr.inputs["Color"].default_value = (0.55, 0.75, 0.12, 1)
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = 0.5
        nt.links.new(b.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
        return m
    return _cached("ForestLeaf", make)


def leaf(name, size, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A big oval leaf along +X from its stem (origin), `size` long."""
    bm = bmesh.new()
    n = 10
    verts = [bm.verts.new((0, 0, 0))]
    for i in range(1, n):
        u = i / n
        w = 0.3 * size * math.sin(math.pi * u) ** 0.8
        bend = 0.08 * size * u * u
        verts.append(bm.verts.new((u * size, w, -bend)))
    tip = bm.verts.new((size, 0, -0.08 * size))
    for i in range(n - 1, 0, -1):
        u = i / n
        w = 0.3 * size * math.sin(math.pi * u) ** 0.8
        verts.append(bm.verts.new((u * size, -w, -0.08 * size * u * u)))
    mid = [bm.verts.new((u * size, 0, 0.02 * size - 0.08 * size * u * u)) for u in [i / n for i in range(1, n)]]
    ring = verts[:n] + [tip] + verts[n:]
    for i in range(1, n - 1):
        bm.faces.new((ring[i], ring[i + 1], mid[i], mid[i - 1]))
        bm.faces.new((ring[-i], mid[i - 1], mid[i], ring[-i - 1]))
    bm.faces.new((ring[0], ring[1], mid[0]))
    bm.faces.new((ring[0], mid[0], ring[-1]))
    bm.faces.new((ring[n - 1], tip, mid[n - 2]))
    bm.faces.new((tip, ring[n + 1], mid[n - 2]))
    o = _mesh_obj(name, bm, _leaf_mat(), parent, loc, rot)
    o.modifiers.new("smooth", "SUBSURF").levels = 1
    return o


# ----------------------------------------------------------------------- set

def _bark_mat():
    def make():
        bpy = _bpy()
        m = bpy.data.materials.new("Bark")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (7, 7, 1.2)
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 7
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 28
        nz.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(vor.outputs["Distance"], mul.inputs[0])
        nt.links.new(nz.outputs["Fac"], mul.inputs[1])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.07, 0.045, 0.03, 1)
        ramp.color_ramp.elements[1].color = (0.4, 0.29, 0.19, 1)
        nt.links.new(mul.outputs[0], ramp.inputs["Fac"])
        # moss on the upward faces
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        mn = nt.nodes.new("ShaderNodeTexNoise")
        mn.inputs["Scale"].default_value = 6
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        nt.links.new(sep.outputs["Z"], mm.inputs[0])
        nt.links.new(mn.outputs["Fac"], mm.inputs[1])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.4
        mr.inputs["From Max"].default_value = 0.55
        nt.links.new(mm.outputs[0], mr.inputs["Value"])
        col = nt.nodes.new("ShaderNodeMix")
        col.data_type = "RGBA"
        col.inputs["B"].default_value = (0.22, 0.38, 0.07, 1)
        nt.links.new(mr.outputs["Result"], col.inputs["Factor"])
        nt.links.new(ramp.outputs["Color"], col.inputs["A"])
        nt.links.new(col.outputs["Result"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.6
        nt.links.new(mul.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        return m
    return _cached("Bark", make)


def _backdrop_mat():
    def make():
        bpy = _bpy()
        m = bpy.data.materials.new("Backdrop")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        rp = nt.nodes.new("ShaderNodeValToRGB")
        e = rp.color_ramp.elements
        e[0].color, e[0].position = (0.12, 0.16, 0.05, 1), 0.25
        e[1].color, e[1].position = (1.0, 0.62, 0.25, 1), 0.6
        e3 = e.new(0.95)
        e3.color = (0.75, 0.85, 0.95, 1)
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = 0.9
        nt.links.new(em.outputs[0], out.inputs[0])
        return m
    return _cached("Backdrop", make)


def film_settings(scene, samples=32):
    """Cycles film look: denoised, AgX, warm exposure, persistent data."""
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -1.6
    scene.render.film_transparent = False


def forest_lights(scene):
    bpy = _bpy()
    w = bpy.data.worlds.new("ForestSky")
    scene.world = w
    w.use_nodes = True
    sky = w.node_tree.nodes.new("ShaderNodeTexSky")
    sky.sun_elevation, sky.sun_rotation = math.radians(9), math.radians(200)
    w.node_tree.links.new(sky.outputs[0], w.node_tree.nodes["Background"].inputs[0])
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.12
    for nm, kind, energy, col, loc, rot, size in (
            ("Sun", "SUN", 6.0, (1.0, 0.72, 0.45), (0, 0, 5), (math.radians(72), 0, math.radians(-150)), 3),
            ("Key", "AREA", 30, (1.0, 0.82, 0.6), (1.2, -1.6, 2.3), None, 0.9),
            ("Fill", "AREA", 40, (0.75, 0.85, 1.0), (-1.0, -2.0, 1.9), None, 2.0)):
        d = bpy.data.lights.new(nm, kind)
        d.energy, d.color = energy, col
        if kind == "SUN":
            d.angle = math.radians(size)
        else:
            d.size = size
        o = bpy.data.objects.new(nm, d)
        scene.collection.objects.link(o)
        o.location = loc
        if rot:
            o.rotation_euler = rot
        else:
            o.rotation_euler = (_V(0.4, -0.2, HOLLOW[2] + 0.1) - _V(*loc)).to_track_quat("-Z", "Y").to_euler()


def forest_set(scene, rng):
    """One big oak with a hollow and a long branch, in a sunlit forest."""
    bpy = _bpy()
    film_settings(scene)
    forest_lights(scene)
    bark = _bark_mat()
    tree = pivot("Tree")                       # shake pivot over the whole oak

    # trunk with a real hollow cut into its front
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=72, radius1=TRUNK_R, radius2=TRUNK_R,
                          depth=6.0)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1],
                              cuts=24)
    for v in bm.verts:
        v.co.z += 3.0 - 0.3
        r = math.hypot(v.co.x, v.co.y)
        if r > 0 and v.co.z < 0.8:         # flared roots
            k = 1 + 0.35 * (0.8 - v.co.z) * (1 + 0.5 * math.sin(5 * math.atan2(v.co.y, v.co.x)))
            v.co.x *= k
            v.co.y *= k
    trunk = _mesh_obj("Trunk", bm, bark, tree)
    hx, hz = HOLLOW_SIZE
    cutter = ellipsoid("HollowCut", (hx, 0.32, hz), None, None, (0, -TRUNK_R, HOLLOW[2] + hz - 0.02))
    mod = trunk.modifiers.new("hollow", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter, "DIFFERENCE", "EXACT"
    bpy.context.view_layer.objects.active = trunk
    bpy.ops.object.modifier_apply(modifier="hollow")
    bpy.data.objects.remove(cutter)
    # the back half of an ellipsoid, facing inwards: the dark inside of the hollow
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1)
    for v in bm.verts:
        v.co.x *= hx * 0.98
        v.co.y *= 0.3
        v.co.z *= hz * 0.98
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.01], context="VERTS")
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    inside = _mesh_obj("HollowInside", bm, mat("HollowDark", (0.03, 0.018, 0.01), 0.95), tree,
                       (0, -TRUNK_R + 0.02, HOLLOW[2] + hz - 0.02))
    lip = bpy.data.objects.new("HollowLip", bpy.data.meshes.new("HollowLip"))
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=1)
    bm.to_mesh(lip.data)
    bm.free()
    _link(lip, tree, (0, -TRUNK_R * 0.97, HOLLOW[2] + hz - 0.02), (math.pi / 2, 0, 0))
    lip.scale = (hx * 1.02, hz * 1.02, 1)
    lip.data.materials.append(bark)
    lip.modifiers.new("skin", "SKIN")
    for v in lip.data.skin_vertices[0].data:
        v.radius = (0.035, 0.035)
    lip.modifiers.new("smooth", "SUBSURF").levels = 2

    # the long branch out to +X, its top at BRANCH_Z
    x0, x1 = BRANCH_X
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=BRANCH_R[0], radius2=BRANCH_R[1],
                          depth=x1 - x0 + 0.25)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5],
                              cuts=16)
    for v in bm.verts:
        u = (v.co.z + (x1 - x0 + 0.25) / 2) / (x1 - x0 + 0.25)
        v.co.y += 0.03 * math.sin(u * 5)
    branch = _mesh_obj("Branch", bm, bark, tree, ((x0 - 0.25 + x1) / 2, -0.06, BRANCH_Z - 0.0),
                       (0, math.pi / 2, 0))
    # put its top surface at BRANCH_Z: the cone's axis runs along X now
    branch.location.z = BRANCH_Z - (BRANCH_R[0] + BRANCH_R[1]) / 2

    # canopy: leaf clusters (a dark core covered by instanced leaves) on one shake pivot
    canopy = pivot("Canopy", tree, (0, 0, HOLLOW[2] + 1.4))
    core = mat("LeafCore", (0.02, 0.05, 0.01), 0.9)
    proto = leaf("LeafProto", 0.1)
    proto.location = (0, 0, -50)
    for i in range(16):
        r = rng.uniform(0.3, 0.6)
        c = (rng.uniform(-1.4, 2.0), rng.uniform(-0.6, 0.9), rng.uniform(-0.2, 0.9))
        b = ellipsoid(f"LeafCluster{i}", (r, r, r * 0.7), core, canopy, c, segs=24)
        b.modifiers.new("leaves", "PARTICLE_SYSTEM")
        s = b.particle_systems[-1].settings
        s.type, s.count, s.hair_length = "HAIR", 900, 1.0      # instance scale = size x length
        s.render_type, s.instance_object = "OBJECT", proto
        s.particle_size, s.size_random = 1.3, 0.5
        s.use_rotations, s.rotation_mode = True, "NOR"
        s.phase_factor_random, s.rotation_factor_random = 2.0, 0.6
    # a few twigs of leaves hanging into frame
    for i in range(6):
        leaf(f"HangLeaf{i}", rng.uniform(0.1, 0.14), canopy,
             (rng.uniform(0.8, 1.9), rng.uniform(-0.9, -0.5), rng.uniform(-0.6, -0.4)),
             (rng.uniform(-0.6, 0.6), rng.uniform(0.6, 1.2), rng.uniform(0, 6.28)))

    # far forest: trunks and soft green masses, all blurred by depth of field
    far = mat("FarTrees", (0.3, 0.38, 0.2), 0.9)
    for i in range(12):
        x, y = rng.uniform(-7, 7), rng.uniform(6, 12)
        cyl = bmesh.new()
        bmesh.ops.create_cone(cyl, cap_ends=True, segments=24, radius1=rng.uniform(0.12, 0.25),
                              radius2=0.1, depth=9)
        _mesh_obj(f"FarTrunk{i}", cyl, bark, None, (x, y, 4.0))
        if i < 6:      # leafy crowns high up, far back
            cr = ellipsoid(f"FarCrown{i}", (rng.uniform(1.0, 1.8),) * 2 + (1.0,), core, None,
                           (rng.uniform(-6, 6), rng.uniform(7, 12), rng.uniform(4.0, 6.0)), segs=20)
            cr.modifiers.new("leaves", "PARTICLE_SYSTEM")
            st = cr.particle_systems[-1].settings
            st.type, st.count, st.hair_length = "HAIR", 1500, 1.0
            st.render_type, st.instance_object = "OBJECT", proto
            st.particle_size, st.size_random = 4.0, 0.5
            st.use_rotations, st.rotation_mode = True, "NOR"
            st.phase_factor_random, st.rotation_factor_random = 2.0, 0.6
    ground = ellipsoid("Ground", (20, 20, 0.2), mat("Grass", (0.16, 0.24, 0.06), 0.9), None, (0, 4, -0.2), segs=32)
    bd = bpy.data.objects.new("Backdrop", bpy.data.meshes.new("Backdrop"))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1)
    bm.to_mesh(bd.data)
    bm.free()
    _link(bd, None, (0, 14, 3), (math.pi / 2, 0, 0))
    bd.scale = (40, 18, 1)
    bd.data.materials.append(_backdrop_mat())

    return dict(trunk=trunk, branch=branch, canopy=canopy, hollow=inside, tree=tree, ground=ground)
