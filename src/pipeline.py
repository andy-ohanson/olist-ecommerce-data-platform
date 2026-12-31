"""Portable reference implementation of the delivered-order sales mart.

Run from repository root: python -m src.pipeline --source data/archive.zip --out build/results --compare results
No external Python dependencies. SQL aggregates over exact integer-cent values.
"""
import argparse
import csv
import io
import json
import sqlite3
import zipfile
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
    "translations": "product_category_name_translation.csv",
}


@contextmanager
def source_rows(source, name):
    source = Path(source)
    if source.is_dir():
        with (source / name).open(encoding="utf-8-sig", newline="") as f:
            yield csv.DictReader(f)
    else:
        with zipfile.ZipFile(source) as z:
            matches = [n for n in z.namelist() if Path(n).name == name]
            if len(matches) != 1:
                raise ValueError(f"Expected exactly one {name} in the archive")
            with z.open(matches[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
                yield csv.DictReader(f)


def cents(value):
    amount = Decimal(value) * 100
    if amount != amount.to_integral_value() or amount < 0:
        raise ValueError(f"Invalid currency amount: {value}")
    return int(amount)


def load(conn, source):
    conn.executescript((ROOT / "sql/schema.sql").read_text())
    transforms = {
        "orders": lambda r: (r["order_id"], r["order_status"], r["order_purchase_timestamp"],
                             r["order_delivered_customer_date"] or None, r["order_estimated_delivery_date"] or None),
        "items": lambda r: (r["order_id"], int(r["order_item_id"]), r["product_id"],
                            cents(r["price"]), cents(r["freight_value"])),
        "products": lambda r: (r["product_id"], r["product_category_name"] or None),
        "translations": lambda r: (r["product_category_name"], r["product_category_name_english"]),
    }
    for table, filename in FILES.items():
        with source_rows(source, filename) as rows:
            count = {"orders": 5, "items": 5, "products": 2, "translations": 2}[table]
            conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in range(count))})",
                             (transforms[table](r) for r in rows))
    conn.executescript((ROOT / "sql/mart.sql").read_text())


def quality(conn):
    def one(sql):
        return conn.execute(sql).fetchone()[0]
    q = {f"raw_{t}": one(f"SELECT COUNT(*) FROM {t}") for t in FILES}
    q.update({
        "unmatched_orders": one("SELECT COUNT(*) FROM items i LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL"),
        "unmatched_products": one("SELECT COUNT(*) FROM items i LEFT JOIN products p USING(product_id) WHERE p.product_id IS NULL"),
        "missing_purchase_dates": one("SELECT COUNT(*) FROM orders WHERE date(purchased_at) IS NULL"),
        "delivered_source_items": one("SELECT COUNT(*) FROM items JOIN orders USING(order_id) WHERE status='delivered'"),
        "fact_items": one("SELECT COUNT(*) FROM fact_sales"),
        "fact_orders": one("SELECT COUNT(DISTINCT order_id) FROM fact_sales"),
        "fact_duplicate_keys": one("SELECT COUNT(*) FROM (SELECT order_id,order_item_id FROM fact_sales GROUP BY 1,2 HAVING COUNT(*)>1)"),
        "unknown_category_items": one("SELECT COUNT(*) FROM fact_sales WHERE product_category='unknown'"),
        "unknown_category_sales_cents": one("SELECT SUM(price_cents) FROM fact_sales WHERE product_category='unknown'"),
        "unknown_delivery_orders": one("SELECT COUNT(DISTINCT order_id) FROM fact_sales WHERE delivery_status_corrected='unknown'"),
        "fact_price_cents": one("SELECT SUM(price_cents) FROM fact_sales"),
        "fact_freight_cents": one("SELECT SUM(freight_cents) FROM fact_sales"),
        "source_delivered_price_cents": one("SELECT SUM(price_cents) FROM items JOIN orders USING(order_id) WHERE status='delivered'"),
        "source_delivered_freight_cents": one("SELECT SUM(freight_cents) FROM items JOIN orders USING(order_id) WHERE status='delivered'"),
    })
    for key in ("unmatched_orders", "unmatched_products", "missing_purchase_dates", "fact_duplicate_keys"):
        if q[key]:
            raise ValueError(f"Quality gate failed: {key}={q[key]}")
    for left, right in (("fact_items", "delivered_source_items"), ("fact_price_cents", "source_delivered_price_cents"), ("fact_freight_cents", "source_delivered_freight_cents")):
        if q[left] != q[right]:
            raise ValueError(f"Reconciliation failed: {left} vs {right}")
    return q


def export(conn, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for path in sorted((ROOT / "sql/queries").glob("*.sql")):
        cur = conn.execute(path.read_text())
        with (out / (path.stem + ".csv")).open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([col[0] for col in cur.description])
            writer.writerows(cur)


def compare(actual, expected):
    """Compare complete tables by header and row contents, ignoring row order and numeric formatting."""
    def normalized(path):
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = []
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"Malformed result row in {path}")
                values = []
                for col, value in zip(header, row):
                    if col not in {"product_id", "product_category", "sales_month", "delivery_status_corrected"}:
                        try:
                            value = Decimal(value)
                        except Exception:
                            pass
                    values.append(str(value.normalize()) if isinstance(value, Decimal) else value)
                rows.append(tuple(values))
        return header, sorted(rows)
    expected, actual = Path(expected), Path(actual)
    failures = []
    expected_paths = sorted(expected.glob("*.csv"))
    if not expected_paths:
        raise ValueError(f"No expected CSV results in {expected}")
    for path in expected_paths:
        target = actual / path.name
        if not target.exists() or normalized(path) != normalized(target):
            failures.append(path.name)
        else:
            print(f"MATCH: {path.name}")
    if failures:
        raise ValueError("Result mismatch: " + ", ".join(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Original Olist ZIP or extracted CSV directory")
    parser.add_argument("--out", default=Path("build/results"), type=Path)
    parser.add_argument("--compare", type=Path, help="Directory of original CSV results")
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as conn:
        load(conn, args.source)
        report = quality(conn)
        export(conn, args.out)
    (args.out / "quality.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if args.compare:
        compare(args.out, args.compare)


if __name__ == "__main__":
    main()
