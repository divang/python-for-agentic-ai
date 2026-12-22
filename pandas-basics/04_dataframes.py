"""A DataFrame is a table: rows and named columns, like a spreadsheet."""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data" / "masala_business"

# Show all columns instead of hiding some behind "...".
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

print("Example 1: Build a small product catalog by hand")
catalog = pd.DataFrame(
    {
        "product": ["Garam Masala", "Turmeric Powder", "Chole Masala"],
        "packet_grams": [100, 200, 100],
        "price_rupees": [100, 140, 100],
    }
)
print(catalog)

print("\nExample 2: Load a year of orders from a CSV file and take a first look")
orders = pd.read_csv(DATA_DIR / "case02_orders.csv")
print("Rows and columns:", orders.shape)
print("Column names:", list(orders.columns))
print(orders.head(3))

print("\nExample 3: Check the data type of each column")
print(orders.dtypes)

print("\nExample 4: Select columns")
print(orders["city"].head(3))
print(orders[["order_id", "city", "quantity"]].head(3))

print("\nExample 5: Add a calculated column")
orders["price_per_packet"] = orders["order_value_rupees"] / orders["quantity"]
print(orders[["order_id", "sku", "quantity", "order_value_rupees", "price_per_packet"]].head())

print("\nExample 6: Summarize numeric columns")
print(orders[["quantity", "discount_pct", "order_value_rupees"]].describe().round(1))

print("\nExample 7: Load a second table from the same folder")
products = pd.read_csv(DATA_DIR / "case01_products.csv")
print(products)
