"""Tiny Roar cast and set: parts exist, sizes read right, leaves are separate
objects, Pip's fluff starts hidden."""
import random

from bvid import jungle as J
from test_arctic import world_bbox

TIGER = {"root", "body", "chest", "head", "muzzle", "jaw", "ears", "eyes",
         "brows", "nose", "whiskers", "legs", "paws", "tail", "tail_fluff"}
PARROT = {"root", "body", "head", "beak", "wings", "eyes", "tuft", "feathers",
          "fluff"}


def test_builders_return_parts(fresh_scene):
    t = J.tiger()
    assert TIGER <= set(t)
    assert len(t["ears"]) == 2 and len(t["eyes"]) == 2 and len(t["legs"]) == 4
    assert len(t["tail"]) >= 3
    p = J.parrot()
    assert PARROT <= set(p)
    assert len(p["wings"]) == 2 and len(p["eyes"]) == 2


def test_heights(fresh_scene):
    lo, hi = world_bbox(J.tiger()["root"])
    assert 0.75 <= hi.z <= 0.9, hi.z
    assert lo.z >= -0.02, lo.z
    lo, hi = world_bbox(J.parrot()["root"])
    assert 0.25 <= hi.z - lo.z <= 0.35, hi.z - lo.z
    assert lo.z >= -0.02, lo.z


def test_constants():
    assert J.START == (0.0, 0.0)
    assert J.RIVER_X == 0.9
    assert J.LOG == (-1.0, 0.15)
    assert J.PERCH == (0.55, 0.65, 1.15)
    assert J.CLIMB == (-1.6, 1.4, 2.1)


def test_leaves_separate(fresh_scene):
    s = J.jungle_set(fresh_scene, random.Random(1))
    for k in ("leaves", "trees", "river", "log", "ground"):
        assert s[k] is not None, k
    objs = [o for o, _ in s["leaves"]]
    assert len(objs) >= 40
    assert len(set(o.name for o in objs)) == len(objs)
    for o, rest in s["leaves"]:
        assert tuple(o.scale) == (1, 1, 1)
        assert (o.location - rest).length < 1e-6


def test_fluff_hidden(fresh_scene):
    p = J.parrot()
    assert tuple(p["fluff"].scale) == (0, 0, 0)
    assert len(p["feathers"]) >= 12
    for f in p["feathers"]:
        assert tuple(f.scale) == (1, 1, 1)
