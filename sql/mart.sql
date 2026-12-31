-- One row per delivered order item. Store exact monetary values as integer cents.
CREATE TABLE fact_sales AS
SELECT i.order_id, i.order_item_id, i.product_id,
       COALESCE(t.category_english, p.category, 'unknown') AS product_category,
       substr(o.purchased_at,1,7) AS sales_month,
       CAST(substr(o.purchased_at,1,4) AS INTEGER) AS sales_year,
       i.price_cents, i.freight_cents,
       CAST(julianday(date(o.delivered_at))-julianday(date(o.purchased_at)) AS INTEGER) AS delivery_days,
       CASE WHEN date(o.delivered_at) IS NULL OR date(o.estimated_at) IS NULL THEN 'unknown'
            WHEN date(o.delivered_at) <= date(o.estimated_at) THEN 'on_time'
            ELSE 'late' END AS delivery_status_corrected
FROM items i
JOIN orders o ON i.order_id = o.order_id
JOIN products p ON i.product_id = p.product_id
LEFT JOIN translations t ON p.category = t.category
WHERE o.status = 'delivered';
CREATE UNIQUE INDEX fact_item_key ON fact_sales(order_id, order_item_id);
CREATE VIEW delivery_orders AS
SELECT DISTINCT order_id, delivery_days, delivery_status_corrected
FROM fact_sales WHERE delivery_days IS NOT NULL AND delivery_days >= 0;
