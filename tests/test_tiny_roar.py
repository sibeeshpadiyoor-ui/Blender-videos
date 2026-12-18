"""Tiny Roar: Stripe stays on the ground until the roar and ends up clinging
to the bare tree, Pip never leaves his branch, the leaves and feathers come
off only after the roar, and nothing snaps or pops between frames."""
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
    from animations import tiny_roar as A
    out = A.build(scene, fmt)
    out["scene"], out["A"] = scene, A
    return out


def test_frames(ep):
    assert ep["scene"].frame_end == 864
    assert ep["A"].SECONDS == 36.0


def test_grounded_then_climbed(ep):
    from bvid import jungle as J
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        if t < A.T_ROAR:
            assert abs(R["root"][fr].z) < 0.03, t
        if t >= A.T_PULL:
            assert (R["root"][fr] - Vector(J.CLIMB)).length < 0.08, t
        if fr > 1:
            assert (R["root"][fr] - R["root"][fr - 1]).length < 0.35, t


def test_pip_perched(ep):
    from bvid import jungle as J
    R = ep["R"]
    for fr in range(1, 865):
        assert (R["pip_root"][fr] - Vector(J.PERCH)).length < 0.03, (fr - 1) / FPS


def test_story_state(ep):
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        if t < A.T_ROAR:
            assert min(R["leaf_scales"][fr]) == 1, t
            assert max(R["leaf_dists"][fr]) < 0.01, t
            assert R["feather_scale"][fr] == 1, t
            assert R["fluff_scale"][fr] == 0, t
        if t > A.T_SILENCE:
            for s, d in zip(R["leaf_scales"][fr], R["leaf_dists"][fr]):
                assert s == 0 or d > 3, (t, s, d)
            assert R["feather_scale"][fr] == 0, t
            assert R["fluff_scale"][fr] > 0.9, t


def test_no_rotation_snaps(ep):
    scene = ep["scene"]
    objs = {"stripe": ep["stripe"]["root"], "pip": ep["pip"]["root"]}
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
    s, p = ep["stripe"], ep["pip"]
    checks = [
        ("body", s["body"], lambda o: o.rotation_euler.y, 0.2),
        ("head pitch", s["head"], lambda o: o.rotation_euler.y, 0.3),
        ("head yaw", s["head"], lambda o: o.rotation_euler.z, 0.3),
        ("jaw", s["jaw"], lambda o: o.rotation_euler.y, 0.25),
        ("ear", s["ears"][0], lambda o: o.rotation_euler.x, 0.3),
        ("pip wing", p["wings"][0], lambda o: o.rotation_euler.x, 0.5),
        ("chest", s["chest"], lambda o: o.scale.x, 0.15),
        ("eye", s["eyes"][0], lambda o: o.scale.x, 0.25),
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
