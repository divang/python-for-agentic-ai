"""Generate one year of fictional masala shop logs using only Python."""

import csv
from datetime import date, timedelta
from pathlib import Path
from random import Random


DATA_DIR = Path(__file__).parent / "data" / "masala_business"
YEAR = 2025
PRODUCTS = [
    # SKU, product, packet grams, price per packet, cost per packet
    ("GM-100", "Garam Masala", 100, 100, 58),
    ("TP-200", "Turmeric Powder", 200, 140, 80),
    ("KK-200", "Kitchen King Masala", 200, 200, 160),
    ("RC-100", "Red Chilli Powder", 100, 80, 46),
    ("CM-100", "Chole Masala", 100, 100, 62),
    ("SM-100", "Sambar Masala", 100, 100, 64),
]
ROUTES = [
    ("Delhi", "North Hub"),
    ("Jaipur", "North Hub"),
    ("Mumbai", "West Hub"),
    ("Pune", "West Hub"),
    ("Bengaluru", "South Hub"),
    ("Chennai", "South Hub"),
]


def record_payment(logs, rng, order_id, event_date, kind, amount):
    transaction_id = f"TXN-{len(logs['transactions']) + 1:05d}"
    logs["transactions"].append(
        (transaction_id, order_id, event_date, kind, amount)
    )
    if kind == "payment_failed":
        return

    settlement_date = event_date + timedelta(days=2)
    outcome = rng.random()
    if outcome < 0.02:
        settled, status = 0, "missing"
    elif outcome < 0.05 and kind == "capture":
        settled, status = amount - 15, "mismatch"
    else:
        settled, status = amount, "matched"
    logs["reconciliation"].append(
        (
            transaction_id, settlement_date, amount, settled,
            settled - amount, status,
        )
    )


def generate_logs():
    rng = Random(42)
    logs = {
        "orders": [],
        "fulfillment": [],
        "sales": [],
        "invoices": [],
        "transactions": [],
        "revenue": [],
        "reconciliation": [],
        "returns": [],
        "complaints": [],
    }
    start = date(YEAR, 1, 1)
    days_in_year = (date(YEAR + 1, 1, 1) - start).days
    for day_index in range(days_in_year):
        order_date = start + timedelta(days=day_index)
        promo_week = order_date.month in (3, 10, 12) and 8 <= order_date.day <= 14
        west_disruption = order_date.month == 9
        daily_orders = rng.randint(2, 6) + (4 if promo_week else 0)
        route_weights = [3, 2, 1, 1, 3, 2] if west_disruption else [3, 2, 3, 3, 3, 2]

        for _ in range(daily_orders):
            order_id = f"ORD-{len(logs['orders']) + 1:05d}"
            city, hub = rng.choices(ROUTES, weights=route_weights)[0]
            channel = rng.choices(("Website", "Marketplace", "Wholesale"), (5, 4, 1))[0]
            offer = promo_week and channel == "Website"
            sku, product, grams, price, cost = rng.choices(
                PRODUCTS, weights=[3, 2, 6, 2, 2, 2] if offer else [3, 2, 2, 2, 2, 2]
            )[0]
            discount_pct = (
                30 if offer and sku == "KK-200"
                else 15 if offer
                else rng.choices((0, 5, 10), (8, 1, 1))[0]
            )
            quantity = rng.randint(6, 15) if channel == "Wholesale" else rng.randint(1, 4)
            if offer:
                quantity += 1
            list_value = price * quantity
            discount = list_value * discount_pct // 100
            net = list_value - discount
            cost_of_goods = cost * quantity

            disrupted = west_disruption and hub == "West Hub"
            promised = order_date + timedelta(days=4)
            shipped = None
            delivered = None
            cancel_reason = ""
            outcome = rng.random()
            if outcome < 0.025:
                cancel_reason = "payment_failed"
            elif outcome < (0.25 if disrupted else 0.055):
                cancel_reason = "stockout"
            else:
                pack_days = rng.randint(3, 7) if disrupted else rng.randint(0, 2)
                shipped = order_date + timedelta(days=pack_days)
                delivered = shipped + timedelta(days=rng.randint(1, 3))

            campaign = "website_promo" if offer else "standard"
            status = "cancelled" if cancel_reason else "delivered"
            logs["orders"].append(
                (
                    order_id, order_date, city, channel, sku, quantity, list_value,
                    campaign, discount_pct, discount, net, status, cancel_reason,
                )
            )
            logs["fulfillment"].append((order_id, hub, promised, shipped, delivered, status))

            complaint_date = None
            complaint_reason = ""
            if delivered is None:
                if cancel_reason == "payment_failed":
                    record_payment(logs, rng, order_id, order_date, "payment_failed", 0)
                elif rng.random() < 0.45:
                    complaint_date = order_date + timedelta(days=1)
                    complaint_reason = "item_unavailable"
            else:
                logs["sales"].append(
                    (order_id, delivered, sku, quantity, list_value, discount, net, cost_of_goods)
                )
                logs["invoices"].append((f"INV-{order_id[4:]}", order_id, delivered, net))
                logs["revenue"].append((order_id, delivered, "sale", net, cost_of_goods))
                record_payment(logs, rng, order_id, delivered, "capture", net)

                late = delivered > promised
                if rng.random() < (0.33 if late else 0.08):
                    return_date = delivered + timedelta(days=rng.randint(1, 8))
                    return_quantity = rng.randint(1, quantity)
                    refund = net * return_quantity // quantity
                    reason = rng.choices(
                        ("late_delivery", "damaged_packaging", "wrong_item", "changed_mind"),
                        weights=[6, 3, 1, 1] if late else [0, 4, 2, 3],
                    )[0]
                    logs["returns"].append(
                        (
                            f"RET-{len(logs['returns']) + 1:05d}", order_id, sku,
                            return_date, return_quantity, reason, refund,
                        )
                    )
                    logs["revenue"].append((order_id, return_date, "refund", -refund, 0))
                    record_payment(logs, rng, order_id, return_date, "refund", -refund)
                    if rng.random() < 0.65:
                        complaint_date = return_date
                        complaint_reason = reason
                elif rng.random() < (0.35 if late else 0.05):
                    complaint_date = delivered + timedelta(days=1)
                    complaint_reason = "late_delivery" if late else "packaging_feedback"

            if complaint_date is not None:
                resolved = complaint_date + timedelta(days=rng.randint(1, 6))
                logs["complaints"].append(
                    (
                        f"CMP-{len(logs['complaints']) + 1:05d}", order_id,
                        complaint_date, complaint_reason, resolved,
                    )
                )
    return logs


