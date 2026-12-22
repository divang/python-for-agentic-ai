"""Reuse code with modules and packages instead of writing everything again."""

print("Example 1: Use a module from Python's standard library")
import math

packets_needed = 26
packets_per_carton = 12
cartons_needed = math.ceil(packets_needed / packets_per_carton)
print(f"Cartons needed for {packets_needed} packets: {cartons_needed}")

print("\nExample 2: Import only the names you need")
from datetime import date, timedelta

order_date = date(2026, 12, 1)
delivery_date = order_date + timedelta(days=4)
print("Order date:", order_date)
print("Expected delivery:", delivery_date)

print("\nExample 3: Give a module a short name with 'as'")
import statistics as stats

daily_packets_sold = [12, 18, 9, 15, 21]
print("Average packets per day:", stats.mean(daily_packets_sold))
print("Middle value (median):", stats.median(daily_packets_sold))

print("\nExample 4: Import our own module (shop_utils.py in this folder)")
import shop_utils

subtotal = shop_utils.line_total(90, 3)
fee = shop_utils.delivery_fee(subtotal)
print("Shop:", shop_utils.SHOP_NAME)
print("Subtotal:", shop_utils.format_rupees(subtotal))
print("Delivery fee:", shop_utils.format_rupees(fee))

print("\nExample 5: Use an installed package (pandas)")
import pandas as pd

print("pandas version:", pd.__version__)
print("Packages like pandas are installed with pip from requirements.txt.")
