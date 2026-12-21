#!/usr/bin/env bash
# Runs the local LLM proof of concept using the project's own Python environment.
set -euo pipefail
cd "$(dirname "$0")"

if [ -x .venv/bin/python ]; then
  PY=.venv/bin/python
elif [ -x .venv/Scripts/python.exe ]; then
  PY=.venv/Scripts/python.exe
else
  echo "ERROR: Setup has not been run yet. Run: bash setup.sh"
  exit 1
fi

# Without a .env file the POC uses local Ollama, so check that Ollama is reachable first.
uses_ollama=true
if [ -f .env ] && grep -qE '^[[:space:]]*OPENAI_BASE_URL=' .env &&
   ! grep -qE '^[[:space:]]*OPENAI_BASE_URL=.*(localhost|127\.0\.0\.1):11434' .env; then
  uses_ollama=false
fi
if [ -f .env ] && ! grep -qE '^[[:space:]]*OPENAI_BASE_URL=' .env &&
   grep -qE '^[[:space:]]*OPENAI_API_KEY=' .env &&
   ! grep -qE '^[[:space:]]*OPENAI_API_KEY=ollama[[:space:]]*$' .env; then
  uses_ollama=false
fi

if $uses_ollama && ! curl -s -m 3 http://localhost:11434/ >/dev/null 2>&1; then
  echo "ERROR: Ollama is not running. Open the Ollama app (or run 'ollama serve' in another terminal), then try again."
  exit 1
fi

echo "Asking the local AI model (the first reply can take up to a minute) ..."
"$PY" csv-ops-assistant/test_local_llm.py
