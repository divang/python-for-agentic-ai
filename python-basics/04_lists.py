"""Use lists for collections where order matters and items can change."""

print("Example 1: Update a shopping cart")
cart = ["Garam Masala", "Turmeric Powder"]
print("First product:", cart[0])
cart.append("Cumin Powder")
cart.remove("Turmeric Powder")
print("Updated cart:", cart)
print("Products in the cart:", len(cart))

print("\nExample 2: Update a packing queue")
packing_queue = ["ORD-101", "ORD-102", "ORD-103"]
packed_order = packing_queue.pop(0)
print("Packed:", packed_order)
print("Still waiting:", packing_queue)

print("\nExample 3: Summarize packet counts from recent orders")
packet_counts = [2, 5, 3, 5]
print("Packets sold:", sum(packet_counts))
print("Largest order:", max(packet_counts))
print("Counts from smallest to largest:", sorted(packet_counts))
