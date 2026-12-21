"""Group reusable calculations and label formatting into functions."""


def line_total(unit_price_rupees, quantity):
    return unit_price_rupees * quantity


def product_label(product_name, packet_grams=100):
    return f"{product_name} - {packet_grams} g"


def delivery_fee(subtotal_rupees):
    if subtotal_rupees >= 500:
        return 0
    return 40


print("Example 1: Reuse the same calculation for two products")
garam_total = line_total(90, 2)
turmeric_total = line_total(65, 3)
print(f"Garam Masala: Rs. {garam_total}")
print(f"Turmeric Powder: Rs. {turmeric_total}")

print("\nExample 2: Use a default value or supply your own")
print(product_label("Garam Masala"))
print(product_label("Turmeric Powder", packet_grams=200))

print("\nExample 3: Use one function's result to finish an order")
subtotal = garam_total + turmeric_total
print(f"Order total with delivery: Rs. {subtotal + delivery_fee(subtotal)}")
bulk_subtotal = line_total(90, 6)
print(f"Bulk order total with delivery: Rs. {bulk_subtotal + delivery_fee(bulk_subtotal)}")
