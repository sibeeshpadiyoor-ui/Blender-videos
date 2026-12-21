import pytest
"""Who's That?! cast and set: the lion's parts exist, he is the right size
and furred (mane included), his eyes stay in proportion, the pond is a flat
mirror, and ripples rise and die away."""
import random

from bvid import savanna as S
from test_arctic import world_bbox

LION = {"root", "body", "chest", "head", "mane", "mane_wet", "muzzle", "jaw",
        "tongue", "mouth", "ears", "eyes", "lids", "brows", "pupils", "legs", "knees",
        "paws", "tail"}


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
    assert len(L["tail"]) >= 5
    assert all(o.hide_render for o in L["mane_wet"].children_recursive)


def test_lion_size(fresh_scene):
    L = S.lion()
    lo, hi = world_bbox(L["root"])
    assert -0.03 <= lo.z <= 0.03, lo.z
    assert 1.0 <= hi.x - lo.x <= 1.4, hi.x - lo.x     # nose to tail tip
    assert 0.42 <= S.SHOULDER_Z <= 0.55


def test_eyes_in_proportion():
    assert S.EYE_R <= 0.3 * S.HEAD_HALF


def test_soft_skin_and_mane(fresh_scene):
    import bpy
    L = S.lion()
    assert not [o for o in bpy.data.objects if o.type == "META"]     # Ep 1 shapes, no cat-style skin
    assert len([o for o in L["mane"].children_recursive if "Lump" in o.name]) >= 20


def test_pond_mirror(fresh_scene):
    import bpy
    st = S.savanna_set(bpy.context.scene, random.Random(1))
    pond = st["pond"]
    bpy.context.view_layer.update()
    L = S.lion()
    inst = S.reflect(bpy.context.scene, [L["root"]])
    bpy.context.view_layer.update()
    assert L["root"].name in inst.instance_collection.objects
    assert inst.location.z == pytest.approx(2 * S.POND_Z) and inst.scale.z == -1
    assert st["rock"].name in inst.instance_collection.objects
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