def write_csv(filename, header, rows):
    with (DATA_DIR / filename).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(
        "case01_products.csv",
        ("sku", "product", "packet_grams", "list_price_rupees", "unit_cost_rupees"),
        PRODUCTS,
    )
    files = {
        "orders": ("case02_orders.csv", (
            "order_id", "order_date", "city", "channel", "sku", "quantity",
            "list_value_rupees", "campaign", "discount_pct", "discount_rupees",
            "order_value_rupees", "status", "cancel_reason",
        )),
        "fulfillment": ("case03_fulfillment.csv", (
            "order_id", "hub", "promised_date", "shipped_date", "delivered_date", "status",
        )),
        "sales": ("case04_sales.csv", (
            "order_id", "sale_date", "sku", "quantity", "list_value_rupees",
            "discount_rupees", "sale_value_rupees", "cost_of_goods_rupees",
        )),
        "invoices": ("case05_invoices.csv", (
            "invoice_id", "order_id", "invoice_date", "invoice_total_rupees",
        )),
        "transactions": ("case06_transactions.csv", (
            "transaction_id", "order_id", "event_date", "type", "amount_rupees",
        )),
        "returns": ("case07_returns.csv", (
            "return_id", "order_id", "sku", "return_date", "quantity", "reason",
            "refund_rupees",
        )),
        "complaints": ("case08_complaints.csv", (
            "complaint_id", "order_id", "opened_date", "reason", "resolved_date",
        )),
        "revenue": ("case09_revenue.csv", (
            "order_id", "event_date", "type", "revenue_rupees", "cost_of_goods_rupees",
        )),
        "reconciliation": ("case10_reconciliation.csv", (
            "transaction_id", "expected_settlement_date", "expected_rupees",
            "settled_rupees", "difference_rupees", "status",
        )),
    }
    print(f"Writing fictional shop data to {DATA_DIR}")
    logs = generate_logs()
    for name, (filename, header) in files.items():
        rows = logs[name]
        write_csv(filename, header, rows)
        print(f"{filename}: {len(rows)} rows")


if __name__ == "__main__":
    main()
