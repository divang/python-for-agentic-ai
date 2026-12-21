"""Use sets for unique items and comparisons between groups."""

print("Example 1: Find unique products ordered today")
ordered_products = ["Turmeric Powder", "Garam Masala", "Turmeric Powder"]
unique_products = set(ordered_products)
print("Products ordered:", sorted(unique_products))
print("Number of different products:", len(unique_products))

print("\nExample 2: Compare online and in-store catalogs")
online_products = {"Garam Masala", "Turmeric Powder"}
store_products = {"Garam Masala", "Cumin Powder"}
print("Sold in both places:", sorted(online_products & store_products))
print("Online only:", sorted(online_products - store_products))
print("All products:", sorted(online_products | store_products))

print("\nExample 3: Add a delivery city and check coverage")
delivery_cities = {"Delhi", "Jaipur"}
delivery_cities.add("Pune")
print("Delivers to Pune:", "Pune" in delivery_cities)
print("Delivery cities:", sorted(delivery_cities))
