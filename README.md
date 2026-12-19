# Python for Agentic AI

Hands-on Python, Pandas & Streamlit tutorial for beginners building their first Agentic AI project.

## Learning Order
1. `python-basics/` — Variables, data types, operators, strings
2. `data-structures/` — Lists, tuples, sets, dictionaries
3. `control-flow-functions/` — Conditionals, loops, functions, modules
4. `pandas-basics/` — Series, DataFrames, CSV filtering
5. `csv-ops-assistant/` — Mini Project: Streamlit + Pandas + LLM CSV Assistant

## Quick Setup
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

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
On GitHub, open **Settings → Advanced Security** (named **Code security** on some accounts) and enable:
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
