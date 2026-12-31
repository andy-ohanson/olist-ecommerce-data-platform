-- Reference reconstruction. Set root via hive --hivevar root=/your/path -f hive_mart.sql
-- Run in a fresh database/location; no DROP or destructive overwrite is included.
CREATE DATABASE IF NOT EXISTS olist_dw;
USE olist_dw;
CREATE EXTERNAL TABLE orders (
 order_id STRING, customer_id STRING, order_status STRING,
 order_purchase_timestamp TIMESTAMP, order_approved_at TIMESTAMP,
 order_delivered_carrier_date TIMESTAMP, order_delivered_customer_date TIMESTAMP,
 order_estimated_delivery_date TIMESTAMP
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
LOCATION '${hivevar:root}/raw/orders' TBLPROPERTIES ('serialization.null.format'='\\N');
CREATE EXTERNAL TABLE order_items (
 order_id STRING, order_item_id INT, product_id STRING, seller_id STRING,
 shipping_limit_date TIMESTAMP, price DECIMAL(12,2), freight_value DECIMAL(12,2)
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
LOCATION '${hivevar:root}/raw/order_items' TBLPROPERTIES ('serialization.null.format'='\\N');
CREATE EXTERNAL TABLE products (
 product_id STRING, product_category_name STRING, product_name_lenght INT,
 product_description_lenght INT, product_photos_qty INT, product_weight_g INT,
 product_length_cm INT, product_height_cm INT, product_width_cm INT
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
LOCATION '${hivevar:root}/raw/products' TBLPROPERTIES ('serialization.null.format'='\\N');
CREATE EXTERNAL TABLE category_translation (
 product_category_name STRING, product_category_name_english STRING
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE
LOCATION '${hivevar:root}/raw/category_translation' TBLPROPERTIES ('serialization.null.format'='\\N');

CREATE EXTERNAL TABLE fact_sales (
 order_id STRING, order_item_id INT, customer_id STRING, product_id STRING,
 seller_id STRING, order_status STRING, purchase_timestamp TIMESTAMP,
 delivered_timestamp TIMESTAMP, estimated_delivery_timestamp TIMESTAMP,
 sales_year INT, sales_month STRING, product_category STRING, price DECIMAL(12,2),
 freight_value DECIMAL(12,2), total_item_value DECIMAL(14,2), product_weight_g INT,
 delivery_days INT, delivery_status STRING
) STORED AS ORC LOCATION '${hivevar:root}/curated/fact_sales';
-- Date-based status is deliberately corrected here; original course mart used timestamp comparison before Spark corrected it.
INSERT INTO TABLE fact_sales
SELECT i.order_id, i.order_item_id, o.customer_id, i.product_id, i.seller_id,
 o.order_status, o.order_purchase_timestamp, o.order_delivered_customer_date,
 o.order_estimated_delivery_date,
 year(o.order_purchase_timestamp), date_format(o.order_purchase_timestamp,'yyyy-MM'),
 coalesce(t.product_category_name_english,p.product_category_name,'unknown'),
 i.price, i.freight_value, CAST(i.price+i.freight_value AS DECIMAL(14,2)),
 p.product_weight_g, datediff(o.order_delivered_customer_date,o.order_purchase_timestamp),
 CASE WHEN o.order_delivered_customer_date IS NULL OR o.order_estimated_delivery_date IS NULL THEN 'unknown'
      WHEN to_date(o.order_delivered_customer_date)<=to_date(o.order_estimated_delivery_date) THEN 'on_time'
      ELSE 'late' END
FROM order_items i JOIN orders o ON i.order_id=o.order_id
JOIN products p ON i.product_id=p.product_id
LEFT JOIN category_translation t ON p.product_category_name=t.product_category_name
WHERE o.order_status='delivered';

-- Checks: compare source vs fact total rows and exact financial totals.
SELECT count(*) AS fact_items, count(DISTINCT order_id) AS fact_orders,
 sum(price) AS merchandise_sales_brl, sum(freight_value) AS freight_brl
FROM fact_sales;
SELECT order_id,order_item_id,count(*) AS duplicate_count
FROM fact_sales GROUP BY order_id,order_item_id HAVING count(*)>1;
