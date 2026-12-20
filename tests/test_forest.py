"""Night Owl cast and set: parts exist, sizes read right, both birds are
feathered (real strands), the eyes stay in proportion, the tree constants
hold and the film renderer is set up."""
import math
import random

from bvid import forest as F
from test_arctic import world_bbox

OWL = {"root", "body", "head", "face_disc", "tufts", "eyes", "lids", "brows",
       "pupils", "beak_top", "beak_low", "wings", "feet", "tail"}
RAT = {"root", "body", "neck", "head", "cap", "beak", "eyes", "lids", "pupils",
       "wings", "tail", "feet"}


def test_builders_return_parts(fresh_scene):
    o = F.owl()
    assert OWL <= set(o)
    for k in ("tufts", "eyes", "lids", "brows", "pupils", "wings", "feet"):
        assert len(o[k]) == 2, k
    r = F.woodpecker()
    assert RAT <= set(r)
    for k in ("eyes", "lids", "pupils", "wings"):
        assert len(r[k]) == 2, k
    assert F.leaf("L", 0.12) is not None


def test_sizes(fresh_scene):
    lo, hi = world_bbox(F.owl()["root"])
    assert -0.03 <= lo.z <= 0.02, lo.z
    assert 0.38 <= hi.z - lo.z <= 0.52, hi.z - lo.z
    lo, hi = world_bbox(F.woodpecker()["root"])
    assert 0.18 <= hi.z - lo.z <= 0.28, hi.z - lo.z


def test_constants():
    assert F.TRUNK_R == 0.45
    assert F.BRANCH_Z == F.HOLLOW[2]
    assert F.BRANCH_X[0] >= F.TRUNK_R - 0.1 and F.BRANCH_X[1] - F.BRANCH_X[0] >= 1.0
    assert F.RAT_CLING[2] >= F.HOLLOW[2] + 0.4
    assert abs(math.hypot(F.RAT_CLING[0], F.RAT_CLING[1]) - F.TRUNK_R) < 1e-6
    assert F.HOLLOW[1] < 0 and abs(F.HOLLOW[0]) < 1e-6


def test_eyes_in_proportion():
    assert F.OWL_EYE_R <= 0.45 * F.OWL_FACE_HALF
    assert F.RAT_EYE_R <= 0.3 * F.RAT_HEAD_R


def test_feathered(fresh_scene):
    def hair_systems(root):
        n = 0
        stack = [root]
        while stack:
            ob = stack.pop()
            n += sum(1 for p in ob.particle_systems if p.settings.type == "HAIR"
                     and p.settings.render_type == "PATH")
            stack.extend(ob.children)
        return n
    assert hair_systems(F.owl()["root"]) >= 6
    assert hair_systems(F.woodpecker()["root"]) >= 4


def test_forest_set(fresh_scene):
    s = F.forest_set(fresh_scene, random.Random(1))
    for k in ("trunk", "branch", "canopy", "hollow", "tree"):
        assert s[k] is not None, k
    sc = fresh_scene
    assert sc.render.engine == "CYCLES"
    assert sc.cycles.samples == 32 and sc.cycles.use_denoising
    assert sc.render.use_persistent_data
    assert sc.camera is None or sc.camera.data.dof.use_dof
