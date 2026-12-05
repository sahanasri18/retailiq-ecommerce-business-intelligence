"""Tests for RetailIQ data validation and KPI calculations."""
import copy

import pytest

from src.analyze_data import calculate_kpis, validate_dataset
from src.generate_data import build_dataset


@pytest.fixture
def tables():
    return build_dataset(seed=7, customers_count=12, products_count=10, orders_count=40)


def test_generated_dataset_passes_validation(tables):
    assert validate_dataset(tables) == []


def test_missing_required_column_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    broken["orders"] = broken["orders"].drop(columns=["order_total"])
    errors = validate_dataset(broken)
    assert any("orders: missing columns order_total" in error for error in errors)


def test_unknown_customer_reference_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    broken["orders"].loc[0, "customer_id"] = "UNKNOWN"
    errors = validate_dataset(broken)
    assert any("unknown customer references" in error for error in errors)


def test_null_required_field_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    broken["customers"].loc[0, "city"] = None
    errors = validate_dataset(broken)
    assert any("customers contains null values in: city" in error for error in errors)


def test_order_without_items_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    order_id = broken["orders"].loc[0, "order_id"]
    broken["order_items"] = broken["order_items"].loc[
        broken["order_items"]["order_id"] != order_id
    ]
    errors = validate_dataset(broken)
    assert any("do not contain any order items" in error for error in errors)


def test_duplicate_primary_key_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    broken["products"].loc[1, "product_id"] = broken["products"].loc[0, "product_id"]
    errors = validate_dataset(broken)
    assert any("products.product_id contains duplicate values" in error for error in errors)


def test_incorrect_order_total_is_reported(tables):
    broken = {name: frame.copy() for name, frame in tables.items()}
    broken["orders"].loc[0, "order_total"] += 10
    errors = validate_dataset(broken)
    assert any("order_total does not match" in error for error in errors)


def test_kpis_use_delivered_orders_only(tables):
    kpis = calculate_kpis(tables)
    delivered = tables["orders"].loc[tables["orders"]["order_status"] == "Delivered"]
    expected_revenue = round(float(delivered["order_total"].sum()), 2)
    assert kpis["completed_orders"] == len(delivered)
    assert kpis["completed_revenue"] == expected_revenue
    assert kpis["average_order_value"] == (
        round(expected_revenue / len(delivered), 2) if len(delivered) else 0.0
    )


def test_cancellation_rate_uses_all_orders(tables):
    kpis = calculate_kpis(tables)
    expected = round(
        (tables["orders"]["order_status"].eq("Cancelled").sum()
         / len(tables["orders"])) * 100, 2
    )
    assert kpis["cancellation_rate_pct"] == expected


def test_empty_order_table_has_safe_zero_metrics():
    tables = build_dataset(seed=3, customers_count=2, products_count=2, orders_count=1)
    for name in ("orders", "order_items", "payments", "reviews"):
        tables[name] = tables[name].iloc[0:0].copy()
    kpis = calculate_kpis(tables)
    assert kpis["total_orders"] == 0
    assert kpis["average_order_value"] == 0.0
    assert kpis["cancellation_rate_pct"] == 0.0
