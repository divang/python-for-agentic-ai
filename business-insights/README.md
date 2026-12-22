# Business Insights: Dashboard vs AI Discovery

A masala shop keeps separate logs for orders, sales, revenue, payments, reconciliation, returns, complaints, fulfillment, and invoices. Each team has a dashboard, yet nobody connects the dots between them. This mini project shows how an AI model can find patterns across those logs, and how to check whether a paid model is worth paying for.

All data is fictional. It lives in [pandas-basics/data/masala_business/](../pandas-basics/data/masala_business/README.md).

| File | What it does |
| --- | --- |
| [insights_data.py](./insights_data.py) | Loads the 10 logs and builds the summary tables. The dashboard and the AI use the same numbers. |
| [dashboard.py](./dashboard.py) | Streamlit dashboard with charts, interactive Ollama prompts, and verified findings for comparison |
| [discover_insights.py](./discover_insights.py) | Sends the summary tables to a local or paid model and saves its findings as a report |
| [answer_key.py](./answer_key.py) | Calculates the verified findings with Pandas, so you can score each model |

Run everything from the project folder after `bash setup.sh`, with the environment active:

```bash
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
```

## Step 1: Look at the data visually

```bash
streamlit run business-insights/dashboard.py
```

Your browser opens the dashboard. Explore each tab:

- **Orders:** orders per day and per month (delivered vs cancelled)
- **Sales and profit:** net revenue and gross profit per month, profit or loss by product
- **Discounts:** margin and packets per order, discounted vs full price
- **Returns and complaints:** returned packets by reason, complaints by reason, returns per month
- **Operations:** late deliveries, cancellations by reason, orders by hub
- **Finance:** payment reconciliation and transactions that did not settle

Before going further, write down 3 findings of your own. What is going well, what is going wrong, and why did sales dip?

## Step 2: Ask the local model in the dashboard

1. Keep Ollama running and open **AI Discovery**. Select `qwen2.5-coder:32b` if it is installed, or `qwen2.5-coder:1.5b` for a smaller model.
2. Leave the question blank and click **Run AI** to ask for five findings. See what the model noticed that you did not see in the charts.
3. Try a question of your own, such as "Are late orders returned more often? Give me the two rates." Then make it more specific: "What do these rates tell me, and what do they not prove?"
4. Run the same question with the other model for a side-by-side comparison. Open **Reveal six Pandas-verified findings** to check the numbers. Compare the evidence and response time, not just how confident the replies sound.

The dashboard uses local Ollama only, no API key. It keeps results for the current browser session. Each request includes the summary tables and the current question, not earlier replies.

### Terminal alternative (saves reports to disk)

```bash
python business-insights/discover_insights.py
```

The script sends about 3,300 tokens of summary tables (never raw rows) to the model. The model must quote its evidence, give an alternative explanation, and suggest an action. Each run saves a report in `business-insights/reports/` (ignored by Git).

The default is the small starter model. If `setup.sh` suggested a bigger one for your computer, try it too:

```bash
python business-insights/discover_insights.py --model qwen2.5-coder:32b
```

To see exactly what the model receives, run `python business-insights/insights_data.py`.

## Step 3: Ask a paid model (optional)

Add these lines to your local `.env` (never commit it):

```dotenv
PAID_API_KEY=your_real_key
PAID_MODEL_NAME=gpt-6-luna
# PAID_BASE_URL=https://api.openai.com/v1      # change for other OpenAI-compatible providers
# PAID_INPUT_PRICE_PER_1M=...                  # optional, from your provider's pricing page
# PAID_OUTPUT_PRICE_PER_1M=...                 # adds an estimated cost to the report
```

Then run:

```bash
python business-insights/discover_insights.py --provider paid
```

Only the fictional summary tables are sent. With real business data, check your company's policy before sending anything to a cloud model.

## Step 4: Score every report

```bash
python business-insights/answer_key.py
```

The answer key lists 6 verified findings. Score each report with a table like this:

| Model | Time | Cost | Verified findings (out of 6) | Wrong numbers or math | Repeats what the dashboard already shows |
| --- | --- | --- | --- | --- | --- |
| your model | | | | | |

Count a finding only if its numbers match the answer key or a Pandas check. Also count useful findings that are outside the answer key but that you verified yourself.

### Example from one run on a 48 GB Mac

| Model | Time | Verified findings | Notes |
| --- | --- | --- | --- |
| qwen2.5-coder:1.5b (local) | 5 seconds | 0 of 6 | Generic advice ("add returns to the dashboard"), invented an impact of "100 orders" |
| qwen2.5-coder:32b (local) | 79 seconds | 2 of 6 | Found late deliveries vs returns and the Kitchen King discount loss. Missed West Hub in September and the Rs. 15 settlement pattern. Some impact arithmetic was wrong. |

Your results will differ by model version and settings. Treat this as an example, not a benchmark.

## Is a paid model worth it?

Do not decide from how confident or long the answer sounds. Compare:

- **Verified findings per run:** Does the paid model find patterns the local model missed, such as the hub breakdown or the settlement fee?
- **Errors:** How many numbers or calculations did you have to correct?
- **Cost per verified finding:** Total cost divided by verified findings. Compare it with the hours a person would need to find the same thing.
- **Speed and privacy:** Local models are free and keep data on your computer. Paid models may be faster and stronger, but your data leaves your computer.

A reasonable outcome: use the local model for routine weekly checks, and a paid model for a monthly deep review, with every finding verified in Pandas before anyone acts on it.

## Troubleshooting

- **The model ignores most of the tables:** your Ollama context may be too small for the 3,300-token brief. Quit the Ollama app, then start it from a terminal with `OLLAMA_CONTEXT_LENGTH=8192 ollama serve`.
- **`Model ... was not found`:** run the `ollama pull` command shown in the error.
- **`Set PAID_API_KEY`:** add your key to `.env` as shown in Step 3.
