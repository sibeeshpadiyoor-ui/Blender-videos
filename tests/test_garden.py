"""Gnome Alone cast and set: parts exist, sizes read right, shovel in hand."""
from mathutils import Vector

from bvid import garden as G
from test_arctic import world_bbox

GNOME = {"root", "body", "head", "hat", "hat_tip", "beard", "nose", "jaw",
         "arms", "shovel", "shovel_tip", "feet", "eyes", "brows"}
MOLE = {"root", "body", "head", "nose", "mouth", "paws", "eyes", "head_top"}


def test_builders_return_parts(fresh_scene):
    assert GNOME <= set(G.gnome())
    assert MOLE <= set(G.mole())
    assert G.tomato().type == "MESH"
    assert G.cherry().type == "MESH"
    assert "top" in G.vine()
    assert G.hole("Hole0", (0, 0)).location.z > 0


def test_heights(fresh_scene):
    for build, top in ((G.gnome, (0.75, 0.9)), (G.mole, (0.35, 0.5))):
        lo, hi = world_bbox(build()["root"])
        assert top[0] <= hi.z <= top[1], (build.__name__, hi.z)
        assert -0.03 <= lo.z <= 0.03, (build.__name__, lo.z)


def test_shovel_in_hand(fresh_scene):
    g = G.gnome()
    lo1, hi1 = world_bbox(g["shovel"])
    lo2, hi2 = world_bbox(g["arms"][1])
    assert all(lo1[i] <= hi2[i] and lo2[i] <= hi1[i] for i in range(3))


def test_garden_set(fresh_scene):
    import random
    s = G.garden_set(fresh_scene, random.Random(1))
    assert s["stake"] is not None and s["ground"] is not None
    assert G.STAKE == (0.6, 0.3) and G.TOMATO_Z == 0.55
    assert G.FENCE_Y == 3.0 and G.HOLE_R == 0.22
    assert G.HOLES == [(1.3, -0.2), (-0.2, -0.6), (1.6, 0.9), (0.0, 0.9),
                       (-1.0, 0.2)]
    assert G.PLANT_HOLE == (-2.2, 1.2)
