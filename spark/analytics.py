"""PySpark aggregation logic adapted from the executed coursework Zeppelin notebook.

Run in a configured Spark/Hive environment. This standalone wrapper has been
syntax-checked; it was not executed in the portfolio preparation environment.
"""
import argparse
from pyspark.sql import SparkSession, functions as F


def aggregate(fact_df):
    business_kpis = fact_df.agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.count("*").alias("total_items"),
        F.round(F.sum("price"), 2).alias("merchandise_sales_brl"),
        F.round(F.sum("freight_value"), 2).alias("freight_brl"),
        F.round(F.sum("total_item_value"), 2).alias("total_value_brl")
    )

    monthly_sales = fact_df.groupBy("sales_month").agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.count("*").alias("total_items"),
        F.round(F.sum("price"), 2).alias("merchandise_sales_brl"),
        F.round(F.sum("freight_value"), 2).alias("freight_brl")
    ).orderBy("sales_month")

    category_sales = fact_df.groupBy("product_category").agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.count("*").alias("total_items"),
        F.round(F.sum("price"), 2).alias("merchandise_sales_brl"),
        F.round(F.avg("price"), 2).alias("average_item_price_brl")
    ).orderBy(
        F.desc("merchandise_sales_brl")
    ).limit(10)

    top_products = fact_df.groupBy(
        "product_id",
        "product_category"
    ).agg(
        F.count("*").alias("total_items_sold"),
        F.round(F.avg("price"), 2).alias("average_price_brl"),
        F.round(F.sum("price"), 2).alias("merchandise_sales_brl")
    ).orderBy(
        F.desc("merchandise_sales_brl")
    ).limit(10)

    analytics_df = fact_df.withColumn(
        "delivery_status_corrected",
        F.when(
            F.col("delivered_timestamp").isNull() |
            F.col("estimated_delivery_timestamp").isNull(),
            "unknown"
        ).when(
            F.to_date(F.col("delivered_timestamp")) <=
            F.to_date(F.col("estimated_delivery_timestamp")),
            "on_time"
        ).otherwise("late")
    )

    delivery_performance = analytics_df.groupBy(
        "delivery_status_corrected"
    ).agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.count("*").alias("total_items")
    ).orderBy(F.desc("total_orders"))

    annual_sales = fact_df.groupBy("sales_year").agg(
        F.countDistinct("order_id").alias("total_orders"),
        F.count("*").alias("total_items"),
        F.round(F.sum("price"), 2).alias("merchandise_sales_brl"),
        F.round(F.sum("freight_value"), 2).alias("freight_brl"),
        F.round(F.sum("total_item_value"), 2).alias("total_value_brl"),
        F.round(
            F.sum("price") / F.countDistinct("order_id"), 2
        ).alias("average_order_value_brl")
    ).orderBy("sales_year")

    delivery_time = analytics_df.filter(
        F.col("delivery_days").isNotNull() &
        (F.col("delivery_days") >= 0)
    ).select(
        "order_id",
        "delivery_days",
        "delivery_status_corrected"
    ).dropDuplicates(["order_id"])

    delivery_time_summary = delivery_time.agg(
        F.count("*").alias("valid_orders"),
        F.round(F.avg("delivery_days"), 2).alias("average_delivery_days"),
        F.min("delivery_days").alias("minimum_delivery_days"),
        F.max("delivery_days").alias("maximum_delivery_days")
    )

    delivery_time_by_status = delivery_time.groupBy(
        "delivery_status_corrected"
    ).agg(
        F.count("*").alias("total_orders"),
        F.round(F.avg("delivery_days"), 2).alias("average_delivery_days"),
        F.min("delivery_days").alias("minimum_days"),
        F.max("delivery_days").alias("maximum_days")
    ).orderBy("delivery_status_corrected")
    return {
        "business_kpis": business_kpis,
        "monthly_sales": monthly_sales,
        "category_sales": category_sales,
        "top_products": top_products,
        "delivery_performance": delivery_performance,
        "annual_sales": annual_sales,
        "delivery_time_summary": delivery_time_summary,
        "delivery_time_by_status": delivery_time_by_status,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--table", help="Hive table such as olist_dw.fact_sales")
    source.add_argument("--orc", help="Path to curated ORC files")
    parser.add_argument("--out", required=True, help="New output directory (HDFS or local)")
    args = parser.parse_args()
    spark = SparkSession.builder.appName("OlistPortfolio").enableHiveSupport().getOrCreate()
    try:
        fact = spark.table(args.table) if args.table else spark.read.orc(args.orc)
        for name, df in aggregate(fact).items():
            df.coalesce(1).write.mode("errorifexists").option("header", "true").csv(args.out.rstrip("/") + "/" + name)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
