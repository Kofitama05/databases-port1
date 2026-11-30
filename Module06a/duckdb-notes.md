## Task 1 — Build the history
I reused the report_jobpart table from Module 5, which contained 200,000 rows. I extended the data by creating ten quarterly copies, shifting the dates by 91 days each time.

Results:
History database: history.db
Table: report_history
Total rows: 2,000,000
CSV file: report_jobpart.csv
CSV size: 10,609,002 bytes
The row count is exactly 10 × 200,000 because the original table was copied ten times.

## Task 2 — Convert to Parquet
I used DuckDB to convert the CSV data into a Parquet file. DuckDB expanded the 200,000 CSV rows into 2,000,000 Parquet rows.

Results:
Measurement                                                                  Result
Parquet rows                                                                2,000,000
Parquet file size                                                           2.39 MB
Parquet total part_price                                                 21,000,000.00
SQLite total part_price                                                  21,000,000.00
Totals match                                                                    Yes

The matching row counts and price totals confirm that both datasets contain matching aggregate results.
Parquet is a columnar format. It can read only the columns required by a query, reducing unnecessary data reading.

## Task 3 — Race: SQLite vs DuckDB

I compared the performance of two analytical queries using five interleaved runs and median timings.

Dashboard query:
Engine                                                                Median time
SQLite                                                                3,074.2 ms
DuckDB                                                                  27.3 ms
DuckDB was approximately 112.8 times faster.

Monthly query:
Engine                                                                Median time
SQLite                                                                2,528.3 ms
DuckDB                                                                  74.1 ms
DuckDB was approximately 34.1 times faster.

Conclusion: DuckDB performed substantially faster than SQLite for these large analytical queries on the 2-million-row dataset.

## Task 4 — The execution plan
I used DuckDB's EXPLAIN ANALYZE to inspect the physical execution plan.
My observations:
TABLE_SCAN read the Parquet file using READ_PARQUET.
The scan processed 2,000,000 rows.
All 17 of 17 row groups were scanned.
DuckDB projected only four columns: machine_id, site, technician and part_price.
HASH_GROUP_BY grouped the records and calculated SUM(part_price).
The final result contained 350 rows.
Total execution time shown was 0.0409 seconds.

Conclusion: DuckDB used column projection to read only the four required columns instead of all seven columns. This reduces unnecessary data movement during analytical queries.

## Task 5 — The boundary
I measured 1,000 individual inserts and 1,000 individual lookups in both SQLite and DuckDB.
Operation                                    SQLite                     DuckDB
1,000 individual inserts                     2.1 ms                      1,151.0 ms
1,000 individual lookups                     2.2 ms                      723.2 ms

SQLite was much faster for both individual operations.

Conclusion: DuckDB is designed for analytical workloads involving large scans and aggregations. SQLite is more suitable for repeated individual inserts and lookups