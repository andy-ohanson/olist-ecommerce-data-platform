# Provenance, reproducibility and release review

## Evidence types

| Artifact | Origin | What it supports |
| --- | --- | --- |
| [Zeppelin notebook](olist-zeppelin-notebook.pdf) | Redacted copy of the original 13-page print | Historical PySpark queries, output tables, charts and export messages |
| `results/*.csv` | Eight original Spark/Zeppelin analytical exports, copied byte-for-byte from the completed submission | Historical analysis outputs |
| `evidence/q1-monthly-sales-query.webp` | Original Zeppelin screenshot `image(20261206-040102).webp` | Q1 query and visible result rows |
| `evidence/q2-category-sales-query.webp` | Original Zeppelin screenshot `image(20261206-042612).webp` | Q2 query and top-ten results |
| `evidence/spark-business-kpis.webp` | Original Zeppelin screenshot `image(20261206-035954).webp` | KPI query and displayed result |
| `evidence/full-dataset-quality.json` | Newly executed SQLite reference pipeline against original Olist archive | Counts, monetary reconciliation, key and null checks |
| `evidence/validation.txt` | Earlier local tests and full-data comparison | Local test and CSV match status |
| `visuals/dashboard.png` | Newly rendered from saved, independently matched CSV results | Business visualization, not original Zeppelin or Power BI screenshot |

Original Zeppelin capture timestamps reflect the educational VM clock. Original screenshots included private university infrastructure URLs, VM IDs and student details; those full-screen captures and the academic reports have intentionally been omitted. The three included screenshots are original already-cropped images, not altered or fabricated. Raw Olist CSVs and the original notebook JSON are excluded; the Spark aggregation code was adapted from the notebook, with environment-specific paths and Zeppelin calls removed.

The notebook copy permanently removes the student ID, Spark application ID and the full notebook address from each header and footer. The address included the private IP and notebook identifier. The copy retains the original author credit, technical content, execution timestamps and charts. I checked both PyMuPDF and pypdf text extraction, decoded PDF streams, metadata and links. All 13 pages matched the original rendering outside the 28 redactions. The original print includes ten sample item rows on page 4 and anonymized product IDs on page 7. The sample shows month, category, prices and delivery measures. The product rankings use anonymized product identifiers.

The Hadoop scripts are a documented reconstruction of the original source-to-mart architecture with configurable paths and a corrected date rule. They have not been re-executed against the old cluster. The actual executed notebook was Spark 2.3; the standalone wrapper was syntax checked only. Local verification used SQLite and integer-cent arithmetic. Numeric output comparison ignores row ordering and decimal formatting, not numeric differences. Full-dataset validation is independent of the synthetic unit tests. All eight output tables match.

## Known limitations and decisions

- Coursework was a group project. Chidiebere Ohanson's assigned work was Q1 monthly sales/orders and Q2 category sales. Supporting KPI and delivery context is provided from the available historical exports, not claimed as the team's other members' work.
- The educational environment demonstrated a batch pipeline on a small dataset using legacy Hadoop components and one Sqoop mapper. No runtime scaling, performance SLA, production availability or end-to-end deployment is claimed.
- The original ORC fact computed delivery status with timestamp comparisons; comparison to estimated midnight can falsely mark same-calendar-day delivery as late. Spark applied the corrected calendar-date rule; the reference SQL and reconstructed Hive script use the corrected rule directly.
- Category translation was not complete. The original category name is retained when translation is missing, and unknown categories when the source name is missing. Unknown category revenue is included.
- Dates are purchase dates for delivered orders only. 2016 has sparse months; 2018 stops in August. No full-year growth or seasonal causal attribution is claimed. Dashboard monthly lines begin Jan 2017 for readability, but all observed months stay in the CSV and KPI totals.
- No HBase execution is claimed for this individual module; the verified stack here is MySQL/Sqoop/HDFS/Hive/Spark–Zeppelin.
- The Power BI model is a suggested implementation, not a PBIX artifact or deployed report.

## Local verification

On 30 December 2026, I compared the eight CSVs with the submission archive and separate results ZIP. Both matched byte for byte. The three WebP captures also matched their submission originals. The SQLite pipeline reproduced all eight tables and all 18 quality measures. A separate local pandas calculation joined the same four source tables, checked key uniqueness and recomputed all 53 analytical rows. The comparisons ignored row order and numeric formatting. The dashboard regenerated with the same figures and ranking, with minor rendering differences. The supplied validation log records an earlier run.

## GitHub Actions verification

The [initial run](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/runs/52867657978) validated commit `16d89c1392a220b57c7e46b0b98953cea191feca` on 30 December 2026 in Toronto (31 December UTC). Both jobs ran the existing tests with synthetic fixtures and completed `python -m compileall -q src spark hadoop` successfully.

- [Windows job](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/runs/52867657978/job/163664868337) passed **11/11 tests** on Python 3.12.10.
- [Ubuntu job](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/runs/52867657978/job/163664867885) passed **11/11 tests** on Python 3.12.16.

The eight historical exports were reproduced locally. Compilation checks syntax without executing the reconstructed Hadoop pipeline or standalone PySpark wrapper. The Power BI model and DAX measures remain proposals.

## Dataset license and modifications

Source data comes from Olist and its collaborators, [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). The source and the data adaptations shared here use [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/). This portfolio is for noncommercial education and skills review. Olist does not endorse this project.

- **Analysis.** The group joined orders, items, products and category translations, selected delivered orders and aggregated sales, freight and delivery outcomes. The Spark analysis used calendar dates for delivery comparisons. The local SQLite implementation reproduced the eight original exports and recorded quality measures.
- **Visualizations.** The portfolio dashboard charts the matched exports and starts its monthly trend in January 2017. The original screenshots retain the recorded query results. The notebook copy removes private identifiers, metadata and hyperlinks while preserving the historical tables and charts.
- **Scope.** The same license applies to the data adaptations in the eight CSVs, quality summaries, dashboard, screenshots and notebook, including the ten sample rows and anonymized product rankings. Reuse requires attribution, a license link, identification of changes, noncommercial use and ShareAlike for shared adaptations. This notice grants no separate license to the code or third-party materials.

## Publication checklist

- [x] **Coursework permissions.** I confirmed permission to share my contributions and the reviewed supporting materials. The four-person project is credited above. My assigned questions were Q1 and Q2.
- [x] **Data rights.** The [dataset guide](../data/README.md) and the license notice above document the source, changes and reuse conditions.
- [x] **Evidence and privacy.** The three screenshots and eight exports matched the retained originals. The 13-page notebook passed extraction, metadata, link and visual checks. The reviewed history excludes raw datasets, private submissions and the original notebook.
- [x] **Release approval.** I approved publication of the reviewed portfolio after verification of the final revision.

The release check requires both [GitHub Actions jobs](https://github.com/andy-ohanson/olist-ecommerce-data-platform/actions/workflows/quality.yml) to pass on the documentation commit. The linked initial jobs above document the earlier verification.
