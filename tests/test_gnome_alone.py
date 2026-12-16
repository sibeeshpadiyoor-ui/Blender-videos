"""Gnome Alone: the tomato is where the story needs it, Dig only ever shows
up out of a hole, Grumble's feet stay on the ground until he digs, and
nothing snaps or pops between frames."""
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
    from animations import gnome_alone as A
    out = A.build(scene, fmt)
    out["scene"], out["A"] = scene, A
    return out


def test_frames(ep):
    assert ep["scene"].frame_end == 864
    assert ep["A"].SECONDS == 36.0


def test_tomato_follows_story(ep):
    from bvid import garden as G
    R = ep["R"]
    home = Vector((G.STAKE[0], G.STAKE[1], G.TOMATO_Z))
    assert (R["tomato"][f(2.0)] - home).length < 0.05
    assert (R["tomato"][f(18.0)] - home).length < 0.05
    assert R["tomato"][f(23.0)].z < -0.2
    assert (R["tomato"][f(33.0)] - R["vine_top"][f(33.0)]).length < 0.3
    assert (R["cherry"][f(35.0)] - R["hat_tip"][f(35.0)]).length < 0.12


def test_dig_only_at_holes(ep):
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        i = R["mole_hole"][fr]
        if i < 0:
            assert R["mole_head_top"][fr].z < 0.05, ((fr - 1) / FPS)
        else:
            hx, hy = A.hole_xy(i)
            p = R["mole_root"][fr]
            assert math.hypot(p.x - hx, p.y - hy) < 0.22, ((fr - 1) / FPS, i)


def test_feet_on_ground(ep):
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        z = R["gnome_feet"][fr].z
        if t < A.T_DIG[0]:
            assert abs(z) < 0.03, (t, z)
        else:
            assert z >= -0.75, (t, z)


def test_no_rotation_snaps(ep):
    scene = ep["scene"]
    objs = {"gnome": ep["gnome"]["root"], "tomato": ep["tomato"],
            "cherry": ep["cherry"]}
    prev = {}
    for fr in range(1, 865):
        scene.frame_set(fr)
        for k, o in objs.items():
            q = o.matrix_world.to_quaternion()
            visible = o.matrix_world.to_scale().length > 1e-3
            if k in prev and visible and prev[k][1]:
                a = prev[k][0].rotation_difference(q).angle
                a = min(a, math.tau - a)
                assert a < 1.0, (k, round((fr - 1) / FPS, 2), round(a, 2))
            prev[k] = (q, visible)


def test_no_pose_pops(ep):
    scene = ep["scene"]
    g, m = ep["gnome"], ep["mole"]
    checks = [
        ("gnome body", g["body"], lambda o: o.rotation_euler.y, 0.2),
        ("gnome arm R", g["arms"][1], lambda o: o.rotation_euler.y, 0.9),
        ("gnome hat", g["hat"], lambda o: o.rotation_euler.y, 0.35),
        ("gnome jaw", g["jaw"], lambda o: o.rotation_euler.y, 0.2),
        ("gnome eye", g["eyes"][0], lambda o: o.scale.x, 0.2),
        ("mole z", m["root"], lambda o: o.location.z, 0.12),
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
