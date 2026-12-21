#!/usr/bin/env bash
# One-time setup: creates a private Python environment (.venv) and installs the libraries.
set -euo pipefail
cd "$(dirname "$0")"

MODEL="qwen2.5-coder:1.5b"   # Small starter model (about 1 GB) that runs on most laptops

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

if "$(venv_python)" -m pip --disable-pip-version-check install \
    --dry-run --no-index --quiet -r requirements.txt >/dev/null 2>&1; then
  echo "Required libraries are already installed."
else
  echo "Checking and installing required libraries ..."
  "$(venv_python)" -m pip install --quiet -r requirements.txt
  echo "Libraries installed"
fi

has_model() {
  ollama list 2>/dev/null | awk 'NR > 1 { print $1 }' | grep -qxF "$1"
}

ram_gb() {
  if [ "$(uname)" = "Darwin" ]; then
    echo $(( $(sysctl -n hw.memsize) / 1073741824 ))
  elif [ -r /proc/meminfo ]; then
    awk '/^MemTotal:/ { printf "%d", $2 / 1048576 }' /proc/meminfo
  fi
}

# A model's memory use is roughly its download size plus some overhead.
suggest_model() {
  if [ "$1" -ge 32 ]; then echo "qwen2.5-coder:32b (about 20 GB download)"
  elif [ "$1" -ge 16 ]; then echo "qwen2.5-coder:7b (about 5 GB download)"
  fi
}

if [ -f .env ] && grep -qE '^[[:space:]]*MODEL_NAME=' .env; then
  echo "Using MODEL_NAME from your .env file, so the starter model is not downloaded."
elif ! command -v ollama >/dev/null 2>&1; then
  echo "WARNING: Ollama is not installed. Get it from https://ollama.com/download, then run: bash setup.sh"
elif ! curl -s -m 3 http://localhost:11434/ >/dev/null 2>&1; then
  echo "WARNING: Ollama is not running. Open the Ollama app (or run 'ollama serve' in another terminal), then run: bash setup.sh"
elif has_model "$MODEL"; then
  echo "Ollama model $MODEL is ready"
else
  echo "Downloading starter model $MODEL (about 1 GB) ..."
  ollama pull "$MODEL"
  echo "Ollama model $MODEL is ready"
fi

RAM="$(ram_gb || true)"
if [ -n "$RAM" ]; then
  BIGGER="$(suggest_model "$RAM")"
  echo
  echo "Your computer has about $RAM GB of RAM."
  if [ -n "$BIGGER" ]; then
    echo "Optional: for better answers, you can try a bigger model: ${BIGGER}"
    echo "  1. ollama pull ${BIGGER%% *}"
    echo "  2. Add this line to a .env file in this folder: MODEL_NAME=${BIGGER%% *}"
  else
    echo "The starter model is a good fit for this computer."
  fi
fi

echo
echo "Setup complete. Next, run: bash run.sh"
