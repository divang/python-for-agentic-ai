# Standard Library (built into Python - no `pip install` needed)
# Capability: Gives Python access to operating-system-level features such as reading
# environment variables (`os.getenv`), inspecting paths, and handling system-level
# configuration without external dependencies.
import os

# Third-Party Library (`python-dotenv`, installed via `pip install python-dotenv`)
# Capability: Loads key-value pairs from a local `.env` file into `os.environ`.
# Why beginners need it: Keeps secrets (API keys) and local settings (like Ollama's
# URL or model name) out of source code and Git commits.
from dotenv import load_dotenv

# Third-Party SDK (`openai`, installed via `pip install openai`)
# Capability: Official client for the OpenAI Chat Completions / Responses APIs and
# any OpenAI-compatible server (including local Ollama via `base_url`).
# Why beginners need it: Handles HTTP requests, JSON serialization, auth headers,
# retries, and typed response objects so you don't write raw `requests` calls.
from openai import OpenAI

# ------------------------------------------------------------------------------
# 1. Load Configuration Safely (Never hardcode API keys or URLs in code)
# ------------------------------------------------------------------------------
# load_dotenv() reads your local `.env` file and injects its key-value pairs
# into Python's environment variables (os.environ).
# Because `.env` is listed in `.gitignore`, secrets stay on your machine.
load_dotenv()

# ------------------------------------------------------------------------------
# 2. Initialize an OpenAI-Compatible Client
# ------------------------------------------------------------------------------
# The `OpenAI` SDK doesn't have to talk to OpenAI's cloud servers.
# By overriding `base_url` to http://localhost:11434/v1, the exact same Python
# code sends HTTP POST requests to your LOCAL Ollama server instead.
# Ollama accepts any non-empty `api_key` (e.g., "ollama") because it runs locally.
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)

# Pull the model name from `.env` so switching between local Ollama and cloud
# models (e.g., OpenAI) requires zero code changes.
model = os.getenv("MODEL_NAME", "qwen2.5-coder:1.5b")

# ------------------------------------------------------------------------------
# 3. Send a Stateless Chat Completion Request
# ------------------------------------------------------------------------------
# Internally, the SDK converts this call into an HTTP POST request to:
#   http://localhost:11434/v1/chat/completions
# with a JSON body containing the model name, messages array, and parameters.
#
# Important mental model: LLMs are STATELESS. The model remembers nothing
# between calls - it only sees the exact `messages` list you send right now.
resp = client.chat.completions.create(
    model=model,
    messages=[
        # `system` message sets the rules, persona, and output constraints.
        {"role": "system", "content": "Reply in one short sentence."},
        # `user` message is the actual prompt/question for this turn.
        {"role": "user", "content": "Say hello and confirm you are ready to teach Python and Pandas."},
    ],
    # `temperature=0` makes token sampling deterministic (lowest randomness),
    # which is ideal for coding, data analysis, and reliable teaching demos.
    temperature=0,
)

# ------------------------------------------------------------------------------
# 4. Parse the Returned JSON Response
# ------------------------------------------------------------------------------
# Ollama runs the model weights on your GPU/unified memory, generates tokens
# one by one, and sends back a JSON response matching OpenAI's schema.
# `choices` is a list of generated completions (length 1 by default).
# `choices[0].message.content` holds the final plain-text string.
print(f"Model: {model}")
print("Reply:", resp.choices[0].message.content)