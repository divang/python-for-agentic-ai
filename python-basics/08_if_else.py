"""Make decisions about stock, delivery, and order status."""

print("Example 1: Check whether an order can be filled")
requested_packets = 6
available_packets = 4
if requested_packets <= available_packets:
    print("Order can be filled.")
else:
    print(f"Only {available_packets} packets are available.")

print("\nExample 2: Show a stock status")
packets_in_stock = 3
if packets_in_stock == 0:
    print("Out of stock")
elif packets_in_stock <= 5:
    print("Low stock")
else:
    print("In stock")

print("\nExample 3: Decide whether to send a shipping confirmation")
payment_received = True
order_packed = False
if payment_received and order_packed:
    print("Send shipping confirmation.")
else:
    print("Wait until payment is received and the order is packed.")
