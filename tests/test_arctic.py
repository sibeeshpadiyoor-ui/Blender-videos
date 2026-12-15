"""The Last Fish cast: parts exist, sizes read right, beaks hold the fish."""
from mathutils import Vector

from bvid import arctic as X

PENGUIN = {"root", "body", "head", "beak_top", "beak_bot", "flippers",
           "feet", "eyes", "belly", "grip"}
GULL = {"root", "body", "head", "beak_top", "beak_bot", "wings", "legs",
        "eyes", "grip"}
WALRUS = {"root", "body", "head", "jaw", "lids", "flippers", "tail",
          "tusks", "eyes", "mouth"}


def world_bbox(root):
    """Min and max world corners over every mesh under root."""
    import bpy
    bpy.context.view_layer.update()
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    stack = [root]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


def test_builders_return_parts(fresh_scene):
    assert PENGUIN <= set(X.penguin())
    assert GULL <= set(X.seagull())
    assert WALRUS <= set(X.walrus())
    assert X.fish().type == "MESH"


def test_heights(fresh_scene):
    for build, top in ((X.penguin, (0.65, 0.85)), (X.seagull, (0.45, 0.65)),
                       (X.walrus, (1.0, 1.4))):
        lo, hi = world_bbox(build()["root"])
        assert top[0] <= hi.z <= top[1], (build.__name__, hi.z)
        assert -0.03 <= lo.z <= 0.03, (build.__name__, lo.z)


def test_walrus_size(fresh_scene):
    lo, hi = world_bbox(X.walrus()["root"])
    assert 2.2 <= hi.x - lo.x <= 3.0


def test_grip_between_beaks(fresh_scene):
    import bpy
    for build in (X.penguin, X.seagull):
        c = build()
        bpy.context.view_layer.update()
        g = c["grip"].matrix_world.translation
        lo1, hi1 = world_bbox(c["beak_top"])
        lo2, hi2 = world_bbox(c["beak_bot"])
        lo = Vector(map(min, lo1, lo2))
        hi = Vector(map(max, hi1, hi2))
        assert all(lo[i] <= g[i] <= hi[i] for i in range(3)), build.__name__


def test_ice_set(fresh_scene):
    import random
    s = X.ice_set(fresh_scene, random.Random(1))
    assert s["shelf_edge_y"] == X.SHELF_EDGE_Y == 3.0
    # the shelf edge wobbles but stays near SHELF_EDGE_Y
    assert all(abs(X.shelf_edge(x) - 3.0) < 0.5 for x in range(-20, 21))
    assert tuple(s["hole"]) == X.HOLE == (-1.2, 0.0)
