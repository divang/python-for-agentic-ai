"""A small module of our own. Other lesson files import from here."""

SHOP_NAME = "Sample Masala Shop"
FREE_DELIVERY_FROM_RUPEES = 500
DELIVERY_FEE_RUPEES = 40


def line_total(unit_price_rupees, quantity):
    return unit_price_rupees * quantity


def delivery_fee(subtotal_rupees):
    if subtotal_rupees >= FREE_DELIVERY_FROM_RUPEES:
        return 0
    return DELIVERY_FEE_RUPEES


def format_rupees(amount):
    return f"Rs. {amount:,.2f}"
