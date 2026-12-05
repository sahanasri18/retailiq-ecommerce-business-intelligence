"""Generate reproducible synthetic data for the RetailIQ project."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "generated"

CITIES = [
    ("Chennai", "Tamil Nadu"), ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"), ("Kochi", "Kerala"),
    ("Coimbatore", "Tamil Nadu"), ("Mumbai", "Maharashtra"),
    ("Pune", "Maharashtra"), ("Delhi", "Delhi"),
    ("Kolkata", "West Bengal"), ("Jaipur", "Rajasthan"),
]
CATEGORIES = {
    "Electronics": ["Wireless Mouse", "Keyboard", "Headphones", "USB Hub", "Webcam"],
    "Home": ["Desk Lamp", "Storage Box", "Bedsheet", "Water Bottle", "Wall Clock"],
    "Fashion": ["T-Shirt", "Backpack", "Sneakers", "Scarf", "Watch"],
    "Books": ["Python Basics", "Data Analytics", "Business Strategy", "SQL Guide", "AI Handbook"],
    "Beauty": ["Face Wash", "Moisturiser", "Sunscreen", "Shampoo", "Lip Balm"],
}


def build_dataset(seed: int = 42, customers_count: int = 250,
                  products_count: int = 60, orders_count: int = 800) -> dict[str, pd.DataFrame]:
    """Create six related tables with stable IDs and valid foreign-key relationships."""
    if min(customers_count, products_count, orders_count) <= 0:
        raise ValueError("Customer, product and order counts must all be positive.")

    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2024-01-01")
    end = pd.Timestamp("2025-12-31")
    city_indices = rng.integers(0, len(CITIES), size=customers_count)

    customers = pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, customers_count + 1)],
        "signup_date": pd.to_datetime(
            rng.integers(start.value // 10**9, end.value // 10**9, size=customers_count),
            unit="s",
        ).date,
        "city": [CITIES[i][0] for i in city_indices],
        "state": [CITIES[i][1] for i in city_indices],
        "customer_segment": rng.choice(
            ["New", "Returning", "Loyal"], customers_count, p=[0.35, 0.40, 0.25]
        ),
    })

    product_rows = []
    category_names = list(CATEGORIES)
    for i in range(products_count):
        category = category_names[i % len(category_names)]
        names = CATEGORIES[category]
        suffix = f" {i // len(names) + 1}" if i >= len(names) else ""
        product_rows.append({
            "product_id": f"P{i + 1:04d}",
            "product_name": names[i % len(names)] + suffix,
            "category": category,
            "unit_price": round(float(rng.uniform(149, 7999)), 2),
            "active": bool(rng.choice([True, True, True, False])),
        })
    products = pd.DataFrame(product_rows)

    customer_ids = customers["customer_id"].to_numpy()
    product_ids = products["product_id"].to_numpy()
    order_dates = pd.to_datetime(
        rng.integers(start.value // 10**9, end.value // 10**9, size=orders_count),
        unit="s",
    ).normalize()
    statuses = rng.choice(
        ["Delivered", "Cancelled", "Returned", "Processing"],
        orders_count, p=[0.78, 0.09, 0.06, 0.07],
    )
    payment_methods = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery"]
    order_rows, item_rows, payment_rows, review_rows = [], [], [], []

    for i in range(orders_count):
        order_id = f"O{i + 1:06d}"
        customer_id = str(rng.choice(customer_ids))
        item_count = int(rng.integers(1, 5))
        selected_products = rng.choice(product_ids, size=min(item_count, products_count), replace=False)
        order_total = 0.0

        for product_id in selected_products:
            product = products.loc[products["product_id"] == product_id].iloc[0]
            quantity = int(rng.integers(1, 4))
            unit_price = float(product["unit_price"])
            line_total = round(quantity * unit_price, 2)
            order_total += line_total
            item_rows.append({
                "order_item_id": f"OI{len(item_rows) + 1:07d}",
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            })

        order_total = round(order_total, 2)
        order_rows.append({
            "order_id": order_id, "customer_id": customer_id,
            "order_date": order_dates[i].date(), "order_status": str(statuses[i]),
            "order_total": order_total,
        })
        payment_rows.append({
            "payment_id": f"PAY{i + 1:06d}", "order_id": order_id,
            "payment_method": str(rng.choice(payment_methods)),
            "payment_amount": order_total,
        })
        if statuses[i] == "Delivered" and rng.random() < 0.45:
            review_rows.append({
                "review_id": f"R{len(review_rows) + 1:06d}", "order_id": order_id,
                "rating": int(rng.integers(1, 6)),
                "review_date": (order_dates[i] + pd.Timedelta(days=int(rng.integers(1, 31)))).date(),
            })

    return {
        "customers": customers,
        "products": products,
        "orders": pd.DataFrame(order_rows),
        "order_items": pd.DataFrame(item_rows),
        "payments": pd.DataFrame(payment_rows),
        "reviews": pd.DataFrame(
            review_rows, columns=["review_id", "order_id", "rating", "review_date"]
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic RetailIQ CSV tables.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--customers", type=int, default=250)
    parser.add_argument("--products", type=int, default=60)
    parser.add_argument("--orders", type=int, default=800)
    args = parser.parse_args()

    tables = build_dataset(args.seed, args.customers, args.products, args.orders)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        path = OUTPUT_DIR / f"{name}.csv"
        frame.to_csv(path, index=False)
        print(f"Wrote {len(frame):>5} rows -> {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
