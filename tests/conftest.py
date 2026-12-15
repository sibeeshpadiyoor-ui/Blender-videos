"""Shared fixtures: a fresh, empty Blender scene in the painterly look."""
import dataclasses
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import bpy  # noqa: E402,F401
from bvid import scene as S  # noqa: E402
from bvid import toon as T  # noqa: E402
from bvid.formats import FORMATS, QUALITIES  # noqa: E402


def make_scene(fmt="reels", seconds=36.0):
    f = dataclasses.replace(FORMATS[fmt], fps=24)
    T.STYLE["look"] = "painterly"
    T._eye_mats.clear()
    return S.reset_scene(f, QUALITIES["draft"], seconds), f


@pytest.fixture
def fresh_scene():
    scene, _ = make_scene()
    return scene
