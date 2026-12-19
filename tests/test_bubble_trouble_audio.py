"""Bubble Trouble soundtrack: right length, loud enough, never clips or
wraps, and the music sits well under the effects."""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    with wave.open(str(ROOT / "output" / "audio" / name)) as w:
        assert w.getnchannels() == 2
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
    return pcm.astype(np.int32), sr


def _db(x):
    return 20 * np.log10(np.sqrt(np.mean((x / 32768.0) ** 2)) + 1e-12)


def test_audio_safe():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "bubble_trouble_audio.py")],
                   check=True, cwd=ROOT)
    x, sr = _load("bubble_trouble.wav")
    assert abs(len(x) / sr - 36.0) < 0.02
    assert np.abs(x).max() <= int(0.98 * 32767) + 1
    assert np.abs(np.diff(x, axis=0)).max() < 30000          # no wrapped samples
    assert -22 <= _db(x) <= -12
    m, _ = _load("bubble_trouble_music.wav")
    a, b = int(3 * sr), int(20 * sr)
    assert _db(m[a:b]) <= _db(x[a:b]) - 5, (_db(m[a:b]), _db(x[a:b]))
