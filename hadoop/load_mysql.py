"""Reference MySQL source loader; run after creating schema in an empty database.
Install mysql-connector-python separately. Never commit database credentials.
"""
import argparse
import csv
import getpass
from pathlib import Path

TABLES = {
    "orders": ("olist_orders_dataset.csv", 8),
    "order_items": ("olist_order_items_dataset.csv", 7),
    "products": ("olist_products_dataset.csv", 9),
    "category_translation": ("product_category_name_translation.csv", 2),
}

def main():
    import mysql.connector
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv-dir", required=True, type=Path)
    p.add_argument("--host", default="localhost")
    p.add_argument("--database", required=True)
    p.add_argument("--user", required=True)
    args = p.parse_args()
    conn = mysql.connector.connect(host=args.host, database=args.database, user=args.user,
                                   password=getpass.getpass("MySQL password: "))
    try:
        cur = conn.cursor()
        for table, (filename, width) in TABLES.items():
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            if cur.fetchone()[0] != 0:
                raise ValueError(f"Refusing to append to nonempty table: {table}")
            with (args.csv_dir / filename).open(encoding="utf-8-sig", newline="") as f:
                reader = csv.reader(f)
                next(reader)
                sql = f"INSERT INTO {table} VALUES ({','.join(['%s']*width)})"
                chunk = []
                count = 0
                for row in reader:
                    if len(row) != width:
                        raise ValueError(f"Malformed row in {filename}")
                    chunk.append(tuple(v or None for v in row))
                    if len(chunk) >= 1000:
                        cur.executemany(sql, chunk)
                        count += len(chunk)
                        chunk.clear()
                if chunk:
                    cur.executemany(sql, chunk)
                    count += len(chunk)
            print(f"{table}: {count} rows")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
