"""
queries.py
Named SQL queries with joins, filters, and aggregations.
Each function returns a Pandas DataFrame.
"""

import sqlite3
import pandas as pd
from database import get_connection, DB_PATH


def run(sql: str, params=()) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)


# Revenue -------------------------------------------------------------------

def monthly_revenue():
    """Total revenue (after discounts + shipping) per month."""
    return run("""
        SELECT
            strftime('%Y-%m', o.order_date)           AS month,
            COUNT(DISTINCT o.order_id)                AS orders,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)        AS item_revenue,
            ROUND(SUM(o.shipping_fee), 2)             AS shipping_revenue,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)
                      + o.shipping_fee), 2)           AS total_revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY month
        ORDER BY month
    """)


def revenue_by_category():
    """Revenue and units sold by product category."""
    return run("""
        SELECT
            p.category,
            COUNT(DISTINCT o.order_id)                AS orders,
            SUM(oi.quantity)                          AS units_sold,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)        AS revenue
        FROM order_items oi
        JOIN products  p ON oi.product_id = p.product_id
        JOIN orders    o ON oi.order_id   = o.order_id
        WHERE o.status = 'completed'
        GROUP BY p.category
        ORDER BY revenue DESC
    """)


# Products ------------------------------------------------------------------

def top_products(n=10):
    """Top-N products by revenue."""
    return run(f"""
        SELECT
            p.product_name,
            p.category,
            SUM(oi.quantity)                          AS units_sold,
            ROUND(AVG(oi.unit_price), 2)              AS avg_price,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)        AS revenue
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders   o ON oi.order_id   = o.order_id
        WHERE o.status = 'completed'
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT {n}
    """)


def low_stock_products(threshold=20):
    """Products whose stock is at or below the threshold."""
    return run("""
        SELECT product_id, product_name, category, stock_qty, price
        FROM   products
        WHERE  stock_qty <= ?
        ORDER  BY stock_qty
    """, (threshold,))


# Customers -----------------------------------------------------------------

def top_customers(n=10):
    """Top-N customers by lifetime value."""
    return run(f"""
        SELECT
            c.customer_id,
            c.first_name || ' ' || c.last_name        AS customer,
            c.city,
            COUNT(DISTINCT o.order_id)                 AS orders,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)         AS lifetime_value
        FROM customers  c
        JOIN orders     o  ON c.customer_id  = o.customer_id
        JOIN order_items oi ON o.order_id    = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY c.customer_id
        ORDER BY lifetime_value DESC
        LIMIT {n}
    """)


def revenue_by_province():
    """Revenue broken down by Canadian province."""
    return run("""
        SELECT
            c.province,
            COUNT(DISTINCT o.order_id)                 AS orders,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)         AS revenue
        FROM customers   c
        JOIN orders      o  ON c.customer_id  = o.customer_id
        JOIN order_items oi ON o.order_id     = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY c.province
        ORDER BY revenue DESC
    """)


def customer_age_segments():
    """Order counts and revenue per age bracket."""
    return run("""
        SELECT
            CASE
                WHEN c.age BETWEEN 18 AND 24 THEN '18–24'
                WHEN c.age BETWEEN 25 AND 34 THEN '25–34'
                WHEN c.age BETWEEN 35 AND 44 THEN '35–44'
                WHEN c.age BETWEEN 45 AND 54 THEN '45–54'
                ELSE '55+'
            END                                        AS age_group,
            COUNT(DISTINCT o.order_id)                 AS orders,
            ROUND(SUM(oi.quantity * oi.unit_price
                      * (1 - oi.discount)), 2)         AS revenue
        FROM customers   c
        JOIN orders      o  ON c.customer_id  = o.customer_id
        JOIN order_items oi ON o.order_id     = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY age_group
        ORDER BY age_group
    """)


# Reviews & Ratings ---------------------------------------------------------

def avg_rating_by_category():
    """Average customer rating per product category."""
    return run("""
        SELECT
            p.category,
            COUNT(r.review_id)                         AS review_count,
            ROUND(AVG(r.rating), 2)                    AS avg_rating
        FROM reviews  r
        JOIN products p ON r.product_id = p.product_id
        GROUP BY p.category
        ORDER BY avg_rating DESC
    """)


def rating_distribution():
    """Count of each star rating (1–5)."""
    return run("""
        SELECT rating, COUNT(*) AS count
        FROM   reviews
        GROUP  BY rating
        ORDER  BY rating
    """)


# Order Status --------------------------------------------------------------

def order_status_summary():
    """Breakdown of orders by status."""
    return run("""
        SELECT
            status,
            COUNT(*)                                   AS orders,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
        FROM orders
        GROUP BY status
        ORDER BY orders DESC
    """)


# Quick demo ----------------------------------------------------------------

if __name__ == "__main__":
    print("\nRunning sample queries ...\n")

    for label, fn in [
        ("Monthly Revenue (first 6 months)",  lambda: monthly_revenue().head(6)),
        ("Revenue by Category",               revenue_by_category),
        ("Top 5 Products",                    lambda: top_products(5)),
        ("Top 5 Customers",                   lambda: top_customers(5)),
        ("Order Status Summary",              order_status_summary),
        ("Avg Rating by Category",            avg_rating_by_category),
        ("Customer Age Segments",             customer_age_segments),
    ]:
        df = fn()
        print(f"─── {label} ───")
        print(df.to_string(index=False))
        print()
