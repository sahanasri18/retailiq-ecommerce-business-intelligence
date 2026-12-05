"""Tests for the synthetic RetailIQ dataset generator."""
from src.generate_data import build_dataset


def test_generator_returns_all_expected_tables():
    tables = build_dataset(seed=7, customers_count=12, products_count=10, orders_count=30)
    assert set(tables) == {
        "customers", "products", "orders", "order_items", "payments", "reviews"
    }


def test_generated_ids_and_relationships_are_valid():
    tables = build_dataset(seed=7, customers_count=12, products_count=10, orders_count=30)
    assert tables["customers"]["customer_id"].is_unique
    assert tables["products"]["product_id"].is_unique
    assert tables["orders"]["order_id"].is_unique
    assert tables["orders"]["customer_id"].isin(tables["customers"]["customer_id"]).all()
    assert tables["order_items"]["order_id"].isin(tables["orders"]["order_id"]).all()
    assert tables["order_items"]["product_id"].isin(tables["products"]["product_id"]).all()
    assert tables["payments"]["order_id"].is_unique
    assert tables["payments"]["order_id"].isin(tables["orders"]["order_id"]).all()
    assert tables["reviews"]["order_id"].isin(tables["orders"]["order_id"]).all()


def test_order_totals_match_item_totals():
    tables = build_dataset(seed=11, customers_count=15, products_count=12, orders_count=40)
    item_totals = tables["order_items"].groupby("order_id")["line_total"].sum().round(2)
    order_totals = tables["orders"].set_index("order_id")["order_total"].sort_index()
    assert item_totals.sort_index().equals(order_totals)


def test_fixed_seed_produces_same_data():
    first = build_dataset(seed=99, customers_count=10, products_count=10, orders_count=20)
    second = build_dataset(seed=99, customers_count=10, products_count=10, orders_count=20)
    for name in first:
        assert first[name].equals(second[name])


def test_invalid_sizes_are_rejected():
    import pytest

    with pytest.raises(ValueError):
        build_dataset(customers_count=0)
