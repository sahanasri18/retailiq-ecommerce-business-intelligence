"""Validate RetailIQ CSV data and calculate business intelligence metrics."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Mapping

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "generated"
REPORT_DIR = ROOT / "reports"

REQUIRED_COLUMNS = {
    "customers": {"customer_id", "signup_date", "city", "state", "customer_segment"},
    "products": {"product_id", "product_name", "category", "unit_price", "active"},
    "orders": {"order_id", "customer_id", "order_date", "order_status", "order_total"},
    "order_items": {"order_item_id", "order_id", "product_id", "quantity", "unit_price", "line_total"},
    "payments": {"payment_id", "order_id", "payment_method", "payment_amount"},
    "reviews": {"review_id", "order_id", "rating", "review_date"},
}
PRIMARY_KEYS = {
    "customers": "customer_id", "products": "product_id", "orders": "order_id",
    "order_items": "order_item_id", "payments": "payment_id", "reviews": "review_id",
}


def validate_dataset(tables: Mapping[str, pd.DataFrame]) -> list[str]:
    """Return all detected data-quality issues; an empty list means valid data."""
    errors: list[str] = []
    for table_name, required in REQUIRED_COLUMNS.items():
        if table_name not in tables:
            errors.append(f"Missing table: {table_name}")
            continue
        missing = required - set(tables[table_name].columns)
        if missing:
            errors.append(f"{table_name}: missing columns {', '.join(sorted(missing))}")
    if errors:
        return errors

    for table_name, required in REQUIRED_COLUMNS.items():
        frame = tables[table_name]
        null_columns = sorted(column for column in required if frame[column].isna().any())
        if null_columns:
            errors.append(f"{table_name} contains null values in: {', '.join(null_columns)}")

    for table_name, key in PRIMARY_KEYS.items():
        frame = tables[table_name]
        if frame[key].duplicated().any():
            errors.append(f"{table_name}.{key} contains duplicate values")

    customers, products = tables["customers"], tables["products"]
    orders, items = tables["orders"], tables["order_items"]
    payments, reviews = tables["payments"], tables["reviews"]

    if not orders["customer_id"].isin(customers["customer_id"]).all():
        errors.append("orders.customer_id contains unknown customer references")
    if not items["order_id"].isin(orders["order_id"]).all():
        errors.append("order_items.order_id contains unknown order references")
    if not items["product_id"].isin(products["product_id"]).all():
        errors.append("order_items.product_id contains unknown product references")
    for name, frame in (("payments", payments), ("reviews", reviews)):
        if not frame["order_id"].isin(orders["order_id"]).all():
            errors.append(f"{name}.order_id contains unknown order references")

    for column, frame_name in (("unit_price", "products"), ("unit_price", "order_items"),
                               ("line_total", "order_items"), ("order_total", "orders"),
                               ("payment_amount", "payments")):
        if (tables[frame_name][column] < 0).any():
            errors.append(f"{frame_name}.{column} contains negative values")
    if (items["quantity"] <= 0).any():
        errors.append("order_items.quantity must be greater than zero")
    if not items.empty:
        expected_lines = (items["quantity"] * items["unit_price"]).round(2)
        if not expected_lines.eq(items["line_total"].round(2)).all():
            errors.append("order_items.line_total does not match quantity multiplied by unit_price")

    orders_without_items = set(orders["order_id"]) - set(items["order_id"])
    if orders_without_items:
        errors.append("Some orders do not contain any order items")

    item_totals = items.groupby("order_id")["line_total"].sum()
    order_totals = orders.set_index("order_id")["order_total"]
    compared = order_totals.reindex(item_totals.index)
    if not item_totals.round(2).eq(compared.round(2)).all():
        errors.append("orders.order_total does not match the sum of its order items")

    payment_counts = payments.groupby("order_id").size()
    if not orders["order_id"].map(payment_counts).fillna(0).eq(1).all():
        errors.append("Each order must have exactly one payment record")
    if not payments.empty:
        payment_order_totals = payments.merge(
            orders[["order_id", "order_total"]], on="order_id", how="left"
        )
        if not payment_order_totals["payment_amount"].round(2).eq(
            payment_order_totals["order_total"].round(2)
        ).all():
            errors.append("payments.payment_amount does not match its order total")
    if not reviews.empty and not reviews["rating"].between(1, 5).all():
        errors.append("reviews.rating must be between 1 and 5")
    return errors


def calculate_kpis(tables: Mapping[str, pd.DataFrame]) -> dict:
    """Calculate headline metrics using Delivered orders as completed sales."""
    orders = tables["orders"].copy()
    delivered = orders.loc[orders["order_status"].eq("Delivered")]
    total_orders = len(orders)
    completed_orders = len(delivered)
    revenue = round(float(delivered["order_total"].sum()), 2)
    cancelled = int(orders["order_status"].eq("Cancelled").sum())
    delivered_ids = set(delivered["order_id"])
    delivered_items = tables["order_items"].loc[
        tables["order_items"]["order_id"].isin(delivered_ids)
    ]
    return {
        "total_orders": total_orders,
        "completed_orders": completed_orders,
        "completed_revenue": revenue,
        "average_order_value": round(revenue / completed_orders, 2) if completed_orders else 0.0,
        "cancellation_rate_pct": round(cancelled / total_orders * 100, 2) if total_orders else 0.0,
        "units_sold": int(delivered_items["quantity"].sum()),
        "unique_customers": int(orders["customer_id"].nunique()),
    }


def build_report_tables(tables: Mapping[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Build monthly, category and city summaries for dashboard use."""
    orders = tables["orders"].copy()
    delivered = orders.loc[orders["order_status"].eq("Delivered")].copy()
    delivered["order_date"] = pd.to_datetime(delivered["order_date"])
    monthly = (
        delivered.assign(month=delivered["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["order_total"].sum()
        .rename(columns={"order_total": "revenue"})
    )
    delivered_items = tables["order_items"].merge(
        delivered[["order_id"]], on="order_id", how="inner"
    ).merge(tables["products"][["product_id", "category", "product_name"]],
            on="product_id", how="left")
    category = (
        delivered_items.groupby("category", as_index=False)
        .agg(revenue=("line_total", "sum"), units_sold=("quantity", "sum"))
        .sort_values("revenue", ascending=False)
    )
    city = delivered.merge(
        tables["customers"][["customer_id", "city", "state"]],
        on="customer_id", how="left"
    ).groupby(["city", "state"], as_index=False)["order_total"].sum()
    return {"monthly_revenue": monthly, "category_performance": category, "city_revenue": city}


def load_tables(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Load all expected CSV files from a directory."""
    tables = {}
    for name in REQUIRED_COLUMNS:
        path = data_dir / f"{name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Required data file not found: {path}")
        tables[name] = pd.read_csv(path)
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate RetailIQ data and create KPI reports.")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--report-dir", type=Path, default=REPORT_DIR)
    args = parser.parse_args()

    tables = load_tables(args.data_dir)
    errors = validate_dataset(tables)
    if errors:
        print("Data validation failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    args.report_dir.mkdir(parents=True, exist_ok=True)
    kpis = calculate_kpis(tables)
    (args.report_dir / "kpis.json").write_text(
        json.dumps(kpis, indent=2), encoding="utf-8"
    )
    for name, frame in build_report_tables(tables).items():
        frame.to_csv(args.report_dir / f"{name}.csv", index=False)
    print("Data validation passed.")
    print(json.dumps(kpis, indent=2))
    print(f"Reports saved to: {args.report_dir}")


if __name__ == "__main__":
    main()
