"""Who's That?! (Wondoodle Ep 9) cast and set, in the Episode 1 style.

Leo, a young lion (lean teen with a full, dark-tipped brown mane, after the
approved picture), and a small savanna pond whose still water mirrors him.
Episode 1 / Episode 7 style: smooth simple shapes, one soft skin over the
body (simple outlined shapes, like the Ep 1 giraffe and the Ep 6 tiger), painted colours, golden-hour EEVEE light. The pond
mirrors the world by a flipped copy under see-through water; ripples are Blender Wave modifiers.

The lion faces +X; his root sits on the ground under his hips.
"""
import math

import bmesh

from animations import waterhole_ep1 as W
from bvid import toon as T
from bvid.livingroom import _cap

# ------------------------------------------------------------------ the lion
THIGH, SHIN = 0.187, 0.187       # jointed legs, near straight at rest
LEG_LEN = 0.37                   # hip/shoulder pivot to the floor
PAW_DROP = 0.03                  # paw centre above the floor
HIPS = (-0.18, 0.0, 0.42)        # body pivot, above the root
CHEST = (0.2, 0.0, 0.03)         # spine joint, in the hips' frame
FRONT_ROOT = (0.2, 0.0, -0.05)   # shoulders, in the chest's frame
HIP_Z = HIPS[2]
SHOULDER_Z = 0.5                 # top of the shoulders
HEAD_HALF = 0.13                 # half width of the skull
EYE_R = 0.036

GOLD = (0.96, 0.6, 0.22)
CREAM = (1.0, 0.88, 0.68)
MANE = (0.62, 0.28, 0.08)
MANE_TIP = (0.36, 0.16, 0.06)
MANE_WET = (0.3, 0.15, 0.07)
NOSE = (0.55, 0.28, 0.25)
AMBER = (0.95, 0.6, 0.12)
DARK = (0.18, 0.08, 0.04)

# ------------------------------------------------------------------- the set
POND = (0.0, 0.0)
POND_R = 0.9
POND_Z = -0.04
ROCK = (-1.25, 0.55)
ROCK_TOP = 0.55


def _bpy():
    import bpy
    return bpy


