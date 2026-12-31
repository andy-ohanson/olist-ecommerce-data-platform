# BI implementation blueprint

The included dashboard is generated using matplotlib from validated CSV exports. This blueprint describes a possible Power BI implementation; no PBIX, Power BI runtime or published dashboard is claimed.

## Recommended semantic model

For a full interactive BI model, import the curated fact in a controlled environment (not the raw data into Git). Build a calendar dimension with one row per date, a category/product dimension keyed by product, and optionally seller/customer dimensions. Use single-direction one-to-many relationships from dimensions to fact. Ensure the order-level delivery table has exactly one row per order; relate it to the calendar using purchase date. Avoid summing monthly distinct-order counts at daily/category intersections. Do not join two transactional facts directly.

For a lightweight report using the exported aggregates, load monthly_sales, category_sales and business_kpis as independent tables. Use the monthly aggregate for time series and category_sales for ranked top-ten visual only; do not compute total platform orders by summing category counts. The category export is truncated to ten rows and is not the full category universe.

## Example DAX (full fact, not executed)

Assume a table named Sales with decimal BRL columns price and freight_value and item-grain order_id. An independent DeliveryOrders table has order-level delivery_status_corrected and delivery_days.

```dax
Merchandise Sales BRL = SUM(Sales[price])
Freight BRL = SUM(Sales[freight_value])
Delivered Orders = DISTINCTCOUNT(Sales[order_id])
Items Sold = COUNTROWS(Sales)
Average Order Value BRL = DIVIDE([Merchandise Sales BRL], [Delivered Orders])
On-Time Orders =
    CALCULATE(COUNTROWS(DeliveryOrders), DeliveryOrders[delivery_status_corrected] = "on_time")
Known-Date Orders =
    CALCULATE(COUNTROWS(DeliveryOrders),
        DeliveryOrders[delivery_status_corrected] IN {"on_time", "late"})
On-Time Rate = DIVIDE([On-Time Orders], [Known-Date Orders])
```

Visuals: KPI cards, monthly line charts with common time axis, ranked horizontal category bars, category slicer only where filtering remains semantically valid. Compare January–August 2017 versus January–August 2018 rather than full years. Use BRL formatting and accessible labels; include unknown-delivery counts.

Validation targets for unfiltered delivered-order data: R$13,221,498.11 merchandise, 96,478 orders, 110,197 items, 93.23% on-time for known dates.
