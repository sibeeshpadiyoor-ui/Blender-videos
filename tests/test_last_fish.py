"""The Last Fish: the fish is where the story needs it, feet stay on the
ice, nobody passes through Bruno, and the splash lands them on the shelf."""
import math

import pytest
from mathutils import Vector

from conftest import make_scene

FPS = 24


def f(t):
    return 1 + round(t * FPS)


@pytest.fixture(scope="module")
def ep():
    scene, fmt = make_scene("reels")
    from animations import last_fish as L
    out = L.build(scene, fmt)
    out["scene"], out["L"] = scene, L
    return out


def test_frames(ep):
    assert ep["scene"].frame_end == 864
    assert ep["L"].SECONDS == 36.0


def test_fish_follows_story(ep):
    R = ep["R"]
    fish = R["fish"]
    assert (fish[f(6.0)] - R["pip_grip"][f(6.0)]).length < 0.05
    assert (fish[f(13.0)] - R["pip_grip"][f(13.0)]).length < 0.15
    assert (fish[f(13.0)] - R["gull_grip"][f(13.0)]).length < 0.15
    assert (fish[f(28.8)] - R["bruno_mouth"][f(28.8)]).length < 0.15
    assert (fish[f(34.0)] - R["pip_head_top"][f(34.0)]).length < 0.12


def test_feet_on_ice(ep):
    from bvid import arctic as X
    R = ep["R"]
    for fr in range(1, 865):
        for key in ("pip_feet", "gull_feet"):
            p = R[key][fr]
            if p.y < X.shelf_edge(p.x) - 0.2:
                assert p.z >= -0.02, (key, fr, p.z)
    for t in (2.0, 5.5, 27.5, 34.0):   # standing moments (5.8-7.5 he hops)
        assert abs(R["pip_feet"][f(t)].z) < 0.04, t


def _inside(M, p, r):
    """How deep p (a ball of radius r) is inside Bruno's belly or chest:
    below 1 means overlap."""
    loc = M.inverted() @ p
    q = 9.0
    for c, ax in (((-0.3, 0, 0.52), (1.0, 0.72, 0.52)),
                  ((0.38, 0, 0.58), (0.6, 0.66, 0.55))):
        d = loc - Vector(c)
        q = min(q, sum((d[i] / (ax[i] + r)) ** 2 for i in range(3)))
    return q


def test_no_body_overlap(ep):
    L, R = ep["L"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        floor = 0.8 if abs(t - L.T_CRASH) < 0.4 else 1.0
        M = R["bruno_body_m"][fr]
        assert _inside(M, R["pip_body"][fr], 0.22) >= floor, ("pip", t)
        assert _inside(M, R["gull_body"][fr], 0.14) >= floor, ("gull", t)


def test_land_on_ice_after_splash(ep):
    from bvid import arctic as X
    R = ep["R"]
    for key in ("pip_feet", "gull_feet"):
        p = R[key][f(27.5)]
        assert p.y < X.SHELF_EDGE_Y - 0.3, key
        assert -0.02 <= p.z <= 0.05, (key, p.z)


def test_no_rotation_snaps(ep):
    """No character or the fish flips round in a single frame."""
    scene = ep["scene"]
    objs = {"fish": ep["fish"], "pip": ep["pip"]["root"], "gull": ep["gull"]["root"]}
    prev = {}
    for fr in range(1, 865):
        scene.frame_set(fr)
        for k, o in objs.items():
            q = o.matrix_world.to_quaternion()
            visible = o.matrix_world.to_scale().length > 1e-3
            if k in prev and visible and prev[k][1]:
                a = prev[k][0].rotation_difference(q).angle
                a = min(a, math.tau - a)      # q and -q are the same turn
                assert a < 1.0, (k, round((fr - 1) / FPS, 2), round(a, 2))
            prev[k] = (q, visible)
