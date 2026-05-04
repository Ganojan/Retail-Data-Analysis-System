"""
database.py
Creates the SQLite database and loads all CSV data into it.
"""

import sqlite3
import pandas as pd
import os

DB_PATH   = "retail.db"
DATA_DIR  = "data"


# Schema ---------------------------------------------------------------------

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id  INTEGER PRIMARY KEY,
    first_name   TEXT    NOT NULL,
    last_name    TEXT    NOT NULL,
    email        TEXT    UNIQUE NOT NULL,
    city         TEXT,
    province     TEXT,
    age          INTEGER,
    signup_date  TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT    NOT NULL,
    category     TEXT,
    price        REAL    NOT NULL,
    stock_qty    INTEGER DEFAULT 0,
    supplier     TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date   TEXT,
    status       TEXT    CHECK(status IN ('completed','returned','pending')),
    shipping_fee REAL    DEFAULT 0
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id      INTEGER PRIMARY KEY,
    order_id     INTEGER NOT NULL REFERENCES orders(order_id),
    product_id   INTEGER NOT NULL REFERENCES products(product_id),
    quantity     INTEGER NOT NULL DEFAULT 1,
    unit_price   REAL    NOT NULL,
    discount     REAL    DEFAULT 0
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id    INTEGER PRIMARY KEY,
    order_id     INTEGER REFERENCES orders(order_id),
    product_id   INTEGER REFERENCES products(product_id),
    customer_id  INTEGER REFERENCES customers(customer_id),
    rating       INTEGER CHECK(rating BETWEEN 1 AND 5),
    comment      TEXT,
    review_date  TEXT
);
"""


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_schema(conn):
    conn.executescript(SCHEMA)
    conn.commit()
    print("  Schema created")


def load_csv(conn, table, filename):
    path = os.path.join(DATA_DIR, filename)
    df   = pd.read_csv(path)
    df.to_sql(table, conn, if_exists="replace", index=False)
    print(f"  Loaded {len(df):>5} rows -> {table}")


def setup_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"  Removed existing {DB_PATH}")

    conn = get_connection()
    print("\nSetting up database ...\n")
    create_schema(conn)

    print()
    load_csv(conn, "customers",   "customers.csv")
    load_csv(conn, "products",    "products.csv")
    load_csv(conn, "orders",      "orders.csv")
    load_csv(conn, "order_items", "order_items.csv")
    load_csv(conn, "reviews",     "reviews.csv")

    conn.close()
    print(f"\nDatabase ready: {DB_PATH}\n")


if __name__ == "__main__":
    setup_database()
