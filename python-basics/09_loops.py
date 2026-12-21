"""Repeat work for each product, order, or label."""

print("Example 1: List products with a for loop")
products = ["Garam Masala", "Turmeric Powder", "Cumin Powder"]
for product in products:
    print("Available:", product)

print("\nExample 2: Number packing labels with range")
labels_needed = 3
for label_number in range(1, labels_needed + 1):
    print(f"Label {label_number} of {labels_needed}")

print("\nExample 3: Count down the packets left to pack")
packets_left = 3
while packets_left > 0:
    packets_left -= 1
    print("Packed one packet. Remaining:", packets_left)

print("\nExample 4: Add up all orders for the day")
order_totals_rupees = [180, 65, 270]
daily_total_rupees = 0
for order_total_rupees in order_totals_rupees:
    daily_total_rupees += order_total_rupees
print(f"Daily sales: Rs. {daily_total_rupees}")
