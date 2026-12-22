"""Ask an AI model to discover findings in the masala shop data.

Usage (from the project folder, with .venv active):
    python business-insights/discover_insights.py                     # local Ollama model
    python business-insights/discover_insights.py --model qwen2.5-coder:32b
    python business-insights/discover_insights.py --provider paid     # paid model, see README

The model receives the same summary tables the dashboard is built from, never
raw rows or personal data. Each run saves a report to business-insights/reports/
so you can compare models side by side.
"""

import argparse
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, APITimeoutError, NotFoundError, OpenAI
from openai.types import CompletionUsage

from insights_data import build_ai_brief

REPORTS_DIR = Path(__file__).resolve().parent / "reports"

SYSTEM_PROMPT = """You are a senior business analyst for a small Indian masala (spice) shop.
The team already has a dashboard with monthly orders, sales, discounts, returns,
complaints, and payment status. Your job is to find what the dashboard hides:
connections ACROSS tables that a sales person, marketer, developer, statistician,
or founder would likely miss when looking at one chart at a time.

Rules:
- Use only numbers that appear in the tables. Do not invent data.
- Quote the exact table name and numbers behind every claim.
- Correlation is not causation. Give one alternative explanation for each finding.
- For open-ended discovery, skip obvious headline facts (for example "December had the most orders")."""

USER_PROMPT = """Here is the data:

{brief}

Give exactly 5 findings, most valuable first. Use this format for each:

### <number>. <short title>
- Type: opportunity, issue, or risk
- Evidence: <table name and exact numbers>
- Why the dashboard misses it: <one sentence>
- Alternative explanation: <one sentence>
- Action to test: <one concrete step, and which team owns it>
- Estimated impact: <rupees or orders, show the arithmetic>

End with one line: "Most urgent for the founder: <finding number and why>"."""

QUESTION_PROMPT = """Here is the data:

{brief}

Learner's question: {question}

Answer in plain language. Quote the table names and exact numbers, and show
any calculations. Say what the evidence does not prove and suggest one way
to check your answer. If the tables cannot answer the question, explain why."""


class DiscoveryError(Exception):
    """A model or configuration error that the learner can act on."""


def client_settings(provider: str, model_override: str | None) -> tuple[str, str, str]:
    if provider == "local":
        base_url = os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1")
        api_key = "ollama"  # Ollama ignores the key but the client needs a value.
        model = model_override or os.getenv("LOCAL_MODEL_NAME", "qwen2.5-coder:1.5b")
    else:
        base_url = os.getenv("PAID_BASE_URL", "https://api.openai.com/v1")
        api_key = os.getenv("PAID_API_KEY", "")
        model = model_override or os.getenv("PAID_MODEL_NAME", "gpt-6-luna")
        if not api_key or api_key.startswith("your_"):
            raise DiscoveryError("Set PAID_API_KEY in your .env file first (see .env.example).")
    return base_url, api_key, model


def ask_model(
    provider: str, model: str, brief: str, question: str = ""
) -> tuple[str, float, CompletionUsage | None]:
    base_url, api_key, model = client_settings(provider, model)
    prompt = QUESTION_PROMPT.format(brief=brief, question=question) if question else USER_PROMPT.format(brief=brief)
    started = time.perf_counter()
    try:
        with OpenAI(base_url=base_url, api_key=api_key, timeout=900) as client:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0,
            )
    except APITimeoutError as exc:
        raise DiscoveryError(f"{model} timed out. Try again or choose a smaller model.") from exc
    except APIConnectionError as exc:
        hint = "Open the Ollama app, then try again." if provider == "local" else "Check PAID_BASE_URL and your internet connection."
        raise DiscoveryError(f"Could not reach the model server. {hint}") from exc
    except NotFoundError as exc:
        hint = f"Run: ollama pull {model}" if provider == "local" else "Check PAID_MODEL_NAME."
        raise DiscoveryError(f"Model {model} was not found. {hint}") from exc
    except APIStatusError as exc:
        raise DiscoveryError(f"Model server returned HTTP {exc.status_code}. Check the server configuration and try again.") from exc

    content = response.choices[0].message.content if response.choices else None
    if not content or not content.strip():
        raise DiscoveryError(f"{model} returned no text. Try the request again.")
    return content, time.perf_counter() - started, response.usage


def estimated_cost(usage):
    """Return an estimated cost string if prices are set in .env, otherwise None."""
    input_price = os.getenv("PAID_INPUT_PRICE_PER_1M")
    output_price = os.getenv("PAID_OUTPUT_PRICE_PER_1M")
    if not (usage and input_price and output_price):
        return None
    cost = (usage.prompt_tokens * float(input_price) + usage.completion_tokens * float(output_price)) / 1_000_000
    return f"{cost:.4f} (in your provider's currency, from prices in .env)"


def main():
    parser = argparse.ArgumentParser(description="Discover business findings with an AI model.")
    parser.add_argument("--provider", choices=["local", "paid"], default="local")
    parser.add_argument("--model", help="Override the model name for this run.")
    args = parser.parse_args()

    load_dotenv()
    try:
        _, _, model = client_settings(args.provider, args.model)
        brief = build_ai_brief()
        print(f"Sending the data summary ({len(brief):,} characters) to {model} ({args.provider}) ...")
        print("A local model can take a few minutes. Please wait.")
        findings, seconds, usage = ask_model(args.provider, model, brief)
    except DiscoveryError as exc:
        sys.exit(f"ERROR: {exc}")
    details = [
        f"- Provider: {args.provider}",
        f"- Model: {model}",
        f"- Run at: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Response time: {seconds:.1f} seconds",
    ]
    if usage:
        details.append(f"- Tokens: {usage.prompt_tokens} in, {usage.completion_tokens} out")
    cost = estimated_cost(usage) if args.provider == "paid" else "0 (runs on your computer)"
    if cost:
        details.append(f"- Estimated cost: {cost}")

    report = "\n".join([
        f"# AI findings: {model}",
        "",
        *details,
        "",
        "Unverified model output. Check every number against the dashboard or Pandas before acting on it.",
        "",
        findings,
        "",
    ])
    REPORTS_DIR.mkdir(exist_ok=True)
    safe_model = re.sub(r"[^A-Za-z0-9._-]+", "-", model)
    report_path = REPORTS_DIR / f"{datetime.now():%Y%m%d-%H%M%S}-{args.provider}-{safe_model}.md"
    report_path.write_text(report, encoding="utf-8")

    print(report)
    print(f"Saved report: {report_path}")


if __name__ == "__main__":
    main()
