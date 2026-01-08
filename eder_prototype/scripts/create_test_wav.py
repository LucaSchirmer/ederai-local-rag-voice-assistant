#!/usr/bin/env python3
"""Create a short test WAV file (1s sine) for use with TEST_WAV.

Usage:
  python scripts/create_test_wav.py
This will create `eder_prototype/test_data/test.wav`.
"""
from pathlib import Path
import numpy as np
import soundfile as sf


OUT_DIR = Path(__file__).resolve().parents[1] / "test_data"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "test.wav"

def main():
    sr = 16000
    duration = 1.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # simple low-volume sine wave at 220Hz
    data = 0.05 * np.sin(2 * np.pi * 220 * t)
    data = data.astype('float32')
    sf.write(str(OUT_FILE), data, sr)
    print(f"Wrote test WAV: {OUT_FILE}")


if __name__ == '__main__':
    main()
