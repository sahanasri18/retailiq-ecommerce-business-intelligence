"""RetailIQ interactive e-commerce analytics dashboard."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.analyze_data import DATA_DIR, load_tables, validate_dataset  # noqa: E402

st.set_page_config(page_title="RetailIQ | Business Intelligence", page_icon="📊", layout="wide")


@st.cache_data
def get_data():
    """Load the generated CSV tables once per Streamlit session."""
    tables = load_tables(DATA_DIR)
    issues = validate_dataset(tables)
    return tables, issues


def money(value: float) -> str:
    return f"₹{value:,.2f}"


st.title("RetailIQ")
st.caption("E-commerce business intelligence | Synthetic demonstration dataset")

try:
    tables, issues = get_data()
except FileNotFoundError:
    st.warning("The sample data files are not available yet.")
    st.code("python src/generate_data.py\nstreamlit run app.py", language="bash")
    st.stop()

if issues:
    st.error("Data quality checks found issues. Dashboard calculations are paused.")
    for issue in issues:
        st.write(f"- {issue}")
    st.stop()

orders = tables["orders"].copy()
orders["order_date"] = pd.to_datetime(orders["order_date"])
customers = tables["customers"]
products = tables["products"]
items = tables["order_items"]

with st.sidebar:
    st.header("Filters")
    min_date = orders["order_date"].min().date()
    max_date = orders["order_date"].max().date()
    selected_dates = st.date_input(
        "Order date range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date,
    )
    statuses = sorted(orders["order_status"].dropna().unique().tolist())
    selected_statuses = st.multiselect("Order status", statuses, default=statuses)
    categories = sorted(products["category"].dropna().unique().tolist())
    selected_categories = st.multiselect("Product category", categories, default=categories)
    states = sorted(customers["state"].dropna().unique().tolist())
    selected_states = st.multiselect("Customer state", states, default=states)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered_orders = orders.loc[
    orders["order_date"].dt.date.between(start_date, end_date)
    & orders["order_status"].isin(selected_statuses)
].copy()

state_customer_ids = set(customers.loc[
    customers["state"].isin(selected_states), "customer_id"
])
filtered_orders = filtered_orders.loc[filtered_orders["customer_id"].isin(state_customer_ids)]

category_product_ids = set(products.loc[
    products["category"].isin(selected_categories), "product_id"
])
matching_item_orders = set(items.loc[
    items["product_id"].isin(category_product_ids), "order_id"
])
filtered_orders = filtered_orders.loc[
    filtered_orders["order_id"].isin(matching_item_orders)
]

delivered = filtered_orders.loc[filtered_orders["order_status"].eq("Delivered")]
delivered_ids = set(delivered["order_id"])
delivered_items = items.loc[
    items["order_id"].isin(delivered_ids) & items["product_id"].isin(category_product_ids)
].merge(products[["product_id", "product_name", "category"]], on="product_id", how="left")

total_orders = len(filtered_orders)
completed_orders = len(delivered)
# Revenue follows the selected category filter at order-line level, not whole-order level.
revenue = float(delivered_items["line_total"].sum())
aov = revenue / completed_orders if completed_orders else 0.0
cancelled = int(filtered_orders["order_status"].eq("Cancelled").sum())
cancel_rate = cancelled / total_orders * 100 if total_orders else 0.0
units = int(delivered_items["quantity"].sum())
customers_count = int(filtered_orders["customer_id"].nunique())

st.subheader("Business overview")
st.caption(
    f"Showing {start_date:%d %b %Y} to {end_date:%d %b %Y} · "
    f"{len(selected_categories)} categories · {len(selected_states)} states"
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Selected-category revenue", money(revenue))
k2.metric("Completed orders", f"{completed_orders:,}")
k3.metric("Revenue per completed order", money(aov))
k4.metric("Cancellation rate", f"{cancel_rate:.1f}%")

k5, k6, k7 = st.columns(3)
k5.metric("Units sold", f"{units:,}")
k6.metric("Customers", f"{customers_count:,}")
k7.metric("Orders in selection", f"{total_orders:,}")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Revenue over time")
    if delivered_items.empty:
        st.info("No delivered order items match these filters.")
    else:
        monthly = delivered_items.merge(
            delivered[["order_id", "order_date"]], on="order_id", how="left"
        )
        monthly = monthly.assign(
            month=monthly["order_date"].dt.to_period("M").astype(str)
        ).groupby("month", as_index=False)["line_total"].sum()
        monthly = monthly.rename(columns={"line_total": "Revenue"})
        fig = px.line(monthly, x="month", y="Revenue", markers=True,
                      labels={"month": "Month"}, title=None)
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Revenue by category")
    if delivered_items.empty:
        st.info("No product sales match these filters.")
    else:
        category_summary = delivered_items.groupby(
            "category", as_index=False
        )["line_total"].sum().rename(columns={"line_total": "Revenue"})
        fig = px.bar(category_summary.sort_values("Revenue", ascending=False),
                     x="category", y="Revenue", labels={"category": "Category"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Top products")
    if delivered_items.empty:
        st.info("No product data to display.")
    else:
        top_products = delivered_items.groupby(
            "product_name", as_index=False
        ).agg(revenue=("line_total", "sum"), units=("quantity", "sum"))
        top_products = top_products.sort_values("revenue", ascending=False).head(10)
        top_products = top_products.rename(
            columns={"product_name": "Product", "revenue": "Revenue", "units": "Units"}
        )
        st.dataframe(top_products, use_container_width=True, hide_index=True)

with right:
    st.subheader("Revenue by city")
    city_orders = delivered.merge(
        customers[["customer_id", "city", "state"]], on="customer_id", how="left"
    )
    city_summary = city_orders.groupby(
        ["city", "state"], as_index=False
    )["order_total"].sum().rename(columns={"order_total": "Revenue"})
    if city_summary.empty:
        st.info("No city data to display.")
    else:
        fig = px.bar(city_summary.sort_values("Revenue", ascending=False),
                     x="city", y="Revenue", color="state",
                     labels={"city": "City", "state": "State"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)

st.subheader("Order status breakdown")
if filtered_orders.empty:
    st.info("No orders match the selected filters.")
else:
    status_summary = filtered_orders["order_status"].value_counts().rename_axis(
        "Status"
    ).reset_index(name="Orders")
    fig = px.pie(status_summary, names="Status", values="Orders", hole=0.45)
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

with st.expander("How to read these metrics"):
    st.markdown(
        "- **Selected-category revenue:** Sum of delivered order-item line totals in the selected categories.\n"
        "- **Revenue per completed order:** Selected-category revenue divided by delivered orders containing a selected category.\n"
        "- **Cancellation rate:** Cancelled orders divided by all orders in the filtered selection.\n"
        "- **Units sold:** Quantities from delivered order items in the selected categories.\n"
        "- City revenue uses full order totals for delivered orders in the filtered selection.\n\n"
        "This project uses generated sample data. Results are for demonstration and are not real business performance."
    )

st.caption("RetailIQ · Built with Python, Pandas, Streamlit and Plotly")
