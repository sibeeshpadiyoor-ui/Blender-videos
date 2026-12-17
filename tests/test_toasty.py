"""Toasty: Ember stays seated on his log, the stick stays in his hand with
the marshmallow on it, the burn happens only after the fireball, and
nothing snaps or pops between frames."""
import math

import pytest

from conftest import make_scene

FPS = 24


def f(t):
    return 1 + round(t * FPS)


@pytest.fixture(scope="module")
def ep():
    scene, fmt = make_scene("reels")
    from animations import toasty as A
    out = A.build(scene, fmt)
    out["scene"], out["A"] = scene, A
    return out


def test_frames(ep):
    assert ep["scene"].frame_end == 864
    assert ep["A"].SECONDS == 36.0


def test_seated(ep):
    from bvid import campsite as C
    R = ep["R"]
    for fr in range(1, 865):
        assert abs(R["root"][fr].z - C.LOG_TOP) < 0.03, ((fr - 1) / FPS)


def test_stick_in_hand(ep):
    R = ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        assert (R["stick_grip"][fr] - R["hand_R"][fr]).length < 0.08, t
        assert (R["marsh"][fr] - R["stick_tip"][fr]).length < 0.05, t


def test_story_state(ep):
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        if t < A.T_FWOOSH:
            assert R["marsh_mix"][fr] == 0, t
            assert R["tent_scale"][fr] == 1 and R["tent_burnt_scale"][fr] == 0, t
            assert R["pine_scale"][fr] == 1 and R["pine_burnt_scale"][fr] == 0, t
        if t > A.T_CLEAR:
            assert R["marsh_mix"][fr] > 0.95, t
            assert R["tent_scale"][fr] == 0 and R["tent_burnt_scale"][fr] == 1, t
            assert R["pine_scale"][fr] == 0 and R["pine_burnt_scale"][fr] == 1, t
        if t < A.T_CLEAR:
            assert R["tail_flame_scale"][fr] == 0, t
    assert R["tail_flame_scale"][f(33.0)] > 0.5


def test_no_rotation_snaps(ep):
    scene = ep["scene"]
    objs = {"ember": ep["ember"]["root"], "stick": ep["stick"]["root"]}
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
    e = ep["ember"]
    checks = [
        ("body", e["body"], lambda o: o.rotation_euler.y, 0.2),
        ("head pitch", e["head"], lambda o: o.rotation_euler.y, 0.3),
        ("head yaw", e["head"], lambda o: o.rotation_euler.z, 0.3),
        ("jaw", e["jaw"], lambda o: o.rotation_euler.y, 0.25),
        ("wing", e["wings"][0], lambda o: o.rotation_euler.y, 0.4),
        ("belly", e["belly"], lambda o: o.scale.x, 0.12),
        ("eye", e["eyes"][0], lambda o: o.scale.x, 0.25),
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
