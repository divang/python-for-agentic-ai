"""Filter a DataFrame to answer real questions about the masala business."""

from pathlib import Path

import pandas as pd

CSV_PATH = Path(__file__).parent / "data" / "masala_business" / "case02_orders.csv"

# Show all columns instead of hiding some behind "...".
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

orders = pd.read_csv(CSV_PATH)
columns = ["order_id", "order_date", "city", "sku", "quantity", "order_value_rupees", "status"]

print("Example 1: How many orders were cancelled? (one condition)")
cancelled = orders[orders["status"] == "cancelled"]
print("Cancelled orders:", len(cancelled))
print(cancelled[columns].head())

print("\nExample 2: Which Delhi orders were delivered? (AND with &)")
delhi_delivered = orders[(orders["city"] == "Delhi") & (orders["status"] == "delivered")]
print("Delivered Delhi orders:", len(delhi_delivered))
print(delhi_delivered[columns].head())

print("\nExample 3: Which orders had a big discount or failed payment? (OR with |)")
problems = orders[(orders["discount_pct"] >= 15) | (orders["cancel_reason"] == "payment_failed")]
print("Matching orders:", len(problems))
print(problems[["order_id", "sku", "discount_pct", "cancel_reason"]].head())

print("\nExample 4: Which orders are bulk orders of 10 or more packets?")
bulk = orders[orders["quantity"] >= 10]
print("Bulk orders:", len(bulk))
print("Channels that place bulk orders:", bulk["channel"].unique().tolist())

print("\nExample 5: Orders from a list of cities with isin")
west_cities = ["Mumbai", "Pune"]
west = orders[orders["city"].isin(west_cities)]
print("Mumbai and Pune orders:", len(west))

print("\nExample 6: Find every 200 g product with str.endswith")
big_packets = orders[orders["sku"].str.endswith("-200")]
print("SKUs sold in 200 g packets:", sorted(big_packets["sku"].unique()))

print("\nExample 7: Filter rows and pick columns together with loc")
big_website_orders = orders.loc[
    (orders["channel"] == "Website") & (orders["order_value_rupees"] >= 800),
    ["order_id", "sku", "quantity", "order_value_rupees"],
]
print("Website orders of Rs. 800 or more:", len(big_website_orders))
print(big_website_orders.head())

print("\nExample 8: Filter, then summarize")
stockouts = orders[orders["cancel_reason"] == "stockout"]
print("Orders lost to stockouts, by city:")
print(stockouts["city"].value_counts())
