# Analytical model and metric contract

## Source to fact

| Source | Grain / key | Original row count | Role |
| --- | --- | ---: | --- |
| orders | order_id | 99,441 | order status, dates, customer |
| order_items | order_id + order_item_id | 112,650 | product, seller, price, freight |
| products | product_id | 32,951 | category, weight |
| category translation | product_category_name | 71 | English labels |

Total: 245,113 source records; this is a sum across heterogeneous tables, not transactions. The source ZIP holds nine tables, but this module uses four. The joins are many-items-to-one-order, many-items-to-one-product, and optional many-products-to-one-category translation. Raw orphans: zero for order and product keys. Category translation is a left join.

The historical Hive ORC fact contains 18 columns: order/item/customer/product/seller IDs, status, purchase/delivered/estimated timestamps, sales year/month, category, price/freight/total item value, product weight, duration and status. The SQLite reference intentionally projects only fields needed for reproduced outputs and stores monetary values in integer cents.

| Metric | Definition | Grain/caveat |
| --- | --- | --- |
| Total orders | COUNT(DISTINCT order_id) | Delivered orders with joined items; category order counts are non-additive |
| Total items | COUNT(*) | order-item rows, not distinct products |
| Merchandise sales | SUM(price) | BRL, excludes freight, not profit |
| Freight | SUM(freight_value) | BRL |
| Combined value | SUM(price + freight_value) | Not payment records |
| Average order value | SUM(price) / distinct orders | Merchandise only |
| Average item price | AVG(price) | Item-weighted |
| Month / year | calendar month/year of purchase timestamp | 2016 and 2018 are incomplete years |
| Category | English translation, original category fallback, then unknown | 1,537 unknown items, R$170,726.63 merchandise sales; retained in KPIs |
| Delivery days | date(delivered) - date(purchased) | Calendar days; one result per order; missing/negative omitted |
| On-time | date(delivered) <= date(estimated) | Missing date classified unknown |
| On-time percentage | on-time known-date orders / (on-time + late) | 89,936 / 96,470 = 93.23%; excludes 8 unknown |
| Top products | group by product ID and category, rank by merchandise sales | Anonymized IDs; no names available |

Only delivered status is included. Cancelled and other non-delivered statuses are excluded; sales are not gross platform GMV for all statuses. A delivery timestamp can be missing even when status is delivered. Categories may overlap at order level. Partial years should not be compared as full years. No inflation, FX conversion, margin, marketing attribution or causal analysis is implied.
