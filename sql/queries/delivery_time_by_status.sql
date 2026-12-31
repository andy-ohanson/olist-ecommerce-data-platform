SELECT delivery_status_corrected, count(*) AS total_orders, round(avg(delivery_days),2) AS average_delivery_days,
       min(delivery_days) AS minimum_days, max(delivery_days) AS maximum_days
FROM delivery_orders GROUP BY delivery_status_corrected ORDER BY delivery_status_corrected;