def lion(name="Leo"):
    """A lean young lion: one soft golden skin, a cream muzzle and belly,
    amber eyes with lids and brows, and a full brown mane of soft lumps
    with darker tips."""
    fur = T.toon(name + "Fur", GOLD, rough=0.7, sheen=0.4)
    cream = T.toon(name + "Cream", CREAM)
    dark = T.toon(name + "Dark", DARK, rough=1.0, sheen=0.1)
    mane_m = T.toon(name + "Mane", MANE, rough=0.8, sheen=0.5, fuzz=0.3)
    tip_m = T.toon(name + "ManeTip", MANE_TIP, rough=0.85, sheen=0.4, fuzz=0.3)
    wet_m = T.glossy(name + "ManeWet", MANE_WET, rough=0.25, coat=0.6)
    nose_m = T.toon(name + "Nose", NOSE)
    iris = T.glossy(name + "Iris", AMBER, 0.2)
    mouth_m = T.toon(name + "MouthIn", (0.42, 0.1, 0.1))
    tongue_m = T.toon(name + "Tongue", (1.0, 0.5, 0.55))
    tooth = T.toon(name + "Tooth", (1.0, 0.97, 0.92))

    root = T.pivot(name)
    body = T.pivot(name + "Body", root, loc=HIPS)
    chest = T.pivot(name + "Chest", body, loc=CHEST)
    torso = T.ellipsoid(name + "Torso", (0.25, 0.155, 0.16), fur, chest, loc=(0.02, 0, 0.0))
    T.ellipsoid(name + "Belly", (0.2, 0.115, 0.08), cream, chest, loc=(0.0, 0, -0.085), outline=False)
    rump = T.ellipsoid(name + "Rump", (0.14, 0.145, 0.145), fur, body, loc=(-0.02, 0, 0.02))
    legs, knees, paws = {}, {}, {}
    for key, front, y in (("FL", True, 0.075), ("FR", True, -0.075),
                          ("BL", False, 0.08), ("BR", False, -0.08)):
        if front:
            lg = T.pivot(name + "Leg" + key, chest, loc=(FRONT_ROOT[0], y, FRONT_ROOT[2]))
            T.limb(name + "LegFur" + key, 0.055, 0.043, THIGH, fur, lg, outline=False)
            T.ellipsoid(name + "Shoulder" + key, (0.07, 0.06, 0.1), fur, lg, loc=(0.0, 0, -0.03), outline=False)
        else:
            lg = T.pivot(name + "Leg" + key, body, loc=(0.0, y, -0.02))
            T.limb(name + "LegFur" + key, 0.062, 0.043, THIGH, fur, lg, outline=False)
            T.ellipsoid(name + "Haunch" + key, (0.09, 0.065, 0.12), fur, lg, loc=(0.01, 0, -0.04), outline=False)
        kn = T.pivot(name + "Knee" + key, lg, loc=(0, 0, -THIGH))
        T.ellipsoid(name + "KneeBall" + key, (0.043, 0.041, 0.043), fur, kn, outline=False)
        T.limb(name + "Shin" + key, 0.043, 0.04, SHIN - 0.02, fur, kn, outline=False)
        p = T.pivot(name + "Paw" + key, kn, loc=(0.0, 0, -(SHIN - PAW_DROP)))
        T.ellipsoid(name + "PawPad" + key, (0.06, 0.047, 0.032), fur, p, loc=(0.02, 0, 0))
        for k in (-1, 0, 1):
            T.ellipsoid(name + "Toe" + key, (0.004, 0.003, 0.012), dark, p,
                        loc=(0.074, 0.017 * k, 0.003), rot=(0, 0.5, 0), outline=False)
        legs[key], knees[key], paws[key] = lg, kn, p
    rest_legs(dict(legs=legs, knees=knees, paws=paws))

    T.ellipsoid(name + "Neck", (0.1, 0.1, 0.13), fur, chest, loc=(0.22, 0, 0.1), rot=(0, -0.5, 0))
    head = T.pivot(name + "Head", chest, loc=(0.31, 0, 0.21))
    T.ellipsoid(name + "Skull", (0.125, HEAD_HALF, 0.115), fur, head)
    T.ellipsoid(name + "Brow", (0.05, 0.1, 0.03), fur, head, loc=(0.075, 0, 0.06), outline=False)
    T.ellipsoid(name + "Bridge", (0.08, 0.05, 0.045), fur, head, loc=(0.11, 0, 0.0),
                rot=(0, 0.25, 0), outline=False)
    muzzle = T.pivot(name + "Muzzle", head, loc=(0.15, 0, -0.04))
    for s_ in (-1, 1):                    # two round whisker pads
        T.ellipsoid(name + "Pad", (0.055, 0.047, 0.042), cream, muzzle, loc=(0.0, 0.034 * s_, 0.0))
    nose = T.ellipsoid(name + "NoseTip", (0.022, 0.035, 0.018), nose_m, head,
                       loc=(0.2, 0, -0.012), outline=0.005)
    T.ellipsoid(name + "MouthIn", (0.04, 0.034, 0.018), mouth_m, head, loc=(0.125, 0, -0.072), outline=False)
    tongue = T.pivot(name + "Tongue", head, loc=(0.11, 0, -0.08))
    T.ellipsoid(name + "TongueTip", (0.035, 0.026, 0.009), tongue_m, tongue, loc=(0.015, 0, 0), outline=False)
    for s in (-1, 1):
        T.limb(name + "Fang", 0.007, 0.002, 0.02, tooth, head, axis="-Z",
               loc=(0.175, 0.03 * s, -0.07), outline=False)
    jaw = T.pivot(name + "Jaw", head, loc=(0.05, 0, -0.08))
    T.ellipsoid(name + "Chin", (0.05, 0.045, 0.022), cream, jaw, loc=(0.07, 0, -0.012))
    for s in (-1, 1):                     # whisker spots on the muzzle
        for k in range(3):
            T.ellipsoid(name + "Spot", (0.004, 0.004, 0.004), dark, head,
                        loc=(0.18 - 0.012 * k, 0.045 * s + 0.01 * k * s, -0.045 + 0.006 * (k % 2)),
                        outline=False)
    T.ellipsoid(name + "Philtrum", (0.004, 0.0035, 0.012), mouth_m, head, loc=(0.2, 0, -0.04), outline=False)
    mouth = []
    for s_ in (-1, 1):
        mp = T.pivot(name + "MouthCorner" + ("L" if s_ > 0 else "R"), head,
                     loc=(0.198, 0, -0.052), rot=(0, 0, 0.45 * s_))
        T.ellipsoid(name + "MouthLine", (0.006, 0.03, 0.0045), mouth_m, mp,
                    loc=(0, 0.028 * s_, 0), outline=False)
        mouth.append(mp)

    eyes = [T.eye(name + "Eye" + side, head, (0.095, 0.058 * s, 0.03), EYE_R,
                  toward=(0.85, 0.45 * s, 0.05))
            for side, s in (("L", 1), ("R", -1))]
    lids, pupils = [], []
    for e in eyes:
        T.ellipsoid(e.name + "Iris", (EYE_R * 0.22, EYE_R * 0.72, EYE_R * 0.72), iris, e,
                    loc=(EYE_R * 0.78, 0, 0), outline=False)
        for c in e.children:
            if c.name.startswith(e.name + "Pupil"):
                c.location.x = EYE_R * 0.84
                pupils.append(c)
        lid = T.pivot(e.name + "Lid", e)           # rot Y: open/close; rot X: tilt
        lr = EYE_R * 1.13
        _cap(e.name + "LidShell", lr, 0.0, lr, fur, lid, close_top=True)
        lid.rotation_euler = (0, -0.6, 0)
        lids.append(lid)
    brows = []
    for side, s in (("L", 1), ("R", -1)):
        b = T.pivot(name + "BrowP" + side, head, loc=(0.1, 0.058 * s, 0.075))
        T.ellipsoid(name + "BrowMark", (0.012, 0.03, 0.008), dark, b, outline=False)
        brows.append(b)
    ears = []
    for side, s in (("L", 1), ("R", -1)):
        e = T.pivot(name + "Ear" + side, head, loc=(0.01, 0.085 * s, 0.11), rot=(-0.4 * s, 0, 0))
        T.ellipsoid(name + "EarSkin", (0.02, 0.037, 0.042), fur, e, loc=(0, 0, 0.035))
        T.ellipsoid(name + "EarIn", (0.006, 0.022, 0.026), mane_m, e, loc=(0.015, 0, 0.033), outline=False)
        ears.append(e)

    mane = T.pivot(name + "Mane", head, loc=(-0.03, 0, -0.01))
    _mane_lumps(name + "Mane", mane, mane_m, tip_m, wet=False)
    mane_wet = T.pivot(name + "ManeWet", head, loc=(-0.03, 0, -0.01))
    _mane_lumps(name + "ManeWet", mane_wet, wet_m, wet_m, wet=True)
    for o in [mane_wet] + list(mane_wet.children_recursive):
        o.hide_render = True

    tail = []
    parent, loc = body, (-0.12, 0, 0.05)
    radii = (0.024, 0.022, 0.02, 0.019, 0.018, 0.017, 0.016)
    for k, r in enumerate(radii):
        seg = T.pivot(name + f"Tail{k}", parent, loc=loc,
                      rot=(0, -0.7, math.pi) if k == 0 else (0, 0.12, 0))
        T.limb(name + "TailSeg", r, radii[k + 1] if k + 1 < len(radii) else r, 0.075, fur, seg,
               axis="X", outline=0.006)
        T.ellipsoid(name + "TailJoint", (r, r, r), fur, seg, outline=False)
        tail.append(seg)
        parent, loc = seg, (0.072, 0, 0)
    T.ellipsoid(name + "Tuft", (0.05, 0.034, 0.034), tip_m, tail[-1], loc=(0.1, 0, 0), outline=0.006)

    return dict(root=root, body=body, chest=chest, head=head, mane=mane, mane_wet=mane_wet,
                muzzle=muzzle, nose=nose, jaw=jaw, tongue=tongue, mouth=mouth, ears=ears,
                eyes=eyes, lids=lids, brows=brows, pupils=pupils, legs=legs, knees=knees,
                paws=paws, tail=tail, fur=[torso, rump])


