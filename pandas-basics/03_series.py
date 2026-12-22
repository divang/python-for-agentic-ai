"""A Series is one column of data with labels (an index)."""

import pandas as pd

print("Example 1: Create a Series of prices")
prices = pd.Series([90, 120, 60, 85], name="price_rupees")
print(prices)

print("\nExample 2: Use product names as labels")
stock = pd.Series(
    {"Garam Masala": 24, "Turmeric Powder": 3, "Chole Masala": 0, "Cumin Powder": 12},
    name="packets_in_stock",
)
print(stock)
print("Garam Masala stock:", stock["Garam Masala"])

print("\nExample 3: Calculate on the whole Series at once")
print("Total packets:", stock.sum())
print("Average packets:", stock.mean())
print("Stock after receiving 10 packets of each product:")
print(stock + 10)

print("\nExample 4: Find products that need restocking")
needs_restock = stock[stock <= 5]
print(needs_restock)
