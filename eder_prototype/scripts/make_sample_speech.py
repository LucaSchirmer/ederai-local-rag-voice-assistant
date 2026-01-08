#!/usr/bin/env python3
"""Use the bundled Piper binary (if present) to synthesize a short spoken test WAV.

Writes: eder_prototype/test_data/sample_speech.wav

If Piper isn't present, prints instructions.
"""
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PIPER_ASSETS = ROOT / "assets" / "piper"
# Accept either a native piper binary or a Windows piper.exe (WSL can run .exe)
PIPER_BINARY = None
for name in ("piper", "piper.exe"):
    candidate = PIPER_ASSETS / name
    if candidate.exists():
        PIPER_BINARY = candidate
        break
OUT_DIR = ROOT / "test_data"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "sample_speech.wav"

TEXT = "Hello, this is a sample voice test for Eder AI."

def main():
    if PIPER_BINARY is None or not PIPER_BINARY.exists():
        print("No Piper binary found in:", PIPER_ASSETS)
        print("You can still use your own WAV and set TEST_WAV env var.")
        sys.exit(1)

    # Try to find a model file (.onnx or .ort)
    model = None
    for ext in ("*.onnx", "*.ort"):
        models = list(PIPER_ASSETS.glob(ext))
        if models:
            model = models[0]
            break

    if model is None:
        print("No Piper model (*.onnx/*.ort) found in:", PIPER_ASSETS)
        sys.exit(1)

    # When running under WSL and invoking a Windows .exe, convert paths to Windows format
    model_arg = str(model)
    out_arg = str(OUT_FILE)
    if platform.system() == "Linux" and str(PIPER_BINARY).endswith('.exe'):
        try:
            # use wslpath -w to convert Unix path to Windows path
            model_arg = subprocess.run(["wslpath", "-w", str(model)], capture_output=True, text=True, check=True).stdout.strip()
            out_arg = subprocess.run(["wslpath", "-w", str(OUT_FILE)], capture_output=True, text=True, check=True).stdout.strip()
        except Exception:
            # fall back to a simple /mnt/c/ -> C:\ conversion
            model_arg = str(model).replace("/mnt/", "").replace('/', '\\')
            out_arg = str(OUT_FILE).replace("/mnt/", "").replace('/', '\\')

    cmd = [str(PIPER_BINARY), "--model", model_arg, "--text", TEXT, "--output-file", out_arg]
    print("Running:", " ".join(cmd))
    try:
        # Run with working directory set to the piper assets so DLLs can be resolved
        proc = subprocess.run(cmd, check=False, capture_output=True, text=True, cwd=str(PIPER_ASSETS))
        if proc.returncode == 0:
            print("Wrote sample speech to:", OUT_FILE)
        else:
            print("Piper synthesis failed, returncode:", proc.returncode)
            if proc.stdout:
                print("stdout:\n", proc.stdout)
            if proc.stderr:
                print("stderr:\n", proc.stderr)
            sys.exit(proc.returncode)
    except Exception as e:
        print("Failed to run Piper:", repr(e))
        sys.exit(1)


if __name__ == '__main__':
    main()
