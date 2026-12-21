# Python for Agentic AI

Hands-on Python, Pandas & Streamlit tutorial for beginners building their first Agentic AI project.

## Quick Start (3 commands)

**Before you start:** install [Python](https://www.python.org/downloads/) (3.10+), [Ollama](https://ollama.com/download), and [Git](https://git-scm.com/downloads). Open the Ollama app and keep it running.

```bash
git clone https://github.com/divang/python-for-agentic-ai.git && cd python-for-agentic-ai
bash setup.sh
bash run.sh
```

You should see a reply like:

```text
Model: qwen2.5-coder:1.5b
Reply: Hello, I am ready to teach Python and Pandas.
```

That's it! Your Python code just talked to an AI model running on your own computer. No `.env` file or API key is needed for the default local setup.

> **Windows:** run the commands in **Git Bash** (installed with Git).

## What Do These Commands Do? (Optional Reading)

You don't need this to get started. Come back when you're curious.

- **`setup.sh`** finds Python, creates the project's `.venv/` if needed, and installs the libraries from `requirements.txt` only if they aren't already satisfied. It also downloads a small starter AI model (`qwen2.5-coder:1.5b`, about 1 GB) and, based on your computer's RAM, suggests a bigger model you can try for better answers.
- **`run.sh`** runs [the POC script](./csv-ops-assistant/test_local_llm.py) with that environment. The script sends a short prompt to your local Ollama model and prints the reply.

To run Python files yourself, activate the environment first:

```bash
source .venv/bin/activate        # Windows (Git Bash): source .venv/Scripts/activate
python csv-ops-assistant/test_local_llm.py
```

### Troubleshooting
- **`Ollama is not running`**: open the Ollama app, or run `ollama serve` in another terminal.
- **`model not found`**: run `bash setup.sh` again, or check that `MODEL_NAME` in `.env` exactly matches a name from `ollama list`.
- **Computer is slow after switching to a bigger model**: remove the `MODEL_NAME` line from `.env` to go back to the starter model.
- **`No module named ...`**: run `bash setup.sh` again, and use `bash run.sh` or activate `.venv` before running Python.
- **VS Code shows "Import could not be resolved"**: press `Cmd+Shift+P` (Windows: `Ctrl+Shift+P`), choose **Python: Select Interpreter**, then pick `.venv`.

### Configure Local Ollama (Optional)

The POC uses these defaults. If you want to set them explicitly or choose another downloaded model, add or update these entries in your local `.env` before running `bash run.sh`:

```dotenv
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama
MODEL_NAME=qwen2.5-coder:1.5b
```

`ollama` is a placeholder for the Python client, not a secret.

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
