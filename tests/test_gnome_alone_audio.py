"""Gnome Alone soundtrack: right length, loud enough, never clips or wraps."""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def test_audio_safe():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "gnome_alone_audio.py")],
                   check=True, cwd=ROOT)
    with wave.open(str(ROOT / "output" / "audio" / "gnome_alone.wav")) as w:
        assert w.getnchannels() == 2
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
    assert abs(len(pcm) / sr - 36.0) < 0.02
    x = pcm.astype(np.int32)
    assert np.abs(x).max() <= int(0.98 * 32767) + 1
    assert np.abs(np.diff(x, axis=0)).max() < 30000          # no wrapped samples
    rms = np.sqrt(np.mean((x / 32768.0) ** 2))
    assert -22 <= 20 * np.log10(rms) <= -12
