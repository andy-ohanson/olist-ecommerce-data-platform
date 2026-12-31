import csv
import contextlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from src.pipeline import FILES, cents, compare, export, load, quality

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.conn = sqlite3.connect(":memory:")
        self.addCleanup(self.conn.close)
        data = {
            "orders": [
                ["order_id","order_status","order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"],
                ["A","delivered","2017-11-01 13:00:00","2017-11-03 23:59:00","2017-11-03 00:00:00"],
                ["B","delivered","2017-11-02 01:00:00","2017-11-05 12:00:00","2017-11-04 00:00:00"],
                ["C","canceled","2017-11-02 01:00:00","","2017-11-04 00:00:00"],
                ["D","delivered","2018-01-01 01:00:00","","2018-01-04 00:00:00"],
            ],
            "items": [
                ["order_id","order_item_id","product_id","price","freight_value"],
                ["A",1,"P","10.10","1.20"],["A",2,"Q","20.20","2.00"],
                ["B",1,"P","30.30","3.00"],["C",1,"P","100.00","4.00"],
                ["D",1,"R","40.40","4.00"],
            ],
            "products": [["product_id","product_category_name"],["P","beleza"],["Q","other"],["R",""]],
            "translations": [["product_category_name","product_category_name_english"],["beleza","health_beauty"]],
        }
        for table, rows in data.items():
            with (self.root / FILES[table]).open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(rows)
        load(self.conn, self.root)

    def test_exact_currency(self):
        self.assertEqual(cents("0.29"), 29)
        for bad in ["-1.00", "1.001"]:
            with self.assertRaises(ValueError):
                cents(bad)

    def test_delivered_only_and_grain(self):
        q = quality(self.conn)
        self.assertEqual(q["fact_items"], 4)
        self.assertEqual(q["fact_orders"], 3)
        self.assertEqual(q["fact_duplicate_keys"], 0)

    def test_currency_reconciliation(self):
        q = quality(self.conn)
        self.assertEqual(q["fact_price_cents"], 10100)
        self.assertEqual(q["fact_freight_cents"], 1020)

    def test_category_fallback(self):
        self.assertEqual(set(self.conn.execute("SELECT DISTINCT product_category FROM fact_sales")), {("health_beauty",), ("other",), ("unknown",)})

    def test_same_day_delivery_is_on_time(self):
        self.assertEqual(self.conn.execute("SELECT DISTINCT delivery_status_corrected FROM fact_sales WHERE order_id='A'").fetchone()[0], "on_time")

    def test_late_delivery(self):
        self.assertEqual(self.conn.execute("SELECT delivery_status_corrected FROM fact_sales WHERE order_id='B'").fetchone()[0], "late")

    def test_unknown_delivery_not_dropped_from_sales(self):
        self.assertEqual(quality(self.conn)["unknown_delivery_orders"], 1)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM delivery_orders").fetchone()[0], 2)

    def test_delivery_deduplicated_at_order_grain(self):
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM delivery_orders WHERE order_id='A'").fetchone()[0], 1)

    def test_duplicate_key_blocked(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO items VALUES ('A',1,'Q',1,1)")

    def test_orphan_detected(self):
        self.conn.execute("INSERT INTO items VALUES ('missing',1,'Q',1,1)")
        with self.assertRaisesRegex(ValueError,"unmatched_orders"):
            quality(self.conn)

    def test_eight_exports_and_compare(self):
        a, b = self.root / "a", self.root / "b"
        export(self.conn, a)
        export(self.conn, b)
        self.assertEqual(len(list(a.glob("*.csv"))), 8)
        with contextlib.redirect_stdout(io.StringIO()):
            compare(a,b)
        (b/"business_kpis.csv").write_text("x\n1\n")
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError,"business_kpis"):
            compare(a,b)

if __name__ == "__main__":
    unittest.main()
