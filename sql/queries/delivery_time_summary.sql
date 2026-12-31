SELECT count(*) AS valid_orders, round(avg(delivery_days),2) AS average_delivery_days,
       min(delivery_days) AS minimum_delivery_days, max(delivery_days) AS maximum_delivery_days
FROM delivery_orders;
