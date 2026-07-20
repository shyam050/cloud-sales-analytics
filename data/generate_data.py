"""
Generates realistic synthetic sales data for the Cloud Sales Analytics Platform.

Produces three related datasets:
  - products.csv    : product catalog (id, name, category, unit_price)
  - customers.csv    : customer records (id, name, region, segment)
  - sales.csv         : individual sale transactions referencing products + customers

Run: python generate_data.py --rows 50000 --output ./data
"""

import argparse
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

CATEGORIES = {
    "Electronics": {
        "Wireless Mouse": (600, 2500), "Mechanical Keyboard": (1500, 7000),
        "USB-C Hub": (800, 3500), "Laptop Stand": (700, 2800),
        "Webcam 1080p": (1200, 5000), "Noise Cancelling Headphones": (3000, 18000),
        "Portable SSD 1TB": (4500, 9500), "Bluetooth Speaker": (1500, 8000),
        "Smartwatch": (2500, 25000), "Power Bank 20000mAh": (1200, 3500)
    },
    "Office Supplies": {
        "Notebook A5": (50, 250), "Gel Pen Set": (80, 400),
        "Desk Organizer": (300, 1200), "Sticky Notes Pack": (60, 200),
        "Whiteboard Marker Set": (150, 500), "Stapler": (100, 600),
        "File Folder Pack": (150, 700), "Desk Lamp": (600, 2500)
    },
    "Furniture": {
        "Ergonomic Office Chair": (6000, 28000), "Standing Desk": (8000, 35000),
        "Bookshelf": (3000, 12000), "Filing Cabinet": (4000, 15000),
        "Monitor Arm Mount": (1500, 6000), "Footrest": (800, 2500)
    },
    "Software": {
        "Productivity Suite License": (1500, 6000), "Antivirus Subscription": (500, 2500),
        "Cloud Storage Plan": (300, 3000), "Design Software License": (2000, 15000),
        "Project Management Tool": (1000, 5000)
    },
    "Accessories": {
        "Laptop Sleeve": (400, 1800), "Cable Organizer Kit": (200, 900),
        "Phone Stand": (150, 700), "Travel Adapter": (300, 1200),
        "Screen Cleaning Kit": (150, 600)
    }
}

REGIONS = ["North", "South", "East", "West", "Central"]

CITIES_BY_REGION = {
    "North": ["Delhi", "Chandigarh", "Lucknow"],
    "South": ["Chennai", "Bengaluru", "Hyderabad"],
    "East": ["Kolkata", "Bhubaneswar", "Patna"],
    "West": ["Mumbai", "Pune", "Ahmedabad"],
    "Central": ["Bhopal", "Nagpur", "Indore"]
}

SEGMENTS = ["Enterprise", "SMB", "Individual"]

FIRST_NAMES = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Arjun", "Kavya",
               "Karan", "Divya", "Rahul", "Pooja", "Amit", "Neha", "Sanjay", "Ritu",
               "Vivek", "Shreya", "Manish", "Isha"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Kumar", "Singh", "Reddy", "Nair", "Gupta",
              "Iyer", "Joshi", "Mehta", "Rao", "Chopra", "Desai", "Pillai"]


def generate_products(path):
    products = []
    product_id = 1
    for category, items in CATEGORIES.items():
        for item_name, (low, high) in items.items():
            products.append({
                "product_id": product_id,
                "product_name": item_name,
                "category": category,
                "unit_price": round(random.uniform(low, high), 2)
            })
            product_id += 1

    with open(f"{path}/products.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "product_name", "category", "unit_price"])
        writer.writeheader()
        writer.writerows(products)

    print(f"Generated {len(products)} products -> {path}/products.csv")
    return products


def generate_customers(path, count):
    customers = []
    for customer_id in range(1, count + 1):
        region = random.choice(REGIONS)
        city = random.choice(CITIES_BY_REGION[region])
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        customers.append({
            "customer_id": customer_id,
            "customer_name": name,
            "region": region,
            "city": city,
            "segment": random.choices(SEGMENTS, weights=[0.2, 0.35, 0.45])[0]
        })

    with open(f"{path}/customers.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["customer_id", "customer_name", "region", "city", "segment"])
        writer.writeheader()
        writer.writerows(customers)

    print(f"Generated {len(customers)} customers -> {path}/customers.csv")
    return customers


def generate_sales(path, rows, products, customers, start_date, end_date):
    sales = []
    date_range_days = (end_date - start_date).days

    # Seasonal weighting: more sales in Oct-Dec (festive/Q4), fewer in summer
    def seasonal_weight(d):
        month = d.month
        if month in (10, 11, 12):
            return 1.6
        if month in (6, 7):
            return 0.7
        return 1.0

    for sale_id in range(1, rows + 1):
        offset = random.randint(0, date_range_days)
        sale_date = start_date + timedelta(days=offset)

        # Re-roll occasionally to bias toward seasonal months (simple rejection sampling)
        if random.random() > seasonal_weight(sale_date) / 1.6:
            offset = random.randint(0, date_range_days)
            sale_date = start_date + timedelta(days=offset)

        product = random.choice(products)
        customer = random.choice(customers)
        quantity = random.choices([1, 2, 3, 4, 5], weights=[0.5, 0.25, 0.13, 0.07, 0.05])[0]

        # Occasional discount
        discount_pct = random.choices([0, 5, 10, 15, 20], weights=[0.6, 0.15, 0.15, 0.07, 0.03])[0]
        gross = product["unit_price"] * quantity
        revenue = round(gross * (1 - discount_pct / 100), 2)

        sales.append({
            "sale_id": sale_id,
            "sale_date": sale_date.strftime("%Y-%m-%d"),
            "product_id": product["product_id"],
            "customer_id": customer["customer_id"],
            "quantity": quantity,
            "discount_pct": discount_pct,
            "revenue": revenue
        })

    with open(f"{path}/sales.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "sale_id", "sale_date", "product_id", "customer_id",
            "quantity", "discount_pct", "revenue"
        ])
        writer.writeheader()
        writer.writerows(sales)

    print(f"Generated {len(sales)} sales -> {path}/sales.csv")
    total_revenue = sum(s["revenue"] for s in sales)
    print(f"Total revenue across dataset: ₹{total_revenue:,.2f}")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic sales data")
    parser.add_argument("--rows", type=int, default=50000, help="Number of sale transactions")
    parser.add_argument("--customers", type=int, default=2000, help="Number of customers")
    parser.add_argument("--output", type=str, default="./data", help="Output directory")
    parser.add_argument("--months-back", type=int, default=24, help="How many months of history")
    args = parser.parse_args()

    import os
    os.makedirs(args.output, exist_ok=True)

    end_date = datetime(2026, 6, 27)
    start_date = end_date - timedelta(days=args.months_back * 30)

    products = generate_products(args.output)
    customers = generate_customers(args.output, args.customers)
    generate_sales(args.output, args.rows, products, customers, start_date, end_date)

    print("\nDone. Load these into MySQL with scripts/load_data.py")


if __name__ == "__main__":
    main()
