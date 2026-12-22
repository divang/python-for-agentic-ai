"""Load the masala shop logs and build the summary tables.

The dashboard and the AI discovery script both use these functions, so people
and models look at exactly the same numbers.
"""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "pandas-basics" / "data" / "masala_business"
LOG_FILES = {
    "products": "case01_products.csv",
    "orders": "case02_orders.csv",
    "fulfillment": "case03_fulfillment.csv",
    "sales": "case04_sales.csv",
    "invoices": "case05_invoices.csv",
    "transactions": "case06_transactions.csv",
    "returns": "case07_returns.csv",
    "complaints": "case08_complaints.csv",
    "revenue": "case09_revenue.csv",
    "reconciliation": "case10_reconciliation.csv",
}
DATE_COLUMNS = {
    "orders": ["order_date"],
    "fulfillment": ["promised_date", "shipped_date", "delivered_date"],
    "sales": ["sale_date"],
    "invoices": ["invoice_date"],
    "transactions": ["event_date"],
    "revenue": ["event_date"],
    "reconciliation": ["expected_settlement_date"],
    "returns": ["return_date"],
    "complaints": ["opened_date", "resolved_date"],
}


def load_logs():
    """Read every CSV into a dict of DataFrames, with dates parsed."""
    logs = {}
    for name, filename in LOG_FILES.items():
        logs[name] = pd.read_csv(DATA_DIR / filename, parse_dates=DATE_COLUMNS.get(name, []))
    return logs


def order_view(logs):
    """One row per order with fulfillment, return, and complaint details joined on."""
    orders = logs["orders"].merge(logs["products"][["sku", "product"]], on="sku", how="left")
    orders = orders.merge(logs["fulfillment"][["order_id", "hub", "promised_date", "delivered_date"]],
                          on="order_id", how="left")
    returns = logs["returns"].rename(columns={"quantity": "returned_packets", "reason": "return_reason"})
    orders = orders.merge(returns[["order_id", "returned_packets", "return_reason", "refund_rupees"]],
                          on="order_id", how="left")
    complaints = logs["complaints"].groupby("order_id").size().rename("complaints")
    orders = orders.merge(complaints, on="order_id", how="left")

    orders["returned_packets"] = orders["returned_packets"].fillna(0).astype(int)
    orders["refund_rupees"] = orders["refund_rupees"].fillna(0).astype(int)
    orders["complaints"] = orders["complaints"].fillna(0).astype(int)
    orders["delivered"] = orders["status"] == "delivered"
    orders["late"] = orders["delivered"] & (orders["delivered_date"] > orders["promised_date"])
    orders["returned"] = orders["returned_packets"] > 0
    orders["discounted"] = orders["discount_pct"] > 0
    orders["month"] = orders["order_date"].dt.to_period("M").astype(str)

    cost = logs["products"].set_index("sku")["unit_cost_rupees"]
    orders["cost_of_goods_rupees"] = orders["sku"].map(cost) * orders["quantity"]
    delivered = orders["delivered"]
    orders["net_revenue_rupees"] = (orders["order_value_rupees"] - orders["refund_rupees"]).where(delivered, 0)
    orders["gross_profit_rupees"] = (
        orders["net_revenue_rupees"] - orders["cost_of_goods_rupees"]
    ).where(delivered, 0)
    return orders


def daily_orders(orders):
    return orders.groupby("order_date").size().rename("orders")


def monthly_summary(orders):
    """Company-level month view: what a normal dashboard shows."""
    return orders.groupby("month").agg(
        orders=("order_id", "count"),
        delivered=("delivered", "sum"),
        cancelled=("status", lambda s: (s == "cancelled").sum()),
        net_revenue_rupees=("net_revenue_rupees", "sum"),
        gross_profit_rupees=("gross_profit_rupees", "sum"),
        returned=("returned", "sum"),
        late=("late", "sum"),
    )


def discount_summary(orders, by=("product",)):
    """Delivered orders split into discounted vs full price."""
    delivered = orders[orders["delivered"]]
    table = delivered.groupby([*by, "discounted"]).agg(
        orders=("order_id", "count"),
        packets=("quantity", "sum"),
        net_revenue_rupees=("net_revenue_rupees", "sum"),
        gross_profit_rupees=("gross_profit_rupees", "sum"),
        avg_discount_pct=("discount_pct", "mean"),
    )
    table["packets_per_order"] = (table["packets"] / table["orders"]).round(2)
    table["margin_pct"] = (100 * table["gross_profit_rupees"] / table["net_revenue_rupees"]).round(1)
    table["avg_discount_pct"] = table["avg_discount_pct"].round(1)
    return table


