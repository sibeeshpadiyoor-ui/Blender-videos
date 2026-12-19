"""Bubble Trouble: Pounce stays on the floor until his leap, Bloop never
leaves the bowl, the giant bubble holds the cat and floats him up past the
lamp and out of the window, and nothing snaps or pops between frames."""
import math

import pytest
from mathutils import Vector

from conftest import make_scene

FPS = 24


@pytest.fixture(scope="module")
def ep():
    scene, fmt = make_scene("reels")
    from animations import bubble_trouble as A
    out = A.build(scene, fmt)
    out["scene"], out["A"] = scene, A
    return out


def test_frames(ep):
    assert ep["scene"].frame_end == 864
    assert ep["A"].SECONDS == 36.0


def test_grounded(ep):
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        if t < A.T_LEAP[0]:
            assert abs(R["root"][fr].z) < 0.03, t
        if fr > 1:
            assert (R["root"][fr] - R["root"][fr - 1]).length < 0.35, t


def test_fish_in_bowl(ep):
    from bvid import livingroom as L
    R = ep["R"]
    for fr in range(1, 865):
        d = (R["fish"][fr] - Vector(L.BOWL)).length
        assert d < L.BOWL_R - 0.06, ((fr - 1) / FPS, d)
        assert R["fish"][fr].z < L.BOWL[2] + L.BOWL_R * L.WATER_TOP - 0.025, (fr - 1) / FPS


def test_story_state(ep):
    from bvid import livingroom as L
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        c, r = R["big_bubble"][fr], R["big_bubble_r"][fr]
        if t < A.T_BLOW:
            assert r < 1e-6, t
        if A.T_CATCH + 0.2 <= t < A.T_POP:
            assert (R["cat_centre"][fr] - c).length < r - 0.15, (t, (R["cat_centre"][fr] - c).length, r)
        if 31.0 <= t < 33.0:
            assert c.z - r > L.LAMP_TOP[2], t
            assert c.z + r < L.CEILING_Z, t
        if t >= 35.5:
            assert c.y - r > L.WINDOW_PLANE, t


def test_no_rotation_snaps(ep):
    scene = ep["scene"]
    objs = {"cat": ep["cat"]["root"], "fish": ep["fish"]["root"]}
    prev = {}
    for fr in range(1, 865):
        scene.frame_set(fr)
        for k, o in objs.items():
            q = o.matrix_world.to_quaternion()
            if k in prev:
                a = prev[k].rotation_difference(q).angle
                a = min(a, math.tau - a)
                assert a < 1.0, (k, round((fr - 1) / FPS, 2), round(a, 2))
            prev[k] = q


def test_no_pose_pops(ep):
    scene = ep["scene"]
    c, fi = ep["cat"], ep["fish"]
    checks = [
        ("body", c["body"], lambda o: o.rotation_euler.y, 0.2),
        ("head pitch", c["head"], lambda o: o.rotation_euler.y, 0.3),
        ("head yaw", c["head"], lambda o: o.rotation_euler.z, 0.3),
        ("jaw", c["jaw"], lambda o: o.rotation_euler.y, 0.25),
        ("ear", c["ears"][0], lambda o: o.rotation_euler.x, 0.3),
        ("eye", c["eyes"][0], lambda o: o.scale.x, 0.25),
        ("fin", fi["fins"][0], lambda o: o.rotation_euler.x, 0.6),
    ]
    prev = {}
    for fr in range(1, 865):
        scene.frame_set(fr)
        for name, o, get, lim in checks:
            v = get(o)
            if name in prev:
                assert abs(v - prev[name]) < lim, (name, round((fr - 1) / FPS, 2),
                                                   round(v - prev[name], 3))
            prev[name] = v
