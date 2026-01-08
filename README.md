# ederai-local-rag-voice-assistant (Prototype for course Project IA at the ENSIMAG)[PS French people say IA not AI : )]
eder-offline-rag implements a "Local-First" Retrieval-Augmented Generation (RAG) pipeline designed for privacy-critical healthcare contexts. It functions as a prototype for EderAI, a voice assistant for Alzheimer's caregivers that runs entirely offline without cloud dependencies.

(Prototype for Project IA)


## Using Piper on Windows for a more sympathetic voice

This project includes Piper assets and a Windows build to provide a more natural / sympathetic TTS voice for the assistant.

- `piper/`: espeak-ng data, voices, and related assets.
- **Note**: By default, the assistant uses `pyttsx3` (Windows SAPI) for TTS, which is simple and requires no additional setup.
- To use Piper instead, you'll need to:
  1. Download a voice model: `en_US-lessac-medium.onnx` (see instructions below)
  2. Uncomment the Piper code in `main_loop.py` and disable pyttsx3

Quick notes:

- **Default (pyttsx3)**: Works immediately with Windows SAPI voices — no downloads needed.
- **Optional (Piper)**: Download a voice model for a more natural voice. See "Install Piper & Ollama" section below.
- Voice assets and language data are under the `piper/` directory — you can add or swap voices there.
- If you'd like, I can add step-by-step Windows run instructions or show how to switch voices in the app.

## Setup & Scripts

This repository includes helper scripts to create a Python virtual environment and install the minimal dependencies required to run the tests and prototype.

- `requirements.txt`: minimal Python packages used by the tests (see file).
- `scripts/setup_venv.sh`: Bash/WSL script that creates a `venv` folder and installs packages from `requirements.txt`.
- `scripts/setup_venv.ps1`: PowerShell script that creates a `venv` and installs packages on Windows.

### Quick Start

**On Windows:**
```powershell
# 1. Create virtual environment and install dependencies
.\scripts\setup_venv.ps1

# 2. Activate the environment
.\venv\Scripts\Activate.ps1

# 3. Make sure Ollama is running (in another terminal)
ollama serve

# 4. (In a third terminal) Populate the knowledge base
python eder_prototype\src\data_ingest.py

# 5. Start the voice assistant
python eder_prototype\src\main_loop.py
```

Then press Enter to speak, and the assistant will transcribe, process, and respond!

What the scripts do

- `scripts/setup_venv.sh` (for Linux / macOS / WSL):

```bash
# creates a venv directory at ./venv
# activates it and installs packages from requirements.txt
./scripts/setup_venv.sh
```

- `scripts/setup_venv.ps1` (for Windows PowerShell):

```powershell
# creates a venv directory at .\venv and installs requirements
.\scripts\setup_venv.ps1
```

After running the script, activate the venv:

```bash
# WSL / macOS / Linux
source venv/bin/activate

# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

### Populate Knowledge Base

Before running the assistant, load the example knowledge base:

```powershell
python eder_prototype\src\data_ingest.py
```

This adds sample Alzheimer's caregiving knowledge to ChromaDB. You can edit `data_ingest.py` to add your own documents.

Notes & troubleshooting

- `sentence-transformers` downloads model weights on first use; expect extra time and network access when running tests that instantiate the embedder.
- The assistant uses `pyttsx3` for text-to-speech by default (Windows SAPI), which requires no additional setup.
- If you want a more natural voice with Piper, download a voice model (see "Install Piper & Ollama" below) and uncomment the Piper code in `main_loop.py`.
- If audio playback fails, ensure `sounddevice` and `soundfile` are installed and that your system audio drivers are configured.

If you want, I can add a one-step test script that runs `src/test_scripts/test_brain.py` inside the venv after setup.

## Install Piper & Ollama

The prototype uses Piper for TTS and Ollama (Mistral) as an optional local LLM. If you don't have them installed, follow the short instructions below.

- Piper (TTS):
	- **Default**: The assistant uses `pyttsx3` (Windows SAPI) for text-to-speech. No setup required.
	- **Optional (Advanced)**: For a more natural voice, download a Piper voice model:
	
	```powershell
	cd eder_prototype\assets\piper
	Invoke-WebRequest -Uri "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx" -OutFile "en_US-lessac-medium.onnx"
	```
	
	Then uncomment the Piper code in `main_loop.py` (in the `speak()` function).
	
	- To install/build yourself or get other models, see the official repo: https://github.com/rhasspy/piper and download prebuilt releases for your platform.
	- Place voice model files (*.onnx, *.ort) into `eder_prototype/assets/piper`.

- Ollama (Local LLM):
	- **Required** for the assistant to generate responses.
	- Install on Windows: follow instructions at https://ollama.com or use the installer for Windows.
	- After installing, pull the Mistral model:

```powershell
ollama pull mistral
ollama run mistral   # interactive check
```

	- Start Ollama server:
	
	```powershell
	ollama serve
	```

	- If you run Python inside WSL but Ollama is on Windows, set `OLLAMA_API_URL` inside WSL to point at the Windows host (example shown below) so the code can reach the Ollama HTTP endpoint:

```bash
# Example (WSL) - replace <WIN_IP> with your Windows host IP or try host.docker.internal
export OLLAMA_API_URL="http://host.docker.internal:11434"
```

Notes:

- If Ollama is unavailable to the Python process, the code will try a few fallbacks (CLI or simple retrieval-only answers). For full LLM responses run Ollama where your Python process can reach it.
- If you want, I can add exact commands to run Ollama as a background service and ensure it listens on port 11434 so WSL can call it. Tell me which OS you primarily run Python from (Windows PowerShell or WSL/Linux).