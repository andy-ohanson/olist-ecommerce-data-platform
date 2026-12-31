SELECT count(DISTINCT order_id) AS total_orders, count(*) AS total_items,
       sum(price_cents)/100.0 AS merchandise_sales_brl,
       sum(freight_cents)/100.0 AS freight_brl,
       sum(price_cents+freight_cents)/100.0 AS total_value_brl
FROM fact_sales;
