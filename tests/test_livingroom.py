"""Bubble Trouble cast and set: parts exist, sizes read right, the eyes stay
modest (Episode 1 style), the room constants hold."""
import random

from bvid import livingroom as L
from test_arctic import world_bbox

CAT = {"root", "body", "chest", "head", "muzzle", "jaw", "ears", "eyes",
       "brows", "nose", "whiskers", "lids", "pupils", "mouth", "legs", "knees", "paws", "tail", "fur"}
FISH = {"root", "body", "lips", "cheeks", "tail", "fins", "eyes"}


def test_builders_return_parts(fresh_scene):
    c = L.cat()
    assert CAT <= set(c)
    assert len(c["ears"]) == 2 and len(c["eyes"]) == 2 and len(c["legs"]) == 4
    assert len(c["tail"]) >= 4
    f = L.goldfish()
    assert FISH <= set(f)
    assert len(f["fins"]) == 3 and len(f["eyes"]) == 2 and len(f["cheeks"]) == 2
    b = L.bubble("B", 0.1)
    assert b is not None


def test_heights(fresh_scene):
    import bpy
    c = L.cat()
    bpy.context.view_layer.update()
    shoulder = c["legs"][0].matrix_world.translation.z
    assert 0.25 <= shoulder <= 0.4, shoulder
    lo, hi = world_bbox(c["root"])
    assert lo.z >= -0.02, lo.z
    assert 0.5 <= hi.z <= 0.9, hi.z
    lo, hi = world_bbox(L.goldfish()["root"])
    assert 0.09 <= hi.x - lo.x <= 0.15, hi.x - lo.x


def test_constants():
    assert L.TABLE == (0.55, 0.25)
    assert L.BOWL_R == 0.17
    assert L.BOWL == (0.55, 0.25, L.TABLE_Z + L.BOWL_R)
    assert L.LAMP_TOP[2] > L.BOWL[2] + 0.8
    assert L.WINDOW[1] == L.WINDOW_PLANE


def test_eyes_modest(fresh_scene):
    assert L.CAT_EYE_R <= 0.3 * L.CAT_HEAD[1]


def test_room(fresh_scene):
    s = L.room_set(fresh_scene, random.Random(1))
    for k in ("bowl", "water", "table", "sofa", "lamp", "window"):
        assert s[k] is not None, k


def test_fast_lights():
    import bpy
    from bvid import livingroom as L
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L.room_lights()
    for nm in ("Fill", "Top", "Warm", "LampGlow"):
        assert bpy.data.objects[nm].data.use_shadow is False
    assert bpy.data.objects["Sun"].data.use_shadow is True
