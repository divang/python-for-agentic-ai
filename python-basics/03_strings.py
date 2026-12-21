"""Clean, format, and read text used by a masala shop."""

print("Example 1: Clean a product search")
search_text = "  GaRaM Masala  "
clean_search = search_text.strip().lower()
print(f"Before: {search_text!r}")
print(f"After: {clean_search!r}")
print("Matches the catalog name:", clean_search == "garam masala")

print("\nExample 2: Format a product label")
product_name = "Garam Masala"
packet_grams = 100
price_rupees = 89.50
print(f"{product_name} | {packet_grams} g | Rs. {price_rupees:.2f}")

print("\nExample 3: Read parts of an order code")
order_code = "WEB-1042"
print("First character:", order_code[0])
print("Channel prefix:", order_code[:3])
print("Order number:", order_code.split("-")[1])
