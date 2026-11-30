## Task 6 — Decide: Memo to Lea Winter and Yasmin Kaya

I recommend keeping operational data and frequent individual inserts and lookups in SQLite, while moving large historical analytical reports to Parquet for DuckDB. Our dashboard query took 3,074.2 ms in SQLite and 27.3 ms in DuckDB, making DuckDB approximately 112.8 times faster. The monthly report took 2,528.3 ms in SQLite and 74.1 ms in DuckDB, making DuckDB approximately 34.1 times faster. The resulting Parquet file contains 2,000,000 rows and occupies 2.39 MB. I recommend refreshing the Parquet copy nightly using a scheduled script after the shift, with row-count and total-value checks against SQLite. If the refresh silently fails, the dashboard may show outdated figures, so the system should record the last successful refresh and alert the responsible person when a refresh fails. Individual operational inserts and lookups should remain in SQLite because our test showed that SQLite handled 1,000 of these operations much faster than DuckDB.

Discussion question
“What if the copy is a day old?”
A report that is one day old may be acceptable for historical analysis, but it may be misleading for decisions that require current production information. I would show the last successful refresh time on the dashboard and clearly label the data as delayed. The refresh should run automatically after each shift or nightly. If it fails, the system should alert the responsible person and retain the previous valid report until a new copy is successfully created.


## Task 7 — Zstandard compression

I created a Zstandard-compressed Parquet copy using DuckDB. The original Parquet file was 2.39 MB, while the compressed file was 1.41 MB, saving approximately 41% of storage. I verified that the compressed file still contains all 2,000,000 rows. The Parquet report should be refreshed on a schedule, with checks to confirm that the row count and total value match the SQLite source. If a refresh silently fails, the dashboard could display outdated information, so the system should monitor the last successful refresh and alert the responsible person.
