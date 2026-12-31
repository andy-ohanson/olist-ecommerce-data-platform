# Distributed stack reference runbook

The academic implementation ran in an educational Hadoop sandbox: MySQL 5.7.22; Sqoop 1.4.6; HDFS; Hive external tables/ORC; Spark 2.3 through Zeppelin. These versions are historical, not a recommended new production stack. The reconstructed scripts are not a claim of a fresh execution; the portable pipeline is the verified reproduction route.

## Prerequisites and sequence

1. Provision an isolated legacy stack with a MySQL JDBC driver, configured HDFS and Hive metastore, Sqoop and compatible Spark. Use a dedicated empty MySQL database, user with only needed privileges, and a new HDFS project path.
2. Apply `hadoop/mysql_schema.sql` to that database. Extract the four source CSVs and install a compatible `mysql-connector-python` in a dedicated Python environment. Run `python hadoop/load_mysql.py --csv-dir data --database olist --user YOUR_USER` (interactive password prompt). Check counts against the metric contract.
3. Set `JDBC_URL`, `MYSQL_USER`, `SQOOP_PASSWORD_FILE` (restricted HDFS password-file URI), and `HDFS_ROOT`; run `bash hadoop/sqoop_import.sh` in the Hadoop host. No credentials in code or shell arguments. Verify all four raw locations and counts. Existing import folders intentionally fail instead of being removed.
4. Use a fresh `olist_dw` schema and curated path. Run `hive --hivevar root="$HDFS_ROOT" -f hadoop/hive_mart.sql`. The script creates external text tables and ORC fact, then checks counts and duplicates. Do not rerun the INSERT against an existing fact.
5. Run `spark-submit spark/analytics.py --table olist_dw.fact_sales --out "$HDFS_ROOT/portfolio-results"` in the configured Spark environment. Alternate input: `--orc "$HDFS_ROOT/curated/fact_sales"`. In Zeppelin, use the aggregate function with the Spark interpreter and call `z.show()` on individual frames. Spark writes one part CSV per output directory; copy each part file and name it after its table for the comparison.
6. Compare the new aggregate CSVs against the saved exports using the portable reference. The historical dataset stored about 34.3 MiB raw vs 6.4 MiB for the curated ORC; that difference combines format, projection/filtering and encoding. It is not a measured compression ratio or throughput benchmark.

The source-limited demo uses one mapper, not a production parallel ingestion design. Modern alternatives (not implemented) include Spark batch ingestion, a managed object store, orchestrated scheduled jobs, a warehouse/lakehouse and monitoring.
