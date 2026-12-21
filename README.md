# Python for Agentic AI

Hands-on Python, Pandas & Streamlit tutorial for beginners building their first Agentic AI project.

## Quick Start (3 commands)

**Before you start:** install [Python](https://www.python.org/downloads/) (3.10+), [Ollama](https://ollama.com/download), and [Git](https://git-scm.com/downloads). Then download the AI model once with `ollama pull qwen2.5-coder:32b` (about 19 GB). Keep the Ollama app running.

```bash
git clone https://github.com/divang/python-for-agentic-ai.git && cd python-for-agentic-ai
bash setup.sh
bash run.sh
```

You should see a reply like:

```text
Model: qwen2.5-coder:32b
Reply: Hello, I am ready to teach Python and Pandas.
```

That's it! Your Python code just talked to an AI model running on your own computer. No API key is needed.

> **Windows:** run the commands in **Git Bash** (installed with Git).

## What Do These Commands Do? (Optional Reading)

You don't need this to get started. Come back when you're curious.

- **`setup.sh`** finds Python on your computer, creates a private Python environment in `.venv/` so this project's libraries don't mix with other projects, and installs the libraries from `requirements.txt`.
- **`run.sh`** runs [the POC script](./csv-ops-assistant/test_local_llm.py) with that environment. The script sends a short prompt to your local Ollama model and prints the reply.

To run Python files yourself, activate the environment first:

```bash
source .venv/bin/activate        # Windows (Git Bash): source .venv/Scripts/activate
python csv-ops-assistant/test_local_llm.py
```

### Troubleshooting
- **`Ollama is not running`**: open the Ollama app, or run `ollama serve` in another terminal.
- **`model not found`**: run `ollama pull qwen2.5-coder:32b`, or check the exact name with `ollama list`.
- **Computer is slow or runs out of memory**: the 32B model needs roughly 24 GB+ of RAM. Use a smaller one: run `ollama pull qwen2.5-coder:7b`, then create a `.env` file containing `MODEL_NAME=qwen2.5-coder:7b`.
- **`No module named ...`**: run `bash setup.sh` again, and use `bash run.sh` or activate `.venv` before running Python.
- **VS Code shows "Import could not be resolved"**: press `Cmd+Shift+P` (Windows: `Ctrl+Shift+P`), choose **Python: Select Interpreter**, then pick `.venv`.

### Use a Cloud Model Instead (Optional)
Copy the template with `cp .env.example .env`, put your real API key in `.env`, then run `bash run.sh`. Without a `.env` file, the POC uses local Ollama.

## Learning Order
1. `python-basics/` - Variables, data types, operators, strings
2. `data-structures/` - Lists, tuples, sets, dictionaries
3. `control-flow-functions/` - Conditionals, loops, functions, modules
4. `pandas-basics/` - Series, DataFrames, CSV filtering
5. `csv-ops-assistant/` - Mini Project: Streamlit + Pandas + LLM CSV Assistant

## Security Setup (Do This Before Your First Commit)

AI projects use API keys. If a key gets pushed to a public repo, bots can find and abuse it within minutes, and you may be billed for it.

### Golden rules
- **Never hardcode secrets in code.** Read them from environment variables with `os.getenv(...)`. Keep provider URLs configurable so learners can switch between Ollama and a cloud provider.
- **`.env` holds real secrets and stays on your machine.** It is listed in `.gitignore`.
- **`.env.example` holds placeholders only** (`your_api_key_here`). It is committed so others know which variables to set.
- **Never commit `.venv/`.** Recreate it from `requirements.txt` instead.

### 1. Confirm secrets are ignored
```bash
git check-ignore -v .env .venv/   # Each path should print a matching .gitignore rule
git ls-files -- .env .venv/       # Must print nothing: these paths must not be tracked or staged
```

If `git ls-files` shows either path, stop before committing. Adding a `.gitignore` rule does not untrack files.

### 2. Scan for leaked secrets with Gitleaks
[Gitleaks](https://github.com/gitleaks/gitleaks) detects API keys, tokens, and passwords.

```bash
brew install gitleaks                                  # macOS (see Gitleaks docs for Windows/Linux)

git add .
git diff --cached --name-only                         # Review exactly which files will be committed
gitleaks git --pre-commit --staged --redact --verbose  # Scan exactly what you are about to commit
gitleaks git --redact --verbose                        # Scan the full commit history
```

- `--redact` hides secret values in the output, so they are not exposed on screen or in logs.
- If a scan reports a leak or fails to run, stop and resolve it before committing or pushing.
- `gitleaks dir .` also scans ignored folders such as `.venv/`, so it may report false positives in third-party packages. Prefer the `git` commands above.

### 3. Automate the scan (optional, recommended)
In a standard clone with no existing pre-commit hook, add a local hook that blocks commits when the scan fails. If you already have a hook, integrate the Gitleaks command into it instead of replacing it.

```bash
(
set -C  # Do not overwrite an existing hook
cat > .git/hooks/pre-commit << 'EOF'
#!/bin/sh
exec gitleaks git --pre-commit --staged --redact --no-banner
EOF
) && chmod +x .git/hooks/pre-commit
```

### 4. Turn on GitHub protection
On GitHub, open **Settings > Advanced Security** (named **Code security** on some accounts) and enable:
- **Secret Protection / Secret scanning**: alerts you when a secret is found in the repo.
- **Push protection**: blocks a push that contains a known secret type.
- **Dependabot alerts**: warns you about vulnerable packages in `requirements.txt`.

### 5. If a secret was committed
1. **Revoke or rotate the key immediately** in the provider dashboard. Deleting it from the file is not enough; it stays in Git history.
2. Put the new key only in `.env`.
3. If you need to remove the secret from Git history, coordinate with collaborators and follow [GitHub's guide to removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Rewriting history does not make an exposed key safe to reuse.

### AI-specific safety tips
- **Use a local model for practice.** Ollama keeps prompts and data on your machine at no cost (see `.env.example`).
- **Don't send sensitive data to cloud LLMs.** Avoid real customer data, passwords, or personal information in prompts and sample CSVs.
- **Don't commit private datasets.** Use small, fake sample data for exercises.
- **Never run LLM-generated code blindly.** Avoid `eval()`/`exec()` on model output; review it first.
- **Set spending limits where supported** and configure usage alerts. A budget alert alone may not stop charges.
