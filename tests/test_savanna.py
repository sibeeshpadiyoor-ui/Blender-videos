"""Who's That?! cast and set: the lion's parts exist, he is the right size
and furred (mane included), his eyes stay in proportion, the pond is a flat
mirror, and ripples rise and die away."""
import random

from bvid import savanna as S
from test_arctic import world_bbox

LION = {"root", "body", "chest", "head", "mane", "mane_wet", "muzzle", "jaw",
        "tongue", "ears", "eyes", "lids", "brows", "pupils", "legs", "paws", "tail"}


def _hair(root):
    n, names, stack = 0, set(), [root]
    while stack:
        ob = stack.pop()
        for p in ob.particle_systems:
            if p.settings.type == "HAIR" and p.settings.render_type == "PATH":
                n += 1
                names.add(p.settings.name)
        stack.extend(ob.children)
    return n, names


def test_lion_parts(fresh_scene):
    L = S.lion()
    assert LION <= set(L)
    for k in ("ears", "eyes", "lids", "brows", "pupils"):
        assert len(L[k]) == 2, k
    assert set(L["legs"]) == {"FL", "FR", "BL", "BR"}
    assert set(L["paws"]) == {"FL", "FR", "BL", "BR"}
    assert len(L["tail"]) == 3
    assert L["mane_wet"].hide_render


def test_lion_size(fresh_scene):
    L = S.lion()
    lo, hi = world_bbox(L["root"])
    assert -0.03 <= lo.z <= 0.02, lo.z
    assert 1.0 <= hi.x - lo.x <= 1.4, hi.x - lo.x     # nose to tail tip
    assert 0.42 <= S.SHOULDER_Z <= 0.55


def test_eyes_in_proportion():
    assert S.EYE_R <= 0.3 * S.HEAD_HALF


def test_lion_furred(fresh_scene):
    n, names = _hair(S.lion()["root"])
    assert n >= 3
    assert any("Mane" in s for s in names)


def test_pond_mirror(fresh_scene):
    import bpy
    st = S.savanna_set(bpy.context.scene, random.Random(1))
    pond = st["pond"]
    bpy.context.view_layer.update()
    b = pond.active_material.node_tree.nodes["Principled BSDF"]
    assert b.inputs["Roughness"].default_value <= 0.03
    zs = [(pond.matrix_world @ v.co).z for v in pond.data.vertices]
    assert max(zs) - min(zs) < 1e-6 and abs(zs[0] - S.POND_Z) < 1e-6


def test_ripple(fresh_scene):
    import bpy
    sc = bpy.context.scene
    st = S.savanna_set(sc, random.Random(1))
    pond = st["pond"]
    fps = 24
    S.add_ripple(pond, 0.3, -0.2, 2.0, 0.03, fps)
    assert S.ripple_height(pond, sc, int(1.5 * fps)) < 0.002
    assert S.ripple_height(pond, sc, int(2.5 * fps)) > 0.01
    assert S.ripple_height(pond, sc, int(5.5 * fps)) < 0.002
