"""Load the generated CSVs into MySQL 8 and execute every analysis query."""
from __future__ import annotations

import os
import re
from pathlib import Path

import pandas as pd
import pymysql

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "generated"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"
QUERIES_FILE = ROOT / "sql" / "analysis_queries.sql"

# Explicit allowlist keeps table names and column lists under source control.
TABLE_COLUMNS = {
    "customers": ["customer_id", "signup_date", "city", "state", "customer_segment"],
    "products": ["product_id", "product_name", "category", "unit_price", "active"],
    "orders": ["order_id", "customer_id", "order_date", "order_status", "order_total"],
    "order_items": [
        "order_item_id", "order_id", "product_id", "quantity", "unit_price", "line_total"
    ],
    "payments": ["payment_id", "order_id", "payment_method", "payment_amount"],
    "reviews": ["review_id", "order_id", "rating", "review_date"],
}


def sql_statements(path: Path) -> list[str]:
    """Remove full-line SQL comments and split a simple project SQL file."""
    source = path.read_text(encoding="utf-8")
    source = re.sub(r"(?m)^\s*--.*$", "", source)
    return [statement.strip() for statement in source.split(";") if statement.strip()]


def python_value(value):
    """Convert Pandas/NumPy values into values accepted by PyMySQL."""
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def connect():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root"),
        database=os.getenv("MYSQL_DATABASE", "retailiq"),
        charset="utf8mb4",
        autocommit=False,
    )


def main() -> None:
    connection = connect()
    try:
        with connection.cursor() as cursor:
            for statement in sql_statements(SCHEMA_FILE):
                cursor.execute(statement)
        connection.commit()

        total_rows = 0
        with connection.cursor() as cursor:
            for table_name, columns in TABLE_COLUMNS.items():
                csv_path = DATA_DIR / f"{table_name}.csv"
                if not csv_path.exists():
                    raise FileNotFoundError(f"Generated CSV is missing: {csv_path}")
                frame = pd.read_csv(csv_path)
                if list(frame.columns) != columns:
                    raise ValueError(
                        f"{table_name}.csv columns do not match the MySQL table definition"
                    )
                placeholders = ", ".join(["%s"] * len(columns))
                column_sql = ", ".join(f"`{column}`" for column in columns)
                insert_sql = (
                    f"INSERT INTO `{table_name}` ({column_sql}) "
                    f"VALUES ({placeholders})"
                )
                rows = [
                    tuple(python_value(value) for value in row)
                    for row in frame.itertuples(index=False, name=None)
                ]
                if rows:
                    cursor.executemany(insert_sql, rows)
                total_rows += len(rows)
                print(f"Loaded {len(rows):,} rows into {table_name}")
        connection.commit()

        query_statements = sql_statements(QUERIES_FILE)
        if len(query_statements) != 12:
            # One USE statement plus eleven SELECT statements are expected.
            raise AssertionError(
                f"Expected USE plus 11 analysis queries; found {len(query_statements)} statements"
            )

        executed_queries = 0
        with connection.cursor() as cursor:
            for statement in query_statements:
                if statement.upper().startswith("USE "):
                    cursor.execute(statement)
                    continue
                cursor.execute(statement)
                rows = cursor.fetchall()
                if not cursor.description:
                    raise AssertionError("An analysis statement did not return result columns")
                if not rows:
                    raise AssertionError(
                        f"An analysis query returned no rows: {statement[:100]}..."
                    )
                executed_queries += 1
                print(
                    f"Query {executed_queries:02d}/11 passed "
                    f"({len(rows)} result rows; {len(cursor.description)} columns)"
                )

        if executed_queries != 11:
            raise AssertionError(f"Expected 11 analysis queries, executed {executed_queries}")
        print(
            f"MySQL 8 integration validation passed: {total_rows:,} rows loaded; "
            f"{executed_queries} analysis queries executed."
        )
    finally:
        connection.close()


if __name__ == "__main__":
    main()
