SELECT product_id, product_category, count(*) AS total_items_sold,
       round(avg(price_cents)/100.0,2) AS average_price_brl,
       sum(price_cents)/100.0 AS merchandise_sales_brl
FROM fact_sales GROUP BY product_id, product_category ORDER BY merchandise_sales_brl DESC, product_id LIMIT 10;
