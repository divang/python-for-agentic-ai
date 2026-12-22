"""Print verified findings, calculated with Pandas, to score AI model reports.

Run after you have your own guesses and model reports, then count how many of
these each model found with correct numbers:
    python business-insights/answer_key.py
"""

from collections.abc import Iterator

from insights_data import (
    delivery_return_rates,
    discount_summary,
    hub_month_summary,
    load_logs,
    order_view,
    reconciliation_summary,
)


def verified_findings(logs, orders) -> Iterator[tuple[str, str]]:
    by_product = discount_summary(orders)
    kk_full = by_product.loc[("Kitchen King Masala", False)]
    kk_disc = by_product.loc[("Kitchen King Masala", True)]
    yield (
        "Discount turns Kitchen King Masala into a loss",
        f"Full price margin {kk_full['margin_pct']}%, discounted margin {kk_disc['margin_pct']}%\n"
        f"Discounted gross profit: Rs. {int(kk_disc['gross_profit_rupees']):,} on Rs. {int(kk_disc['net_revenue_rupees']):,} revenue",
    )

    by_channel = discount_summary(orders, by=("channel",))
    web_full = by_channel.loc[("Website", False)]
    web_disc = by_channel.loc[("Website", True)]
    yield (
        "Website discounts add few packets per order but cut margin by about half",
        f"Packets per order {web_full['packets_per_order']} -> {web_disc['packets_per_order']}, "
        f"margin {web_full['margin_pct']}% -> {web_disc['margin_pct']}%",
    )

    hub_month = hub_month_summary(orders)
    worst_hub, worst_month = hub_month["late_pct"].idxmax()
    worst = hub_month.loc[(worst_hub, worst_month)]
    typical = hub_month.loc[worst_hub].drop(worst_month)
    yield (
        f"A sales dip coincides with an operations breakdown at one hub: {worst_hub} in {worst_month}",
        f"Late deliveries {worst['late_pct']}% (other months average {typical['late_pct'].mean():.1f}%)\n"
        f"Orders {int(worst['orders'])} vs {typical['orders'].mean():.0f} average, "
        f"net revenue Rs. {int(worst['net_revenue_rupees']):,} vs Rs. {typical['net_revenue_rupees'].mean():,.0f} average",
    )

    rates = delivery_return_rates(orders)
    yield (
        "Late deliveries are returned far more often",
        f"Return rate {rates.loc['late', 'return_rate_pct']}% when late vs "
        f"{rates.loc['on_time', 'return_rate_pct']}% when on time",
    )

    recon = logs["reconciliation"]
    mismatches = recon[recon["status"] == "mismatch"]
    yield (
        "Every settlement mismatch is the same amount, which looks like an undisclosed fee",
        f"{len(mismatches)} mismatches, differences: {sorted(mismatches['difference_rupees'].unique().tolist())}, "
        f"total Rs. {mismatches['difference_rupees'].sum():,}",
    )

    summary = reconciliation_summary(logs)
    missing_capture = summary.loc[("capture", "missing")]
    missing_refund = summary.loc[("refund", "missing")]
    yield (
        "Money that never settled",
        f"{int(missing_capture['transactions'])} customer payments missing: Rs. {int(-missing_capture['difference_rupees']):,} not received\n"
        f"{int(missing_refund['transactions'])} refunds missing: Rs. {int(missing_refund['difference_rupees']):,} "
        "customers may still be waiting for (a complaint risk)",
    )


if __name__ == "__main__":
    logs = load_logs()
    print("Verified findings (fictional data, orders placed in 2025)")
    for number, (title, evidence) in enumerate(verified_findings(logs, order_view(logs)), 1):
        print(f"\n{number}. {title}")
        for line in evidence.splitlines():
            print(f"   {line}")
