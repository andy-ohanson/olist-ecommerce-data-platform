# Olist E-Commerce Data Platform

I analyzed **96,478 delivered orders** to identify peak demand and the categories driving **R$ 13.22 million** in merchandise sales. I then built a Python and SQLite pipeline that reproduced all eight historical Spark exports and reconciled merchandise and freight to the cent.

**My coursework.** In a four-person Big Data project at Humber, my assigned analyses were [Q1 monthly sales and order volume](#q1--how-do-monthly-sales-and-order-volumes-change) and [Q2 product category sales](#q2--which-product-categories-generate-the-highest-sales-value). The group used MySQL, Sqoop, HDFS, Hive and PySpark in Apache Zeppelin.

**My portfolio extension.** I built the local reference pipeline, quality checks, automated tests and static dashboard. The [metric contract](docs/metric-contract.md) explains the join grain and delivery rules. The [historical notebook](docs/olist-zeppelin-notebook.pdf) records the original execution.

![Delivered-order sales and category performance dashboard](visuals/dashboard.png)

## Project at a glance

| Measure | Verified result |
| --- | ---: |
| Raw rows across four tables | 245,113 |
| Curated delivered-order items | 110,197 |
| Distinct delivered orders | 96,478 |
| Merchandise sales (excluding freight) | R$ 13,221,498.11 |
| Freight | R$ 2,198,275.64 |
| Merchandise + freight | R$ 15,419,773.75 |
| Duplicate curated item keys | 0 |
| Historical exports reproduced locally | 8 / 8 |

Data covers delivered orders purchased from September 2016 through August 2018. Currency is BRL (Brazilian reais). Merchandise sales are item prices before freight, not platform profit or payment revenue.

## Architecture

```mermaid
flowchart LR
  A["Olist CSVs"] --> B["MySQL source"]
  B --> C["Sqoop batch import"]
  C --> D["HDFS raw"]
  D --> E["Hive: typed joins + validation"]
  E --> F["Delivered sales mart<br/>ORC / order-item grain"]
  F --> G["PySpark / Zeppelin"]
  G --> H["8 analytical CSV exports"]
  A -.-> I["Portable SQL reference<br/>SQLite + Python"]
  I --> J["Quality gates + reconciliation"]
  H --> K["Dashboard & business insights"]
  J --> K
```

Solid left-to-right path: historical coursework architecture. Dotted path: portfolio extension executed independently against the original archive. The reconstructed Hadoop pipeline and standalone PySpark wrapper received syntax checks only. Neither was executed during portfolio validation.

## Business questions and insights

### Q1 — How do monthly sales and order volumes change?

- November 2017 was the observed peak: **R$ 987,765.37** in merchandise sales and **7,289** delivered orders. October 2017 recorded R$ 648,247.65 and 4,478 orders.
- Comparing January–August on a like-for-like basis, sales increased from R$ 2,993,456.13 (2017) to R$ 7,218,125.12 (2018), **+141.1%**. Delivered orders rose from 21,998 to 52,783 (+139.9%).
- Recommendation: plan inventory and logistics capacity ahead of demand peaks, then validate the pattern against additional years. The November peak is consistent with a seasonal promotion hypothesis, but campaign attribution is not available.

### Q2 — Which product categories generate the highest sales value?

| Rank | Category | Merchandise sales | Items |
| ---: | --- | ---: | ---: |
| 1 | Health & beauty | R$ 1,233,131.72 | 9,465 |
| 2 | Watches & gifts | R$ 1,166,176.98 | 5,859 |
| 3 | Bed, bath & table | R$ 1,023,434.76 | 10,953 |
| 4 | Sports & leisure | R$ 954,852.55 | 8,431 |
| 5 | Computer accessories | R$ 888,724.61 | 7,644 |

The top three categories generated **25.9%** of merchandise sales; the top ten generated **62.4%**. Watches & gifts had a higher average item price (R$ 199.04) than health & beauty (R$ 130.28) and bed/bath/table (R$ 93.44). Prioritize assortment and availability in leading categories while monitoring margin and inventory risk. Cost, margin and returns were not available in this module.

Supplementary analysis: 89,936 known-date orders were on time, 6,534 late and 8 unknown. Among known-date orders, 93.2% were on time; valid delivery durations averaged 12.5 calendar days. This is descriptive operational context, not the other team members' assigned reviews/seller analyses.

## Engineering choices

- Preserve a **one-row-per-order-item** fact grain and count distinct orders, avoiding fanout and misleading order counts.
- Inner join validated order and product keys; left join translations, retaining unclassified merchandise.
- Store monetary quantities as Hive decimal or integer cents in the reference pipeline, reconciling sums against the delivered source.
- Correct the delivery rule using **calendar dates**, not midnight timestamp comparisons. Keep unknown deliveries in sales, but exclude missing/negative durations from average duration calculations.
- Export curated analytics for BI consumption. Delivery metrics aggregate once per order, not once per item.

## Run the reproducible version (Windows or Linux)

Python 3.10+; Python standard library only for pipeline and tests.

1. Obtain the original [Olist dataset from Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) after reviewing its terms. Place its ZIP in `data/archive.zip` (or extract CSVs into `data/`). Raw data is not distributed in this repo.
2. From the repository root:

```bash
python -m unittest discover -s tests -v
python -m src.pipeline --source data/archive.zip --out build/results --compare results
```

The second command builds an in-memory SQLite mart from the four source tables, checks grain, referential integrity, counts and monetary reconciliation, exports eight new CSVs and compares every row and field to the original Spark exports. Outputs are ignored by Git.

To regenerate the dashboard:

```bash
python -m pip install -r requirements-visuals.txt
python -m src.dashboard --results build/results --out build/dashboard.png
```

The [legacy Hadoop/Spark runbook](docs/hadoop-runbook.md) describes the original distributed architecture and how to adapt it to a configured environment. The [BI model and measures](docs/bi-model.md) propose a Power BI extension. The DAX measures remain untested and no Power BI report was built.

## Verification

On 30 December 2026, the local SQLite pipeline reproduced **8/8 exports** from the original Olist archive. A separate pandas calculation matched the same 53 data rows across all eight tables. Both comparisons used exact numeric values, ignoring row order and decimal formatting.

- **Quality checks.** All 110,197 delivered item rows reconciled to the source. There were zero duplicate item keys, unmatched orders, unmatched products or missing purchase dates. The pipeline retained 1,537 unclassified items worth R$ 170,726.63 and eight orders with unknown delivery dates. [Quality report](evidence/full-dataset-quality.json)
- **Local checks.** All 11 tests passed on Windows with Python 3.12.14. Python compilation and the Sqoop shell syntax check also passed.
- **Dashboard.** I regenerated the chart from the reproduced CSVs and checked the totals, peak month and category ranking. The time series starts in January 2017. The totals include the sparse 2016 months.

### GitHub Actions

The [workflow](.github/workflows/quality.yml) ran the synthetic-fixture tests and compiled the Python files in `src`, `spark` and `hadoop` at commit `16d89c1`. The full-data comparison ran locally using the private archive.

| Job | Python | Unit tests | Compilation |
| --- | --- | --- | --- |
| [Windows](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/runs/52867657978/job/163664868337) | 3.12.10 | 11/11 passed | Passed |
| [Ubuntu](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/runs/52867657978/job/163664867885) | 3.12.16 | 11/11 passed | Passed |

## Historical Execution Evidence

The [13-page Apache Zeppelin notebook](docs/olist-zeppelin-notebook.pdf) shows the original schema and KPIs on pages 2–4, monthly sales on pages 4–5, categories on pages 5–6 and CSV exports on pages 11–12. The public copy removes student and infrastructure identifiers and PDF metadata. The original print includes scrollable results and charts marked outdated. Use the complete CSVs for comparisons.

The unchanged captures show the [monthly query and visible rows](evidence/q1-monthly-sales-query.webp), [top ten categories](evidence/q2-category-sales-query.webp) and [business KPIs](evidence/spark-business-kpis.webp). See [provenance and release review](docs/provenance.md).

## Repository map

| Path | Purpose |
| --- | --- |
| [src/](src/) | Portable Python SQL runner and dashboard generation |
| [sql/](sql/) | SQLite fact design and eight analytical SQL queries |
| [hadoop/](hadoop/) | Legacy MySQL, Sqoop and Hive reference implementation |
| [spark/](spark/) | Standalone PySpark wrapper adapted from Zeppelin |
| [results/](results/) | Original analytical exports |
| [tests/](tests/) | Offline automated quality tests |
| [docs/](docs/) | Data contract, architecture, BI model and decisions |
| [evidence/](evidence/) | Original screenshots and local quality results |

## Scope, attribution and limitations

This project is based on a four-member academic collaboration. I showcase my assigned sales analyses, the supporting pipeline evidence and my separately prepared reproducibility extension. I do not claim the other team members' payment, distance, review or seller analyses as my own. The original environment was a legacy educational Hadoop sandbox, not production scale. The independent SQLite pipeline validates analytical equivalence; it does not benchmark distributed scalability. The dashboard is a reproducible static BI artifact, not a deployed Power BI service. See the [publication checklist](docs/provenance.md#publication-checklist) for permissions and evidence checks.

### Data attribution and reuse

Olist and its collaborators published the [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This educational portfolio shares the adapted data and visualizations under the same license for noncommercial use. The analysis joins four tables, filters delivered orders, translates categories, aggregates merchandise and freight, and compares delivery dates by calendar day. The [dataset guide](data/README.md) explains how to obtain the original files. The [provenance record](docs/provenance.md#dataset-license-and-modifications) identifies the covered artifacts and changes.
