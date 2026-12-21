"""Calculate prices and check rules with Python operators."""

print("Example 1: Calculate an order total")
unit_price_rupees = 90
quantity = 3
delivery_rupees = 40
subtotal_rupees = unit_price_rupees * quantity
print(f"Subtotal: Rs. {subtotal_rupees}")
print(f"With delivery: Rs. {subtotal_rupees + delivery_rupees}")

print("\nExample 2: Pack packets into cartons")
packets = 26
carton_size = 12
print("Full cartons:", packets // carton_size)
print("Packets left over:", packets % carton_size)

print("\nExample 3: Check whether an order can ship")
available_packets = 5
payment_received = True
has_enough_stock = quantity <= available_packets
print("Enough stock:", has_enough_stock)
print("Ready to ship:", has_enough_stock and payment_received)
print("Payment pending:", not payment_received)
print("Free delivery:", subtotal_rupees >= 500 or quantity >= 10)