def _mane_lumps(name, parent, m, tip, wet):
    """A round cartoon mane: a full back cap ringed by two rows of wide,
    soft, overlapping scallops (the outer row darker). Soaked, every
    scallop hangs flat and drips down."""
    T.ellipsoid(name + "Cap", (0.1, 0.18, 0.18) if not wet else (0.08, 0.15, 0.16), m, parent,
                loc=(-0.07, 0, 0.0 if not wet else -0.03))
    rings = ((-0.065, 0.185, 13, (0.04, 0.085, 0.085), 0.5, tip),
             (-0.01, 0.15, 13, (0.045, 0.08, 0.08), 0.0, m))
    for x, r, n, size, off, mm in rings:
        for k in range(n):
            a = 2 * math.pi * (k + off) / n + math.pi / 2
            if wet:                      # hangs straight down, close to the head
                y, z = 0.8 * r * math.cos(a), 0.7 * r * math.sin(a) - 0.05
                rot = (0.15 * math.cos(a), 0.2, 0)
                sz = (size[0] * 0.8, size[1] * 0.55, size[2] * 1.4)
            else:
                y, z = r * math.cos(a), r * math.sin(a) * 1.05
                rot = (a - math.pi / 2, 0.3, 0)
                sz = size
            T.ellipsoid(name + "Lump", sz, m if wet else mm, parent, loc=(x, y, z), rot=rot)


