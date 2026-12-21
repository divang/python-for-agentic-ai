#!/usr/bin/env bash
# One-time setup: creates a private Python environment (.venv) and installs the libraries.
set -euo pipefail
cd "$(dirname "$0")"

MODEL="qwen2.5-coder:32b"

# Find a Python 3.10+ interpreter, whatever it is called on this machine.
PY=""
for candidate in python3 python py; do
  if command -v "$candidate" >/dev/null 2>&1 &&
     "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
    PY="$candidate"
    break
  fi
done
if [ -z "$PY" ]; then
  echo "ERROR: Python 3.10 or newer was not found. Install it from https://www.python.org/downloads/ and run this again."
  exit 1
fi
echo "Found $("$PY" --version)"

venv_python() {
  if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo .venv/Scripts/python.exe; fi
}

if [ ! -x "$(venv_python)" ]; then
  echo "Creating virtual environment in .venv ..."
  rm -rf .venv
  "$PY" -m venv .venv
fi

echo "Installing libraries (first run can take a minute) ..."
"$(venv_python)" -m pip install --quiet --upgrade pip
"$(venv_python)" -m pip install --quiet -r requirements.txt
echo "Libraries installed"

if ! command -v ollama >/dev/null 2>&1; then
  echo "WARNING: Ollama is not installed. Get it from https://ollama.com/download, then run: ollama pull $MODEL"
elif ! ollama list 2>/dev/null | grep -q "^$MODEL"; then
  echo "WARNING: Model $MODEL is not downloaded yet (about 19 GB). Run: ollama pull $MODEL"
else
  echo "Ollama model $MODEL is ready"
fi

echo
echo "Setup complete. Next, run: bash run.sh"
