"""Store and update values for a masala shop."""

print("Example 1: Product information")
product_name = "Garam Masala"
packet_grams = 100
price_rupees = 89.50
in_stock = True
restock_date = None

print(product_name, type(product_name).__name__)
print(packet_grams, type(packet_grams).__name__)
print(price_rupees, type(price_rupees).__name__)
print(in_stock, type(in_stock).__name__)
print(restock_date, type(restock_date).__name__)

print("\nExample 2: Update stock after a sale")
packets_in_stock = 24
packets_sold = 3
packets_in_stock = packets_in_stock - packets_sold
print("Packets left:", packets_in_stock)

print("\nExample 3: Convert text from an order form into a number")
quantity_text = "4"
quantity = int(quantity_text)
print("Total grams ordered:", quantity * packet_grams)
