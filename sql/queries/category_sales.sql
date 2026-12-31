SELECT product_category, count(DISTINCT order_id) AS total_orders, count(*) AS total_items,
       sum(price_cents)/100.0 AS merchandise_sales_brl,
       round(avg(price_cents)/100.0,2) AS average_item_price_brl
FROM fact_sales GROUP BY product_category ORDER BY merchandise_sales_brl DESC, product_category LIMIT 10;
