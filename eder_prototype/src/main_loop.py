import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from rag_engine import EderBrain

try:
    import soundfile as sf
    import sounddevice as sd
    _HAS_PY_PLAYBACK = True
except Exception:
    _HAS_PY_PLAYBACK = False


# Discover piper binary and model relative to this file
ROOT = Path(__file__).resolve().parents[1]
PIPER_ASSETS = ROOT / "assets" / "piper"
PIPER_BINARY = PIPER_ASSETS / ("piper.exe" if platform.system() == "Windows" else "piper")

# Try to auto-find a model (.onnx or .ort) in the piper assets folder
PIPER_MODEL = None
for ext in ("*.onnx", "*.ort"):
    models = list(PIPER_ASSETS.glob(ext))
    # Filter out non-voice models (skip libtashkeel)
    models = [m for m in models if 'tashkeel' not in m.name.lower()]
    if models:
        PIPER_MODEL = models[0]
        break

print("Loading models (this may take a moment)...")
asr_model = WhisperModel("tiny", device="cpu", compute_type="int8")
brain = EderBrain()


def _play_wav(path: Path):
    """Play a WAV file: prefer Python playback, fallback to platform players."""
    if _HAS_PY_PLAYBACK:
        data, sr = sf.read(str(path))
        sd.play(data, sr)
        sd.wait()
        return

    system = platform.system()
    if system == "Windows":
        # Use powershell Start-Process to open default player
        subprocess.run(["powershell", "-Command", f"Start-Process '{path}'"], check=False)
    elif system == "Darwin":
        subprocess.run(["afplay", str(path)], check=False)
    else:
        # Assume Linux
        # try aplay, then ffplay
        if shutil.which("aplay"):
            subprocess.run(["aplay", str(path)], check=False)
        else:
            subprocess.run(["ffplay", "-nodisp", "-autoexit", str(path)], check=False)


def speak(text: str):
    """Generate speech with pyttsx3 (cross-platform TTS).
    
    Piper is available as a fallback but disabled by default due to Windows runtime issues.
    """
    # Use pyttsx3 (pure Python, cross-platform, no external dependencies)
    try:
        import pyttsx3
        print("Speaking with pyttsx3...")
        engine = pyttsx3.init()
        # Optional: adjust speed/volume
        engine.setProperty('rate', 150)  # words per minute
        engine.say(text)
        engine.runAndWait()
        return
    except Exception as e:
        print('pyttsx3 TTS failed:', repr(e))
        return


def record_audio(duration=5, fs=16000):
    print("Listening...")
    # If TEST_WAV is set, use that WAV file instead of live recording (useful in WSL)
    test_wav = os.environ.get("TEST_WAV")
    if test_wav:
        test_path = Path(test_wav)
        if test_path.exists():
            print(f"Using test WAV for input: {test_path}")
            return str(test_path)
        else:
            print(f"TEST_WAV set but file not found: {test_wav}")
            return None
    if not _HAS_PY_PLAYBACK:
        # fallback: record with sounddevice only if available
        try:
            import sounddevice as sd_local
        except OSError as e:
            # Likely PortAudio not installed on the system
            print("Audio capture unavailable: PortAudio library not found.")
            print("On Debian/Ubuntu/WSL, run: sudo apt update && sudo apt install -y portaudio19-dev libsndfile1")
            print("On Fedora: sudo dnf install portaudio-devel libsndfile")
            print("On macOS: brew install portaudio libsndfile")
            print("On Windows, install the appropriate PortAudio binaries or use the bundled Piper playback.")
            return None

        recording = sd_local.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
        sd_local.wait()
        return recording.flatten()

    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    return recording.flatten()


def main():
    print("EderAI Prototype Ready. Press Ctrl+C to stop.")
    try:
        while True:
            input("Press Enter to speak (simulating wake word)...")

            # 1. Capture & Transcribe
            audio_data = record_audio()
            if audio_data is None:
                print("No audio captured; skipping this interaction.")
                continue

            # If TEST_WAV was used, audio_data is a file path (string) — pass it to the ASR model
            try:
                if isinstance(audio_data, str):
                    print(f"Transcribing file: {audio_data}")
                    segments, info = asr_model.transcribe(audio_data, beam_size=5)
                else:
                    segments, info = asr_model.transcribe(audio_data, beam_size=5)

                # Debug: show raw segments
                print("ASR segments:")
                segments_list = list(segments)  # Convert generator to list so we can iterate multiple times
                for s in segments_list:
                    try:
                        print(f"  [{s.start:.2f}-{s.end:.2f}] {s.text}")
                    except Exception:
                        print("  ", s)

                user_text = " ".join([getattr(s, 'text', str(s)) for s in segments_list]).strip()
            except Exception as e:
                print("ASR transcription failed:", repr(e))
                user_text = ""

            if not user_text:
                print(f"[DEBUG] No user text extracted; user_text='{user_text}'")
                continue
            print(f"User: {user_text}")

            # 2. RAG Processing
            print("Thinking...")
            try:
                response = brain.query(user_text)
                print(f"EderAI: {response}")
            except Exception as e:
                print(f"[ERROR] RAG query failed: {repr(e)}")
                continue

            # 3. Vocalize
            speak(response)

    except KeyboardInterrupt:
        print("\nStopping...")


if __name__ == "__main__":
    main()
