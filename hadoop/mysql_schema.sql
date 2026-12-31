-- Run against a new, empty MySQL database named by your own configuration.
-- Column order matches the CSV / Sqoop transfer. Reference reconstruction.
CREATE TABLE orders (
 order_id VARCHAR(32) PRIMARY KEY, customer_id VARCHAR(32) NOT NULL,
 order_status VARCHAR(32), order_purchase_timestamp DATETIME,
 order_approved_at DATETIME NULL, order_delivered_carrier_date DATETIME NULL,
 order_delivered_customer_date DATETIME NULL, order_estimated_delivery_date DATETIME
);
CREATE TABLE order_items (
 order_id VARCHAR(32), order_item_id INT, product_id VARCHAR(32), seller_id VARCHAR(32),
 shipping_limit_date DATETIME, price DECIMAL(12,2), freight_value DECIMAL(12,2),
 PRIMARY KEY(order_id,order_item_id)
);
CREATE TABLE products (
 product_id VARCHAR(32) PRIMARY KEY, product_category_name VARCHAR(128),
 product_name_lenght INT, product_description_lenght INT, product_photos_qty INT,
 product_weight_g INT, product_length_cm INT, product_height_cm INT, product_width_cm INT
);
CREATE TABLE category_translation (
 product_category_name VARCHAR(128) PRIMARY KEY, product_category_name_english VARCHAR(128)
);
