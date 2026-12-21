"""Use tuples for fixed groups of related values."""

print("Example 1: Unpack a product label")
product_label = ("Garam Masala", 100)
product_name, packet_grams = product_label
print(f"{product_name} comes in a {packet_grams} g packet.")

print("\nExample 2: Check supported packet sizes")
supported_sizes = (50, 100, 200)
requested_size = 150
print("Smallest packet size:", supported_sizes[0])
print(f"Do we sell {requested_size} g packets?", requested_size in supported_sizes)

print("\nExample 3: Unpack a carton's dimensions")
carton_cm = (30, 20, 15)
length_cm, width_cm, height_cm = carton_cm
volume_cm3 = length_cm * width_cm * height_cm
print(f"Carton volume: {volume_cm3} cubic cm")
