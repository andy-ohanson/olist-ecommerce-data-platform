PRAGMA foreign_keys = ON;
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY NOT NULL, status TEXT NOT NULL,
    purchased_at TEXT NOT NULL, delivered_at TEXT, estimated_at TEXT
);
CREATE TABLE products (product_id TEXT PRIMARY KEY NOT NULL, category TEXT);
CREATE TABLE translations (category TEXT PRIMARY KEY NOT NULL, category_english TEXT NOT NULL);
CREATE TABLE items (
    order_id TEXT NOT NULL, order_item_id INTEGER NOT NULL CHECK (order_item_id > 0),
    product_id TEXT NOT NULL, price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    freight_cents INTEGER NOT NULL CHECK (freight_cents >= 0),
    PRIMARY KEY (order_id, order_item_id)
);
