"""Use dictionaries to look up, add, and update named values."""

print("Example 1: Read and update a product record")
product = {"name": "Garam Masala", "packet_grams": 100, "stock": 24}
print("Product:", product["name"])
product["stock"] = product["stock"] - 3
product["sku"] = "GM-100"
print("Updated record:", product)

print("\nExample 2: Look up a product price")
prices_rupees = {"GM-100": 90, "TP-100": 65}
print("Price found for GM-100:", prices_rupees.get("GM-100", "Not listed"))
print("Price found for CP-100:", prices_rupees.get("CP-100", "Not listed"))

print("\nExample 3: Read delivery details from an order")
order = {
    "number": "ORD-101",
    "delivery": {"city": "Pune", "postal_code": "411001"},
}
print("Order number:", order["number"])
print("Delivery city:", order["delivery"]["city"])
