# SQL

| File | Purpose |
| --- | --- |
| schema.sql | CREATE TABLE statements for the 8-table star schema |
| queries.sql | 10 analytical queries (top AUM, monthly NAV, SIP YoY, state-wise flows) |

Query outputs: `reports/query_results.txt`.
Database rebuild: `python run_pipeline.py` (or `python scripts/load_db.py` alone).