"""Night Owl: both birds stay on bark (hollow floor, branch or trunk) except
when they fly, the story lands (asleep, puffed up, the tree shakes on every
snore and knocks the woodpecker off), the faces act, and nothing snaps or
pops between frames."""
import math

import pytest

from conftest import make_scene

FPS = 24
N = 864


@pytest.fixture(scope="module")
def ep():
    scene, fmt = make_scene("reels")
    from animations import night_owl as A
    from bvid import forest as F
    out = A.build(scene, fmt)
    out["scene"], out["A"], out["F"] = scene, A, F
    return out


def ts():
    for fr in range(1, N + 1):
        yield fr, (fr - 1) / FPS


def test_frames(ep):
    assert ep["scene"].frame_end == N
    assert ep["A"].SECONDS == 36.0


def test_perched(ep):
    A, F, R = ep["A"], ep["F"], ep["R"]
    for fr, t in ts():
        if not (A.T_MOVE[0] <= t <= A.T_MOVE[0] + A.HOP_S):        # the owl's one hop
            assert abs(R["owl_foot_z"][fr] - F.BRANCH_Z) < 0.03, (t, R["owl_foot_z"][fr])
        p = R["rat_feet"][fr]
        if A.T_LAND + 0.05 <= t <= A.T_HOP[0]:                       # on the trunk
            assert abs(math.hypot(p.x, p.y) - F.TRUNK_R) < 0.03, t
        elif A.T_HOP[1] + 0.05 <= t <= A.T_SNORES[0]:                # on the branch
            assert abs(p.z - F.BRANCH_Z) < 0.03, (t, p.z)
        elif t >= A.T_RECLING + 0.05:                                # back on the trunk
            assert abs(math.hypot(p.x, p.y) - F.TRUNK_R) < 0.03, t
        if fr > 1:
            assert (R["owl_root"][fr] - R["owl_root"][fr - 1]).length < 0.12, t
            assert (R["rat_root"][fr] - R["rat_root"][fr - 1]).length < 0.25, t


def test_story_state(ep):
    A, F, R = ep["A"], ep["F"], ep["R"]
    f = lambda t: 1 + round(t * FPS)
    assert R["lid"][f(3.2)] >= 1.2                       # asleep in the hollow
    for t in (28.0, 31.0, 34.0, 35.9):
        assert R["lid"][f(t)] >= 1.2, t                  # asleep for the snores
    assert R["owl_scale"][f(21.5)] >= 1.6                # puffed up for the HOOO
    assert R["owl_scale"][f(26.0)] < 1.1                 # deflated
    for s in A.T_SNORES:
        assert max(R["canopy_off"][f(s + k / FPS)] for k in range(8)) > 0.02, s
        assert max(R["canopy_off"][f(s - 1.0 + k / FPS)] for k in range(6)) < 0.005, s
    s0 = A.T_SNORES[0]
    assert R["rat_feet"][f(s0 + 0.35)].z > F.BRANCH_Z + 0.08          # knocked off
    assert R["owl_root"][f(17.0)].x > F.BRANCH_X[0] + 0.6             # moved out along the branch


def test_no_rotation_snaps(ep):
    R = ep["R"]
    for k in ("owl_rot", "rat_rot"):
        for fr in range(2, N + 1):
            a, b = R[k][fr - 1], R[k][fr]
            ang = a.rotation_difference(b).angle
            assert min(ang, math.tau - ang) < 1.0, (k, fr)   # q and -q are one rotation


def test_no_pose_pops(ep):
    A, R = ep["A"], ep["R"]
    limits = {"head": 0.3, "lid": 0.7, "beak": 0.4, "wing": 0.6, "pupil": 0.3,
              "owl_scale": 0.12, "rat_lid": 0.8, "brow": 0.35}
    for k, lim in limits.items():
        for fr in range(2, N + 1):
            d = abs(R[k][fr] - R[k][fr - 1])
            assert d <= lim, (k, (fr - 1) / FPS, round(d, 3))
    for fr, t in ts():
        if not A.drumming(t):
            if fr > 1:
                assert abs(R["neck"][fr] - R["neck"][fr - 1]) <= 0.3, t
        assert abs(R["neck"][fr] - A.NECK_REST) <= 0.6, t


def test_face_acts(ep):
    A, R = ep["A"], ep["R"]
    f = lambda t: 1 + round(t * FPS)
    for a, b, mood, _ in A.FACE_OWL:
        t = (a + b) / 2
        if any(abs(t - x) < 0.25 for x in A.OWL_BLINKS):
            continue
        want = A.OWL_MOODS[mood]
        got = (R["lid_mood"][f(t)], R["tilt"][f(t)], R["beak_mood"][f(t)], R["pupil"][f(t)])
        for w, g in zip(want, got):
            assert abs(w - g) < 0.1, (mood, t, want, got)
    for a, b, mood, _ in A.FACE_RAT:
        t = (a + b) / 2
        assert abs(R["rat_lid_mood"][f(t)] - A.RAT_MOODS[mood]) < 0.1, (mood, t)
