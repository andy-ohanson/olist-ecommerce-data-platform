SELECT sales_month, count(DISTINCT order_id) AS total_orders, count(*) AS total_items,
       sum(price_cents)/100.0 AS merchandise_sales_brl, sum(freight_cents)/100.0 AS freight_brl
FROM fact_sales GROUP BY sales_month ORDER BY sales_month;
