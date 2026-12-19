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


def test_paws_planted(ep):
    """Standing or walking (not peeking, fishing, sitting or flying), every
    paw sits on the floor: the knees bend to take up the body's height."""
    A, R = ep["A"], ep["R"]
    for fr in range(1, 865):
        t = (fr - 1) / FPS
        if t < 3.2 or 4.5 < t < 6.8 or t > A.T_LEAP[0] - 0.1 or A.sitting(t) > 0 \
                or A.T_SNEEZE - 0.6 < t < A.T_SNEEZE + 0.5:
            continue
        for k in range(4):
            if k == 1 and t < 7.0:
                continue
            z = R["paw%d" % k][fr].z
            assert -0.01 < z < 0.075, (t, k, round(z, 3))


def test_knees_bend(ep):
    """The legs are jointed: a standing cat has soft knees, not stilts."""
    scene, c = ep["scene"], ep["cat"]
    scene.frame_set(int(9.5 * FPS) + 1)
    for kn in c["knees"]:
        assert abs(kn.rotation_euler.y) > 0.15


def test_spine_bends(ep):
    """Chest and hips pitch separately (the back curves)."""
    scene, c = ep["scene"], ep["cat"]
    seen = 0.0
    for fr in range(1, 865, 6):
        scene.frame_set(fr)
        seen = max(seen, abs(c["chest"].rotation_euler.y))
    assert seen > 0.2


def test_face_acts(ep):
    """Pounce's face shows the story: smug, shocked, cross, sad, determined."""
    A = ep["A"]
    lid, tilt, mouth, pupil = A.face(9.0)          # the feather trick: smug
    assert lid > -0.3 and mouth > 0.5
    lid, tilt, mouth, pupil = A.face(5.6)          # paw bubble pops: shock
    assert lid < -1.1 and pupil < 0.2
    lid, tilt, mouth, pupil = A.face(6.8)          # glare: angry
    assert tilt > 0.4 and mouth < -0.5
    lid, tilt, mouth, pupil = A.face(12.5)         # feather floats off: sad
    assert tilt < -0.5 and mouth < -0.5
    lid, tilt, mouth, pupil = A.face(23.5)         # crouch: hunting
    assert pupil > 0.9 and tilt > 0.3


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
        ("chest", c["chest"], lambda o: o.rotation_euler.y, 0.2),
        ("leg", c["legs"][0], lambda o: o.rotation_euler.y, 0.45),
        ("hind leg", c["legs"][2], lambda o: o.rotation_euler.y, 0.45),
        ("knee", c["knees"][0], lambda o: o.rotation_euler.y, 0.5),
        ("hind knee", c["knees"][3], lambda o: o.rotation_euler.y, 0.5),
        ("head pitch", c["head"], lambda o: o.rotation_euler.y, 0.3),
        ("head yaw", c["head"], lambda o: o.rotation_euler.z, 0.3),
        ("jaw", c["jaw"], lambda o: o.rotation_euler.y, 0.25),
        ("ear", c["ears"][0], lambda o: o.rotation_euler.x, 0.3),
        ("eye", c["eyes"][0], lambda o: o.scale.x, 0.25),
        ("lid", c["lids"][0], lambda o: o.rotation_euler.y, 0.45),
        ("lid tilt", c["lids"][0], lambda o: o.rotation_euler.x, 0.3),
        ("mouth", c["mouth"][0], lambda o: o.rotation_euler.x, 0.3),
        ("pupil", c["pupils"][0], lambda o: o.scale.y, 0.25),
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
