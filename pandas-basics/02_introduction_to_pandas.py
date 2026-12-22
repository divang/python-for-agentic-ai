"""Answer the same business questions with plain Python and with pandas."""

import csv
from pathlib import Path

import pandas as pd

CSV_PATH = Path(__file__).parent / "data" / "masala_business" / "case02_orders.csv"

print("Example 1: Total value of delivered orders with plain Python")
total = 0
with open(CSV_PATH, newline="") as file:
    for row in csv.DictReader(file):
        if row["status"] == "delivered":
            total += int(row["order_value_rupees"])
print(f"Delivered order value: Rs. {total:,}")

print("\nExample 2: The same answer with pandas")
orders = pd.read_csv(CSV_PATH)
delivered = orders[orders["status"] == "delivered"]
print(f"Delivered order value: Rs. {delivered['order_value_rupees'].sum():,}")

print("\nExample 3: Questions that are short in pandas")
print("Delivered order value by city:")
print(delivered.groupby("city")["order_value_rupees"].sum().sort_values(ascending=False))
print("\nOrders by status:")
print(orders["status"].value_counts())

print("\nIntroduction to pandas")
print("- Reads CSV and Excel files in one line")
print("- Works on whole columns at once, without writing loops")
print("- Makes filtering, grouping, and summarizing short and readable")
