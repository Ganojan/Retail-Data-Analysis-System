"""
main.py
Performs the full Retail Data Analysis pipeline:
  1. Generate CSV datasets
  2. Load data into SQLite
  3. Run SQL analysis queries
  4. Produce Matplotlib / Seaborn charts
"""

import sys
import time

def banner(msg):
    width = 58
    print("\n" + "═" * width)
    print(f"  {msg}")
    print("═" * width)


def run_pipeline():
    start = time.time()

    # Step 1: Generate data ----------------------------------------------------
    banner("STEP 1 │ Generating sample CSV datasets")
    from generate_data import (
        generate_customers, generate_products,
        generate_orders, generate_order_items, generate_reviews,
    )
    customers   = generate_customers()
    products    = generate_products()
    orders      = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    reviews     = generate_reviews(orders, products)

    # Step 2: Load into SQLite -------------------------------------------------
    banner("STEP 2 │ Loading CSV data into SQLite")
    from database import setup_database
    setup_database()

    # Step 3: Run SQL queries --------------------------------------------------
    banner("STEP 3 │ SQL Analysis Queries")
    import queries

    sections = [
        ("Monthly Revenue (first 8 months)",  lambda: queries.monthly_revenue().head(8)),
        ("Revenue by Category",               queries.revenue_by_category),
        ("Top 5 Products",                    lambda: queries.top_products(5)),
        ("Top 5 Customers",                   lambda: queries.top_customers(5)),
        ("Order Status Summary",              queries.order_status_summary),
        ("Avg Rating by Category",            queries.avg_rating_by_category),
        ("Revenue by Age Segment",            queries.customer_age_segments),
        ("Revenue by Province",               queries.revenue_by_province),
        ("Low Stock Products (<=20 units)",   lambda: queries.low_stock_products(20)),
    ]

    for label, fn in sections:
        print(f"\n{label}")
        df = fn()
        print(df.to_string(index=False))

    # Step 4: Visualise --------------------------------------------------------
    banner("STEP 4 │ Generating Matplotlib / Seaborn charts")
    from visualize import (
        plot_monthly_revenue, plot_category_revenue, plot_top_products,
        plot_order_status, plot_rating_distribution,
        plot_avg_rating_by_category, plot_age_segment_revenue,
        plot_province_heatmap, plot_dual_axis,
    )

    plot_monthly_revenue()
    plot_category_revenue()
    plot_top_products()
    plot_order_status()
    plot_rating_distribution()
    plot_avg_rating_by_category()
    plot_age_segment_revenue()
    plot_province_heatmap()
    plot_dual_axis()

    # Finished -----------------------------------------------------------------
    elapsed = time.time() - start
    banner(f"Pipeline complete in {elapsed:.1f}s")
    print("""
  Outputs
  ───────
  data/          → 5 CSV files (raw datasets)
  retail.db      → SQLite database (5 relational tables)
  charts/        → 9 PNG charts
""")


if __name__ == "__main__":
    run_pipeline()
