#!/usr/bin/env bash
# Legacy Hadoop/Sqoop reference reconstruction. Requires JDBC driver, HDFS access
# and a permission-restricted Hadoop password file. Existing targets are not deleted.
set -euo pipefail
: "${JDBC_URL:?Set JDBC_URL (jdbc:mysql://host:3306/database)}"
: "${MYSQL_USER:?Set MYSQL_USER}"
: "${SQOOP_PASSWORD_FILE:?Set SQOOP_PASSWORD_FILE to a restricted HDFS password-file URI}"
: "${HDFS_ROOT:?Set HDFS_ROOT to your designated HDFS project path}"
for table in orders order_items products category_translation; do
  sqoop import --connect "$JDBC_URL" --username "$MYSQL_USER" \
    --password-file "$SQOOP_PASSWORD_FILE" --table "$table" \
    --target-dir "$HDFS_ROOT/raw/$table" --fields-terminated-by ',' \
    --null-string '\N' --null-non-string '\N' --num-mappers 1
done