def leg_ik(front, drop=0.0, reach=0.0):
    """Hip and knee angles that put the paw `drop` lower than standing height
    would (negative = higher) and `reach` forward. Returns (hip, knee, paw)."""
    l2 = SHIN - PAW_DROP
    dx, dz = reach, LEG_LEN - PAW_DROP - drop
    d = min(math.hypot(dx, dz), THIGH + l2 - 1e-4)
    base = math.atan2(dx, dz)
    al = math.acos((THIGH ** 2 + d ** 2 - l2 ** 2) / (2 * THIGH * d))
    kk = math.pi - math.acos((THIGH ** 2 + l2 ** 2 - d ** 2) / (2 * THIGH * l2))
    sg = -1 if front else 1
    hip = sg * al - base
    knee = -sg * kk
    return hip, knee, -(hip + knee)


def rest_legs(L):
    for k in L["legs"]:
        h, kn, p = leg_ik(k[0] == "F")
        L["legs"][k].rotation_euler.y = h
        L["knees"][k].rotation_euler.y = kn
        L["paws"][k].rotation_euler.y = p


def set_wet(L, wet):
    """Swap the fluffy mane for the soaked, droopy one."""
    for o in [L["mane"]] + list(L["mane"].children_recursive):
        o.hide_render = bool(wet)
    for o in [L["mane_wet"]] + list(L["mane_wet"].children_recursive):
        o.hide_render = not wet


# ------------------------------------------------------------------- the set

def _polar_disc(name, r, rings, segs, z, m):
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    prev = None
    for i in range(1, rings + 1):
        rr = r * i / rings
        ring = [bm.verts.new((rr * math.cos(2 * math.pi * j / segs), rr * math.sin(2 * math.pi * j / segs), 0))
                for j in range(segs)]
        for j in range(segs):
            k = (j + 1) % segs
            bm.faces.new((c, ring[j], ring[k]) if prev is None else (prev[j], ring[j], ring[k], prev[k]))
        prev = ring
    o = T._object(name, bm, m, outline=False)
    o.location = (POND[0], POND[1], z)
    return o


def _water_mat():
    """See-through, slightly glossy pond water: the mirrored world below
    shows through it as the reflection."""
    m = _bpy().data.materials.new("PondWater")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.16, 0.2, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Alpha"].default_value = WATER_ALPHA
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"       # smooth see-through, no dither grain
    return m


WATER_ALPHA = 0.35