def returns_by_reason(logs):
    return logs["returns"].groupby("reason").agg(
        returns=("return_id", "count"),
        packets=("quantity", "sum"),
        refund_rupees=("refund_rupees", "sum"),
    ).sort_values("packets", ascending=False)


def complaints_by_reason(logs):
    return logs["complaints"]["reason"].value_counts().rename("complaints")


def cancellations_by_month(orders):
    cancelled = orders[orders["status"] == "cancelled"]
    return cancelled.groupby(["month", "cancel_reason"]).size().unstack(fill_value=0)


def delivery_return_rates(orders):
    """Return rate for on-time vs late deliveries."""
    delivered = orders[orders["delivered"]].copy()
    delivered["delivery"] = delivered["late"].map({True: "late", False: "on_time"})
    table = delivered.groupby("delivery").agg(
        delivered_orders=("order_id", "count"),
        returned_orders=("returned", "sum"),
        complaints=("complaints", "sum"),
    )
    table["return_rate_pct"] = (100 * table["returned_orders"] / table["delivered_orders"]).round(1)
    return table


def hub_month_summary(orders):
    """Operations by fulfillment hub and month."""
    table = orders.groupby(["hub", "month"]).agg(
        orders=("order_id", "count"),
        stockouts=("cancel_reason", lambda s: (s == "stockout").sum()),
        delivered=("delivered", "sum"),
        late=("late", "sum"),
        returned=("returned", "sum"),
        net_revenue_rupees=("net_revenue_rupees", "sum"),
    )
    table["late_pct"] = (100 * table["late"] / table["delivered"]).round(1)
    return table


def reconciliation_summary(logs):
    recon = logs["reconciliation"].merge(logs["transactions"][["transaction_id", "type"]],
                                         on="transaction_id", how="left")
    return recon.groupby(["type", "status"]).agg(
        transactions=("transaction_id", "count"),
        expected_rupees=("expected_rupees", "sum"),
        difference_rupees=("difference_rupees", "sum"),
    )


def mismatch_differences(logs):
    """How often each settlement difference amount appears (mismatches only)."""
    recon = logs["reconciliation"]
    return recon.loc[recon["status"] == "mismatch"].groupby("difference_rupees").size().rename("count")


def build_ai_brief(logs=None):
    """A compact, plain-text set of cross-log tables for an AI model to analyze."""
    logs = logs or load_logs()
    orders = order_view(logs)

    def section(title, table):
        return f"## {title}\n{table.to_string()}\n"

    hub_month = hub_month_summary(orders)[["orders", "stockouts", "late_pct", "returned", "net_revenue_rupees"]]
    parts = [
        "# Masala shop, fictional data, orders placed in 2025",
        "One SKU per order. Net revenue = order value minus refunds. "
        "Gross profit = net revenue minus cost of goods (returned packets are not resold).",
        section("Products (list price and unit cost per packet, rupees)", logs["products"].set_index("sku")),
        section("Monthly totals", monthly_summary(orders)),
        section("Delivered orders by product: discounted vs full price",
                discount_summary(orders)[["orders", "packets_per_order", "avg_discount_pct",
                                          "net_revenue_rupees", "gross_profit_rupees", "margin_pct"]]),
        section("Delivered orders by channel: discounted vs full price",
                discount_summary(orders, by=("channel",))[["orders", "packets_per_order",
                                                           "net_revenue_rupees", "margin_pct"]]),
        section("Operations by hub and month", hub_month),
        section("Return rate by delivery timeliness", delivery_return_rates(orders)),
        section("Returns by reason", returns_by_reason(logs)),
        section("Complaints by reason", complaints_by_reason(logs)),
        section("Payment reconciliation by transaction type and status", reconciliation_summary(logs)),
        section("Settlement mismatches: difference in rupees -> count", mismatch_differences(logs)),
    ]
    return "\n".join(parts)


if __name__ == "__main__":
    print(build_ai_brief())
