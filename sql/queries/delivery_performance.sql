SELECT delivery_status_corrected, count(DISTINCT order_id) AS total_orders, count(*) AS total_items
FROM fact_sales GROUP BY delivery_status_corrected ORDER BY total_orders DESC;