def reflect(scene, roots, name="Reflection"):
    """Mirror these objects (with everything under them) in the pond: they
    go into one collection, instanced upside down about the water plane.
    The instance follows all their animation."""
    bpy = _bpy()
    col = bpy.data.collections.get(name + "Src") or bpy.data.collections.new(name + "Src")
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    for r in roots:
        for o in [r] + list(r.children_recursive):
            if col not in o.users_collection:
                col.objects.link(o)
            for c in list(o.users_collection):
                if c != col:
                    c.objects.unlink(o)
    inst = bpy.data.objects.get(name)
    if inst is None:
        inst = bpy.data.objects.new(name, None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = col
        scene.collection.objects.link(inst)
        inst.location = (0, 0, 2 * POND_Z)
        inst.scale = (1, 1, -1)
    return inst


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


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def savanna_set(scene, rng):
    """Episode 1's golden savanna, with a small round mirror pond, reeds and
    a hiding rock."""
    bpy = _bpy()
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    T.STYLE["look"] = "painterly"
    T.setup_eevee(scene)
    W.setup_painterly(scene)
    scene.eevee.taa_render_samples = 16
    W.sky_painterly(scene)
    W.lights_painterly()

    pond = _polar_disc("Pond", POND_R + 0.08, 60, 96, POND_Z, _water_mat())
    gm = T.toon("Ground", (0.85, 0.55, 0.26), radial=[
        (0.0, (0.2, 0.12, 0.07)), (POND_R * 0.98, (0.36, 0.22, 0.12)),
        (POND_R * 1.35, (0.85, 0.55, 0.26)), (60.0, (0.9, 0.6, 0.3))],
        rough=0.92, sheen=0.0, fuzz=0.35, wet=POND_R)
    verts, faces = [], []
    radii = [POND_R * 0.97 + 0.012 * i for i in range(14)]     # a hole under the water
    r = radii[-1]
    while r < 60:
        r = r + 0.05 if r < POND_R + 0.3 else r * 1.12
        radii.append(r)
    segs = 96

    def gz(rr):
        d = rr - POND_R
        return 0.0 if d > 0.12 else -0.1 + 0.1 * _smooth((d + 0.08) / 0.2)
    for rr in radii:
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((rr * math.cos(a), rr * math.sin(a), gz(rr)))
    for i in range(len(radii) - 1):
        a0, b0 = i * segs, (i + 1) * segs
        for k in range(segs):
            k1 = (k + 1) % segs
            faces.append((a0 + k, b0 + k, b0 + k1, a0 + k1))
    ground = T.mesh_object("Ground", verts, faces, gm)
    under = _bpy().data.materials.new("UnderSky")      # the sky, seen upside down in the water
    under.use_nodes = True
    nt = under.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng_ = nt.nodes.new("ShaderNodeMapRange")
    rng_.inputs["From Min"].default_value, rng_.inputs["From Max"].default_value = -4.0, 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.3, 0.45, 0.72, 1)
    ramp.color_ramp.elements[1].color = (0.85, 0.62, 0.48, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.8
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Position"], xyz.inputs[0])
    nt.links.new(xyz.outputs["Z"], rng_.inputs["Value"])
    nt.links.new(rng_.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=8.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 1e-4], context="VERTS")
    dome = T._object("UnderSky", bm, under, outline=False)
    dome.location = (POND[0], POND[1], POND_Z - 0.06)

    reed = T.toon("Reed", (0.45, 0.55, 0.2))
    reeds = []
    for i in range(30):
        a = rng.uniform(0.4, 2.6) if i < 22 else rng.uniform(3.9, 5.1)
        rr = POND_R + rng.uniform(0.0, 0.1)
        reeds.append(T.solid("Reed", [(0.012, 0), (0.008, 0.2), (0, rng.uniform(0.3, 0.5))], reed,
                loc=(rr * math.cos(a), rr * math.sin(a), -0.03),
                rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0), segs=8))

    rock_m = T.toon("Rock", (0.7, 0.64, 0.6))
    rock = T.ellipsoid("Rock", (0.5, 0.42, ROCK_TOP + 0.08), rock_m, loc=(ROCK[0], ROCK[1], -0.08),
                       rot=(0, 0, 0.4))
    T.ellipsoid("RockSmall", (0.22, 0.2, 0.18), rock_m, loc=(ROCK[0] + 0.45, ROCK[1] + 0.25, 0.0))

    tree = W.acacia((2.6, 6.0, 0), 0.8)
    W.acacia((-4.5, 9.0, 0), 1.0)
    W.grass(rng, 60, ((-7, 7), (-3, 12)), POND_R * 1.6)
    W.rocks(rng, ((2.2, 1.8, 0.3), (-2.6, 2.4, 0.35)))
    W.backdrop()
    mirror = reflect(scene, [rock] + reeds + [tree])
    return dict(pond=pond, rock=rock, ground=ground, tree=tree, mirror=mirror)
