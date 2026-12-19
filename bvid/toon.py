"""Cartoon (cel-shaded) building blocks for EEVEE.

Every part is a smooth lathe or ellipsoid mesh whose origin is its pivot,
so characters are animated by rotating plain objects in a parent chain
(no armatures).  Parts get a black inverted-hull outline.
"""
import math

import bmesh
import bpy
from mathutils import Vector

OUTLINE = 0.022

# "toon": flat cel shading with outlines.  "painterly": soft lit 3D in the
# style of Blender's open movies (warm sun, cool shade, sheen, no lines).
STYLE = {"look": "toon"}


def painterly():
    return STYLE["look"] == "painterly"


def setup_eevee(scene, samples=16):
    """EEVEE + Standard view, so flat cartoon colours stay exact."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.film_transparent = False


# ---------------------------------------------------------------- materials

_cache = {}


def _outline_mat():
    if "Outline" in _cache:
        return _cache["Outline"]
    mat = bpy.data.materials.new("Outline")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.05, 0.03, 0.04, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    mat.use_backface_culling = True
    _cache["Outline"] = mat
    return mat


def toon(name, color, shade=0.62, highlight=1.12, patches=None,
         radial=None, rough=0.72, sheen=0.6, fuzz=0.12, wet=None, stripes=None):
    """Two-tone cel material: lit colour, a cool shadow tone, a thin
    highlight band.

    patches = (patch_colour, scale) adds giraffe-style voronoi patches.
    stripes = (stripe_colour, scale, axis, width) paints wavy tiger
    stripes across the object's local `axis` ("X", "Y" or "Z"); width is
    the stripe's share of each band (0..1).
    radial = [(distance, colour), ...] blends colours by distance from
    the object origin in the XY plane (the waterhole's mud ring).
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    if not painterly():
        diff = N("ShaderNodeBsdfDiffuse")
        s2r = N("ShaderNodeShaderToRGB")
        L(diff.outputs[0], s2r.inputs[0])
        bw = N("ShaderNodeRGBToBW")
        L(s2r.outputs[0], bw.inputs[0])
        ramp = N("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        e = ramp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (shade * 0.92, shade * 0.9, shade, 1)
        e[1].position, e[1].color = 0.3, (1, 1, 1, 1)
        L(bw.outputs[0], ramp.inputs[0])

    # base colour (constant, patched or radial)
    base_rgb = N("ShaderNodeRGB")
    base_rgb.outputs[0].default_value = (*color, 1)
    base = base_rgb.outputs[0]
    tc = N("ShaderNodeTexCoord")
    if patches:
        pcol, pscale = patches
        vor = N("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = pscale
        L(tc.outputs["Object"], vor.inputs["Vector"])
        pr = N("ShaderNodeValToRGB")
        pr.color_ramp.interpolation = "CONSTANT"
        pe = pr.color_ramp.elements
        pe[0].position, pe[0].color = 0.0, (*color, 1)
        pe[1].position, pe[1].color = 0.07, (*pcol, 1)
        L(vor.outputs["Distance"], pr.inputs[0])
        base = pr.outputs[0]
    if stripes:
        scol, sscale, axis, width = stripes
        wave = N("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = axis
        wave.inputs["Scale"].default_value = sscale
        wave.inputs["Distortion"].default_value = 4.0
        wave.inputs["Detail"].default_value = 1.5
        wave.inputs["Detail Scale"].default_value = 1.5
        L(tc.outputs["Object"], wave.inputs["Vector"])
        sr = N("ShaderNodeValToRGB")
        sr.color_ramp.interpolation = "CONSTANT"
        se = sr.color_ramp.elements
        se[0].position, se[0].color = 0.0, (*color, 1)
        se[1].position, se[1].color = 1.0 - width, (*scol, 1)
        L(wave.outputs["Fac"], sr.inputs[0])
        base = sr.outputs[0]
    if radial:
        sep = N("ShaderNodeSeparateXYZ")
        L(tc.outputs["Object"], sep.inputs[0])
        comb = N("ShaderNodeCombineXYZ")
        L(sep.outputs[0], comb.inputs[0])
        L(sep.outputs[1], comb.inputs[1])
        ln = N("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        L(comb.outputs[0], ln.inputs[0])
        div = N("ShaderNodeMath")
        div.operation = "DIVIDE"
        div.inputs[1].default_value = radial[-1][0]
        L(ln.outputs["Value"], div.inputs[0])
        rr = N("ShaderNodeValToRGB")
        rr.color_ramp.interpolation = "LINEAR" if painterly() else "CONSTANT"
        re_ = rr.color_ramp.elements
        re_[0].position, re_[0].color = 0.0, (*radial[0][1], 1)
        re_[1].position = radial[1][0] / radial[-1][0]
        re_[1].color = (*radial[1][1], 1)
        for d, c in radial[2:]:
            el = re_.new(min(d / radial[-1][0], 0.999))
            el.color = (*c, 1)
        L(div.outputs[0], rr.inputs[0])
        base = rr.outputs[0]

    if painterly():
        _painterly(nt, tc, base, rough, sheen, fuzz, wet)
        return mat

    mul = N("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L(base, mul.inputs[6])
    L(ramp.outputs[0], mul.inputs[7])
    em = N("ShaderNodeEmission")
    L(mul.outputs[2], em.inputs[0])
    out = N("ShaderNodeOutputMaterial")
    L(em.outputs[0], out.inputs[0])
    return mat


def _painterly(nt, tc, base, rough, sheen, fuzz, wet):
    """Principled surface: soft colour mottling, sheen for a fuzzy
    rim, fine bump; `wet` = (radius) makes the centre glossy (mud)."""
    N, L = nt.nodes.new, nt.links.new
    mott = N("ShaderNodeTexNoise")
    mott.inputs["Scale"].default_value = 3.0
    mott.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Object"], mott.inputs["Vector"])
    mr = N("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 1.1
    L(mott.outputs["Fac"], mr.inputs[0])
    mul = N("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L(base, mul.inputs[6])
    L(mr.outputs[0], mul.inputs[7])
    bsdf = N("ShaderNodeBsdfPrincipled")
    L(mul.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Roughness"].default_value = 0.35
    if fuzz:
        fine = N("ShaderNodeTexNoise")
        fine.inputs["Scale"].default_value = 90.0
        fine.inputs["Detail"].default_value = 2.0
        L(tc.outputs["Object"], fine.inputs["Vector"])
        bump = N("ShaderNodeBump")
        bump.inputs["Strength"].default_value = fuzz
        L(fine.outputs["Fac"], bump.inputs["Height"])
        L(bump.outputs[0], bsdf.inputs["Normal"])
    if wet:
        geo = N("ShaderNodeTexCoord")
        sep = N("ShaderNodeSeparateXYZ")
        L(geo.outputs["Object"], sep.inputs[0])
        comb = N("ShaderNodeCombineXYZ")
        L(sep.outputs[0], comb.inputs[0])
        L(sep.outputs[1], comb.inputs[1])
        ln = N("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        L(comb.outputs[0], ln.inputs[0])
        rr = N("ShaderNodeMapRange")
        rr.inputs["From Min"].default_value = wet * 0.8
        rr.inputs["From Max"].default_value = wet * 1.05
        rr.inputs["To Min"].default_value = 0.15
        rr.inputs["To Max"].default_value = rough
        L(ln.outputs["Value"], rr.inputs[0])
        L(rr.outputs[0], bsdf.inputs["Roughness"])
    out = [n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"]
    out = out[0] if out else N("ShaderNodeOutputMaterial")
    L(bsdf.outputs[0], out.inputs[0])


def glossy(name, color, rough=0.08, coat=1.0):
    """Shiny surface (eyes, nose)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    return mat


def flat(name, color, strength=1.0):
    """Unlit colour (eyes, water highlights, sky shapes)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    return mat


# ------------------------------------------------------------------- meshes

def lathe(profile, segs=24, axis="Z"):
    """Surface of revolution: profile = [(radius, height), ...] from
    bottom to top; radius 0 at either end closes it."""
    bm = bmesh.new()
    rings = []
    for r, h in profile:
        ring = []
        n = 1 if r < 1e-6 else segs
        for i in range(n):
            a = 2 * math.pi * i / segs
            x, y = r * math.cos(a), r * math.sin(a)
            co = {"Z": (x, y, h), "X": (h, x, y), "Y": (x, h, y),
                  "-Z": (x, y, -h), "-X": (-h, x, y)}[axis]
            ring.append(bm.verts.new(co))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(segs):
                bm.faces.new((a[0], b[i], b[(i + 1) % segs]))
        elif len(b) == 1:
            for i in range(segs):
                bm.faces.new((a[(i + 1) % segs], a[i], b[0]))
        else:
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def capsule_profile(r0, r1, length, n=8):
    """Tapered capsule from radius r0 at 0 to r1 at `length`, round caps."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + (math.pi / 2) * i / n
        pts.append((r0 * math.cos(a), r0 * math.sin(a)))
    for i in range(1, n + 1):
        a = (math.pi / 2) * i / n
        pts.append((r1 * math.cos(a), length + r1 * math.sin(a)))
    pts[0] = (0.0, pts[0][1])
    pts[-1] = (0.0, pts[-1][1])
    return pts


def ellipsoid_bm(rx, ry, rz, center=(0, 0, 0), segs=28, rings=16):
    bm = lathe([(math.sin(math.pi * i / rings), -math.cos(math.pi * i / rings))
                for i in range(rings + 1)], segs)
    for v in bm.verts:
        v.co = Vector((v.co.x * rx + center[0], v.co.y * ry + center[1],
                       v.co.z * rz + center[2]))
    return bm


def _object(name, bm, mat, outline=True, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    if outline and not painterly():
        me.materials.append(_outline_mat())
        mod = obj.modifiers.new("Outline", "SOLIDIFY")
        mod.thickness = outline if isinstance(outline, float) else OUTLINE
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.material_offset = 1
    return obj


def place(obj, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    obj.parent = parent
    obj.location = loc
    obj.rotation_euler = rot
    return obj


def ellipsoid(name, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
              center=(0, 0, 0), outline=True):
    return place(_object(name, ellipsoid_bm(*r, center=center), mat, outline),
                 parent, loc, rot)


def limb(name, r0, r1, length, mat, parent=None, loc=(0, 0, 0),
         rot=(0, 0, 0), axis="-Z", outline=True, segs=20):
    """Tapered capsule with its origin (pivot) at the root end."""
    bm = lathe(capsule_profile(r0, r1, length), segs, axis)
    return place(_object(name, bm, mat, outline), parent, loc, rot)


def solid(name, profile, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
          axis="Z", outline=True, segs=24):
    return place(_object(name, lathe(profile, segs, axis), mat, outline),
                 parent, loc, rot)


def pivot(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    bpy.context.scene.collection.objects.link(e)
    return place(e, parent, loc, rot)


def mesh_object(name, verts, faces, mat, outline=False, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    return obj


# --------------------------------------------------------------------- eyes

_eye_mats = {}


def eye(name, parent, loc, r, toward=(1, 0, 0), pupil=0.55):
    """Big cartoon eye.  Returns its pivot: rotate to look around, scale
    Z towards 0 to blink."""
    try:                       # cached materials die with a scene reset
        [m.name for m in _eye_mats.values()]
    except ReferenceError:
        _eye_mats.clear()
    if not _eye_mats and painterly():
        _eye_mats["white"] = glossy("EyeWhite", (0.9, 0.88, 0.84), 0.25, 0.8)
        _eye_mats["black"] = glossy("Pupil", (0.02, 0.012, 0.01), 0.05)
        _eye_mats["shine"] = flat("Shine", (1, 0.97, 0.9), 4.0)
    if not _eye_mats:
        _eye_mats["white"] = flat("EyeWhite", (0.98, 0.97, 0.93))
        _eye_mats["black"] = flat("Pupil", (0.04, 0.03, 0.05))
        _eye_mats["shine"] = flat("Shine", (1, 1, 1), 1.5)
    p = pivot(name, parent, loc)
    p.rotation_mode = "QUATERNION"
    p.rotation_quaternion = Vector(toward).to_track_quat("X", "Z")
    ellipsoid(name + "White", (r, r, r), _eye_mats["white"], p,
              outline=0.012)
    pr = r * pupil
    ellipsoid(name + "Pupil", (pr * 0.42, pr, pr * 1.15), _eye_mats["black"], p,
              loc=(r * 0.78, 0, 0), outline=False)
    ellipsoid(name + "Shine", (pr * 0.3, pr * 0.32, pr * 0.32),
              _eye_mats["shine"], p,
              loc=(r * 1.0, -pr * 0.35, pr * 0.45), outline=False)
    return p
