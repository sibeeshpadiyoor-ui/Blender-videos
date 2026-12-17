"""Toasty cast and set: parts exist, sizes read right, burnt twins hidden."""
import random

from bvid import campsite as C
from test_arctic import world_bbox

DRAGON = {"root", "body", "belly", "glow", "head", "snout", "jaw", "cheeks",
          "nostrils", "eyes", "brows", "horns", "wings", "arms", "hand_R",
          "tail", "tail_tip", "feet"}


def test_builders_return_parts(fresh_scene):
    d = C.dragon()
    assert DRAGON <= set(d)
    assert len(d["wings"]) == 2 and len(d["arms"]) == 2 and len(d["eyes"]) == 2
    assert len(d["tail"]) >= 3
    s = C.stick()
    assert {"root", "tip", "marsh", "marsh_gold"} <= set(s)
    assert len(C.birds(3)) == 3


def test_heights(fresh_scene):
    lo, hi = world_bbox(C.dragon()["root"])
    assert 0.7 <= hi.z <= 0.9, hi.z
    assert lo.z >= -0.2, lo.z


def test_constants():
    assert C.LOG_TOP == 0.32
    assert C.SEAT == (0.0, 0.0)
    assert C.PIT == (0.75, 0.0)
    assert C.TENT == (-1.3, 1.6)
    assert C.PINE == (1.4, 2.0)


def test_burnt_hidden(fresh_scene):
    s = C.campsite_set(fresh_scene, random.Random(1))
    for k in ("tent", "tent_burnt", "pine", "pine_burnt", "firelight", "ground"):
        assert s[k] is not None, k
    assert tuple(s["tent_burnt"].scale) == (0, 0, 0)
    assert tuple(s["pine_burnt"].scale) == (0, 0, 0)
    assert tuple(s["tent"].scale) == (1, 1, 1)
    assert tuple(C.stick()["marsh_gold"].scale) == (0, 0, 0)
