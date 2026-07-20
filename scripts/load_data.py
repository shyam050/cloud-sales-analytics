"""
Loads generated CSV data into MySQL.

Usage:
  python load_data.py --host localhost --user root --password yourpass --data-dir ./data

Requires: pip install mysql-connector-python
"""

import argparse
import csv
import sys

try:
    import mysql.connector
except ImportError:
    print("Missing dependency. Run: pip install mysql-connector-python")
    sys.exit(1)


def load_csv(cursor, table, csv_path, columns, batch_size=1000):
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    placeholders = ", ".join(["%s"] * len(columns))
    col_list = ", ".join(columns)
    insert_sql = f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})"

    total = 0
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        values = [tuple(row[col] for col in columns) for row in batch]
        cursor.executemany(insert_sql, values)
        total += len(batch)

    print(f"Loaded {total} rows into {table}")


def main():
    parser = argparse.ArgumentParser(description="Load generated CSVs into MySQL")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--database", default="sales_analytics")
    parser.add_argument("--data-dir", default="./data")
    args = parser.parse_args()

    conn = mysql.connector.connect(
        host=args.host, port=args.port, user=args.user,
        password=args.password, database=args.database
    )
    cursor = conn.cursor()

    print(f"Connected to {args.host}:{args.port}/{args.database}")

    load_csv(cursor, "products", f"{args.data_dir}/products.csv",
              ["product_id", "product_name", "category", "unit_price"])
    conn.commit()

    load_csv(cursor, "customers", f"{args.data_dir}/customers.csv",
              ["customer_id", "customer_name", "region", "city", "segment"])
    conn.commit()

    load_csv(cursor, "sales", f"{args.data_dir}/sales.csv",
              ["sale_id", "sale_date", "product_id", "customer_id",
               "quantity", "discount_pct", "revenue"])
    conn.commit()

    cursor.close()
    conn.close()
    print("\nAll data loaded successfully.")


if __name__ == "__main__":
    main()
