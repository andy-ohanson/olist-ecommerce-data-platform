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
| `evidence/validation.txt` | Newly executed local tests and full-data comparison | Test/CSV match status, not remote CI |
| `visuals/dashboard.png` | Newly rendered from saved, independently matched CSV results | Business visualization, not original Zeppelin or Power BI screenshot |

Original Zeppelin capture timestamps reflect the educational VM clock. Original screenshots included private university infrastructure URLs, VM IDs and student details; those full-screen captures and the academic reports have intentionally been omitted. The three included screenshots are original already-cropped images, not altered or fabricated. Raw Olist CSVs and the original notebook JSON are excluded; the Spark aggregation code was adapted from the notebook, with environment-specific paths and Zeppelin calls removed.

The notebook copy permanently removes the student ID, Spark application ID and the full notebook address from each header and footer. The address included the private IP and notebook identifier. The copy retains the original author credit, technical content, execution timestamps and charts. I checked both PyMuPDF and pypdf text extraction, decoded PDF streams, metadata and links. All 13 pages matched the original rendering outside the 28 redactions. The original print includes ten sample item rows on page 4 and anonymized product IDs on page 7. These require the same data review as the exports.

The Hadoop scripts are a documented reconstruction of the original source-to-mart architecture with configurable paths and a corrected date rule. They have not been re-executed against the old cluster. The actual executed notebook was Spark 2.3; the standalone wrapper was syntax checked only. Local verification used SQLite and integer-cent arithmetic. Numeric output comparison ignores row ordering and decimal formatting, not numeric differences. Full-dataset validation is independent of the synthetic unit tests. All eight output tables match.

## Known limitations and decisions

- Coursework was a group project. Chidiebere Ohanson's assigned work was Q1 monthly sales/orders and Q2 category sales. Supporting KPI and delivery context is provided from the available historical exports, not claimed as the team's other members' work.
- The educational environment demonstrated a batch pipeline on a small dataset using legacy Hadoop components and one Sqoop mapper. No runtime scaling, performance SLA, production availability or end-to-end deployment is claimed.
- The original ORC fact computed delivery status with timestamp comparisons; comparison to estimated midnight can falsely mark same-calendar-day delivery as late. Spark applied the corrected calendar-date rule; the reference SQL and reconstructed Hive script use the corrected rule directly.
- Category translation was not complete. The original category name is retained when translation is missing, and unknown categories when the source name is missing. Unknown category revenue is included.
- Dates are purchase dates for delivered orders only. 2016 has sparse months; 2018 stops in August. No full-year growth or seasonal causal attribution is claimed. Dashboard monthly lines begin Jan 2017 for readability, but all observed months stay in the CSV and KPI totals.
- No HBase execution is claimed for this individual module; the verified stack here is MySQL/Sqoop/HDFS/Hive/Spark–Zeppelin.
- The Power BI model is a suggested implementation, not a PBIX artifact or deployed report.
- Suggested CI workflow is configured but not executed on GitHub yet.

## Local verification

On 30 December 2026, I compared the eight CSVs with the submission archive and separate results ZIP. Both matched byte for byte. The three WebP captures also matched their submission originals. The SQLite pipeline reproduced all eight tables and all 18 quality measures. A separate local pandas calculation joined the same four source tables, checked key uniqueness and recomputed all 53 analytical rows. The comparisons ignored row order and numeric formatting. The dashboard regenerated with the same figures and ranking, with minor rendering differences. The supplied validation log records an earlier run.

## Public-release gate

This is a local review candidate. Confirm permission to share the group notebook, adapted code and historical outputs with the course and collaborators before publication. The notebook carries the author’s name, but that alone does not establish ownership of every contribution. The private report, original notebook, submission archive, full-screen captures and source data stay outside the repository.

The [dataset guide](../data/README.md) records the source and applicable license. Confirm that the intended use and distribution of the derived tables, dashboard, screenshots and notebook satisfy those terms. No blanket license is asserted for the code or group work.
