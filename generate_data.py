"""
generate_data.py
Generates sample CSV datasets for the Retail Data Analysis System.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

OUTPUT_DIR = "data"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# 1. Customers ------------------------------------------------------------------

def generate_customers(n=200):
    cities = ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa",
              "Edmonton", "Winnipeg", "Halifax", "Quebec City", "Hamilton"]
    provinces = {
        "Toronto": "ON", "Hamilton": "ON", "Ottawa": "ON",
        "Vancouver": "BC",
        "Montreal": "QC", "Quebec City": "QC",
        "Calgary": "AB", "Edmonton": "AB",
        "Winnipeg": "MB",
        "Halifax": "NS",
    }
    first_names = ["Alice", "Bob", "Carol", "David", "Eva", "Frank", "Grace",
                   "Henry", "Iris", "Jack", "Karen", "Leo", "Mia", "Noah",
                   "Olivia", "Paul", "Quinn", "Rachel", "Sam", "Tina"]
    last_names  = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
                   "Miller", "Davis", "Wilson", "Taylor", "Anderson", "Thomas",
                   "Jackson", "White", "Harris", "Martin", "Thompson", "Lee"]

    records = []
    for cid in range(1, n + 1):
        city  = random.choice(cities)
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        records.append({
            "customer_id":   cid,
            "first_name":    fname,
            "last_name":     lname,
            "email":         f"{fname.lower()}.{lname.lower()}{cid}@email.com",
            "city":          city,
            "province":      provinces[city],
            "age":           random.randint(18, 70),
            "signup_date":   (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 1460))).date(),
        })

    df = pd.DataFrame(records)
    path = os.path.join(OUTPUT_DIR, "customers.csv")
    df.to_csv(path, index=False)
    print(f"  {path}  ({len(df)} rows)")
    return df


# 2. Products -------------------------------------------------------------------

def generate_products():
    categories = {
        "Electronics":  [("Laptop", 899, 1499), ("Smartphone", 499, 999),
                         ("Tablet", 299, 799), ("Headphones", 49, 299),
                         ("Smartwatch", 199, 449), ("Keyboard", 39, 199)],
        "Clothing":     [("T-Shirt", 15, 45), ("Jeans", 40, 120),
                         ("Jacket", 60, 250), ("Sneakers", 55, 200),
                         ("Dress", 35, 180), ("Hoodie", 30, 90)],
        "Home & Garden":[("Coffee Maker", 29, 149), ("Blender", 25, 120),
                         ("Desk Lamp", 19, 89), ("Plant Pot", 8, 45),
                         ("Throw Pillow", 12, 55), ("Candle Set", 15, 60)],
        "Sports":       [("Yoga Mat", 20, 80), ("Dumbbell Set", 45, 180),
                         ("Running Shoes", 60, 200), ("Water Bottle", 10, 50),
                         ("Resistance Bands", 12, 40), ("Jump Rope", 8, 30)],
        "Books":        [("Fiction Novel", 10, 25), ("Cookbook", 18, 45),
                         ("Self-Help Book", 12, 30), ("Science Book", 15, 55),
                         ("Art Book", 20, 80), ("Travel Guide", 14, 35)],
    }

    records = []
    pid = 1
    for cat, items in categories.items():
        for name, lo, hi in items:
            records.append({
                "product_id":  pid,
                "product_name": name,
                "category":    cat,
                "price":       round(random.uniform(lo, hi), 2),
                "stock_qty":   random.randint(0, 500),
                "supplier":    f"Supplier_{random.randint(1, 10):02d}",
            })
            pid += 1

    df = pd.DataFrame(records)
    path = os.path.join(OUTPUT_DIR, "products.csv")
    df.to_csv(path, index=False)
    print(f"  {path}  ({len(df)} rows)")
    return df


# 3. Orders ---------------------------------------------------------------------

def generate_orders(customers_df, n=1000):
    statuses = ["completed", "completed", "completed", "returned", "pending"]
    start = datetime(2023, 1, 1)

    records = []
    for oid in range(1, n + 1):
        records.append({
            "order_id":    oid,
            "customer_id": random.choice(customers_df["customer_id"].tolist()),
            "order_date":  (start + timedelta(days=random.randint(0, 1095))).date(),
            "status":      random.choice(statuses),
            "shipping_fee": round(random.choice([0, 0, 4.99, 9.99, 14.99]), 2),
        })

    df = pd.DataFrame(records)
    path = os.path.join(OUTPUT_DIR, "orders.csv")
    df.to_csv(path, index=False)
    print(f"  {path}  ({len(df)} rows)")
    return df


# 4. Order Items ----------------------------------------------------------------

def generate_order_items(orders_df, products_df):
    records = []
    item_id = 1
    for _, order in orders_df.iterrows():
        n_items = random.randint(1, 5)
        chosen  = products_df.sample(n=n_items)
        for _, prod in chosen.iterrows():
            qty = random.randint(1, 4)
            records.append({
                "item_id":    item_id,
                "order_id":   order["order_id"],
                "product_id": prod["product_id"],
                "quantity":   qty,
                "unit_price": prod["price"],
                "discount":   round(random.choice([0, 0, 0, 0.05, 0.10, 0.15]), 2),
            })
            item_id += 1

    df = pd.DataFrame(records)
    path = os.path.join(OUTPUT_DIR, "order_items.csv")
    df.to_csv(path, index=False)
    print(f"  {path}  ({len(df)} rows)")
    return df


# 5. Reviews --------------------------------------------------------------------

def generate_reviews(orders_df, products_df, frac=0.4):
    comments_by_rating = {
        1: ["Broke after one week.", "Would not buy again.", "Quality could be better."],
        2: ["Average, nothing special.", "Works as expected.", "Not worth the price."],
        3: ["Works as expected.", "Average, nothing special.", "Does the job."],
        4: ["Great product, very happy!", "Fast shipping, good item.", "Would recommend."],
        5: ["Absolutely love it!", "Exceeded expectations.", "Perfect gift, highly recommend!"],
    }

    completed = orders_df[orders_df["status"] == "completed"].sample(frac=frac)
    records = []
    for rid, (_, order) in enumerate(completed.iterrows(), 1):
        prod = products_df.sample(1).iloc[0]
        rating = random.randint(1, 5)
        comment = random.choice(comments_by_rating[rating])
        records.append({
            "review_id":   rid,
            "order_id":    order["order_id"],
            "product_id":  prod["product_id"],
            "customer_id": order["customer_id"],
            "rating":      rating,
            "comment":     comment,
            "review_date": (pd.to_datetime(order["order_date"]) + timedelta(days=random.randint(3, 30))).date(),
        })

    df = pd.DataFrame(records)
    path = os.path.join(OUTPUT_DIR, "reviews.csv")
    df.to_csv(path, index=False)
    print(f"  {path}  ({len(df)} rows)")
    return df


# Main --------------------------------------------------------------------------

if __name__ == "__main__":
    print("\nGenerating retail datasets ...\n")
    customers   = generate_customers()
    products    = generate_products()
    orders      = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    reviews     = generate_reviews(orders, products)
    print("\nAll CSV files written to ./data/\n")
