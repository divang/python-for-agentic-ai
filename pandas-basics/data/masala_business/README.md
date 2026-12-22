# Masala Shop Analytics Dataset

These are fictional records for a masala shop, not data from a real business. Orders cover January through December 2025. Some deliveries, refunds, and settlements occur in early 2026. There are no personal details, credentials, or real transaction references.

## Read the files in order

Start with `case01` and work through `case10`. The numbers show the learning order, not the exact order in which events happened.

| File | One row per | What it tells you |
| --- | --- | --- |
| [case01_products.csv](./case01_products.csv) | SKU | What do we sell, and what does each packet cost us? |
| [case02_orders.csv](./case02_orders.csv) | Order | What did someone order, through which channel, and at what discount? |
| [case03_fulfillment.csv](./case03_fulfillment.csv) | Order | Which hub handled it, and did it arrive by the promised date? |
| [case04_sales.csv](./case04_sales.csv) | Delivered order | How many packets were sold, for how much, and at what cost before returns? |
| [case05_invoices.csv](./case05_invoices.csv) | Delivered order | What was the original invoice amount before any refund? |
| [case06_transactions.csv](./case06_transactions.csv) | Payment event | Which payments were captured, refunded, or failed? |
| [case07_returns.csv](./case07_returns.csv) | Return | How many packets came back, why, and how much was refunded? |
| [case08_complaints.csv](./case08_complaints.csv) | Complaint | What did the customer report, and when was it resolved? |
| [case09_revenue.csv](./case09_revenue.csv) | Sale or refund event | How did the sale or refund change revenue and gross profit? |
| [case10_reconciliation.csv](./case10_reconciliation.csv) | Capture or refund | Did the actual settlement match the expected amount? A missing settlement has zero settled. |

**Try one order:** Find `ORD-00022` in case02 and look up its SKU in case01. Follow the same order ID through delivery, the invoice, the partial return, and the complaint. In case06, find the payment and refund transaction IDs and look for them in case10.

Join the business logs on `order_id`, use `sku` to look up product names, and use `transaction_id` for payment reconciliation. Start with a left join from [case02_orders.csv](./case02_orders.csv) if you want to keep orders without returns or complaints. Before joining event logs, summarize each log per order to avoid counting the same sale twice.

### Reporting rules for this exercise

- Each order contains one SKU and may contain several packets. There is at most one return per order, and it can be partial.
- Orders are counted by `order_date`. Sales are recorded and paid on delivery; refunds are recorded on their own dates. To study 2025 orders through their full lifecycle, filter by order date before joining. To report 2025 revenue, filter the revenue events by event date instead.
- All amounts are whole rupees. The discount is rounded down on the order total. A partial return refund is rounded down in proportion to the packets returned.
- Net revenue is sales minus refunds. Gross profit or loss is net revenue minus cost of goods. Returned packs are treated as unsellable, so their cost is not reversed. This is not net profit: tax, shipping, fees, wages, and other expenses are not modeled.
- A late delivery has a `delivered_date` after `promised_date`. Cancelled orders have no delivery date; count cancellations separately.

## Start with charts, then investigate

1. **Order activity:** Plot daily order counts and monthly order counts for 2025. Show placed and delivered orders separately so a dip in delivered orders isn't automatically interpreted as lower demand.
2. **Sales and margins:** Plot delivered sales, net revenue, and gross profit or loss by month or product. Compare order count, packets sold, net revenue, and margin for discounted vs. full-price orders. Compare within the same product and channel where possible. Discounts, timing, and product mix vary together; the chart does not prove that the discount caused a change. There is no traffic data to measure conversion.
3. **Returns and complaints:** Chart returned **packets** (the `quantity` column in case07) by reason. Calculate the **order return rate** as returned orders divided by delivered orders. Compare on-time and late deliveries and inspect complaints separately.
4. **Operations and finance:** Compare sales dips with the same hub's stockout cancellations, late deliveries, complaints, and refunds. Compare with other hubs and nearby months before suggesting an explanation. Separately, list missing or mismatched settlements at transaction level.

## Later: compare local and paid models

[business-insights/](../../../business-insights/README.md) puts this into practice: a dashboard, a script that sends the same summary tables to a local or paid model, and an answer key to score each model's findings.

Use the dashboard as the baseline. Give both models the same schema, Pandas summaries, and questions. Ask for each finding's source tables, time period, denominator, supporting numbers, one alternative explanation, and an action the shop could test. Verify the claims in Pandas. Compare verified findings **not already visible on the dashboard**, incorrect claims, response time, and cost per verified useful finding. A longer answer is not evidence that the paid model is better. Use only these fictional records for any later cloud comparison.

The files are ready to use. To regenerate the same data from the project folder:

```bash
python3 pandas-basics/generate_masala_business_data.py
```

The generator uses a fixed random seed and overwrites only the dataset's ten CSV files.
