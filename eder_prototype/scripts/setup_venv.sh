#!/usr/bin/env bash
set -euo pipefail

# Create a venv in ./venv and install requirements.txt
PY=python3
if ! command -v "$PY" >/dev/null 2>&1; then
  PY=python
fi

echo "Using interpreter: $(command -v $PY)"
$PY -m venv venv

echo "Activating venv and installing dependencies..."
# shellcheck source=/dev/null
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Done. Activate with: source venv/bin/activate"
