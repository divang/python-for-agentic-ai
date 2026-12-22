"""A common business dashboard for the masala shop.

Run from the project folder (with .venv active):
    streamlit run business-insights/dashboard.py

Each tab is the kind of view one team usually looks at. Notice what is hard to
see here: connections between tabs. That is what discover_insights.py asks an
AI model to find.
"""

import streamlit as st
from dotenv import load_dotenv

from answer_key import verified_findings
from discover_insights import DiscoveryError, ask_model
from insights_data import (
    build_ai_brief,
    cancellations_by_month,
    complaints_by_reason,
    daily_orders,
    discount_summary,
    load_logs,
    monthly_summary,
    order_view,
    reconciliation_summary,
    returns_by_reason,
)

st.set_page_config(page_title="Masala Shop Dashboard", layout="wide")


@st.cache_data
def load():
    logs = load_logs()
    return logs, order_view(logs)


logs, orders = load()
monthly = monthly_summary(orders)

st.title("Masala Shop Dashboard (2025)")
st.caption("Fictional data for learning. Built from the CSV logs in pandas-basics/data/masala_business/.")

delivered = orders[orders["delivered"]]
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Orders", f"{len(orders):,}")
col2.metric("Net revenue", f"Rs. {orders['net_revenue_rupees'].sum():,}")
col3.metric("Gross profit", f"Rs. {orders['gross_profit_rupees'].sum():,}")
col4.metric("Return rate", f"{100 * delivered['returned'].mean():.1f}%")
col5.metric("Late deliveries", f"{100 * delivered['late'].mean():.1f}%")

tabs = st.tabs(["Orders", "Sales and profit", "Discounts", "Returns and complaints", "Operations", "Finance", "AI Discovery"])

with tabs[0]:
    st.subheader("Orders per day")
    st.line_chart(daily_orders(orders))
    st.subheader("Orders per month")
    st.bar_chart(monthly[["delivered", "cancelled"]], stack=True)

with tabs[1]:
    st.subheader("Net revenue and gross profit per month (rupees)")
    st.line_chart(monthly[["net_revenue_rupees", "gross_profit_rupees"]])
    st.subheader("Gross profit or loss by product (rupees)")
    st.bar_chart(delivered.groupby("product")["gross_profit_rupees"].sum().sort_values())

with tabs[2]:
    by_product = discount_summary(orders).reset_index()
    by_product["price"] = by_product["discounted"].map({True: "discounted", False: "full price"})
    st.subheader("Gross margin %: discounted vs full price, by product")
    st.bar_chart(by_product, x="product", y="margin_pct", color="price", stack=False)
    st.subheader("Packets per order: discounted vs full price, by product")
    st.bar_chart(by_product, x="product", y="packets_per_order", color="price", stack=False)
    st.dataframe(by_product.drop(columns="discounted"), hide_index=True)

with tabs[3]:
    left, right = st.columns(2)
    with left:
        st.subheader("Returned packets by reason")
        st.bar_chart(returns_by_reason(logs)["packets"])
    with right:
        st.subheader("Complaints by reason")
        st.bar_chart(complaints_by_reason(logs))
    st.subheader("Returned orders per month")
    st.bar_chart(monthly["returned"])

with tabs[4]:
    st.subheader("Late deliveries per month")
    st.bar_chart(monthly["late"])
    st.subheader("Cancelled orders per month, by reason")
    st.bar_chart(cancellations_by_month(orders))
    st.subheader("Orders per month, by hub")
    st.line_chart(orders.groupby(["month", "hub"]).size().unstack())

with tabs[5]:
    st.subheader("Payment reconciliation")
    st.dataframe(reconciliation_summary(logs))
    recon = logs["reconciliation"]
    st.subheader("Transactions that did not settle as expected")
    st.dataframe(recon[recon["status"] != "matched"], hide_index=True)

with tabs[6]:
    st.subheader("Find something the charts did not tell you")
    st.write("Explore the charts first. Then ask Ollama to look for patterns across the summary tables.")
    st.caption("Local Ollama only. No API key needed. The 32B model can take a few minutes.")

    with st.expander("Try a beginner prompt"):
        st.markdown(
            "- What happened to sales and late deliveries at West Hub in September?\n"
            "- Are late orders returned more often? Give me the two rates and explain what they do not prove.\n"
            "- When did discounts sell more packets but leave the shop with a worse margin?"
        )
        st.caption("Try a broad question first, then ask for exact numbers and a next step. "
                   "Each run uses the summary tables and your current question, not earlier answers.")

    models = ("qwen2.5-coder:32b", "qwen2.5-coder:1.5b")
    with st.form("ai_discovery"):
        model = st.selectbox("Ollama model", models)
        question = st.text_area(
            "Your question (optional)",
            placeholder="Leave blank to ask for five findings, or type your own question.",
            max_chars=1000,
        )
        submitted = st.form_submit_button("Run AI")

    results = st.session_state.setdefault("discovery_results", {})
    if submitted:
        question = question.strip()
        st.session_state["discovery_question"] = question
        load_dotenv()
        with st.spinner(f"Waiting for {model} in Ollama..."):
            try:
                findings, seconds, _ = ask_model("local", model, build_ai_brief(logs), question)
            except DiscoveryError as exc:
                st.error(str(exc))
            else:
                results[(question, model)] = (findings, seconds)

    if "discovery_question" in st.session_state:
        active_question = st.session_state["discovery_question"]
        st.subheader("Compare model responses")
        st.text(active_question or "Open-ended discovery: find five patterns.")
        st.caption("Unverified AI output. Run the same question with the other model to compare. "
                   "Check which findings go beyond the charts, and verify the numbers below.")
        for column, model_name in zip(st.columns(len(models)), models):
            with column:
                st.markdown(f"**{model_name}**")
                result = results.get((active_question, model_name))
                if result is None:
                    st.caption("No successful run for this question yet.")
                else:
                    findings, seconds = result
                    st.caption(f"Ollama response time: {seconds:.1f} seconds")
                    st.markdown(findings)

    with st.expander("Reveal six Pandas-verified findings"):
        st.caption("These are known checks, not a complete list of what the data can answer.")
        for number, (title, evidence) in enumerate(verified_findings(logs, orders), 1):
            st.markdown(f"**{number}. {title}**")
            for line in evidence.splitlines():
                st.markdown(line)
