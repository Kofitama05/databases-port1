# Module 6a — The Analytical Engine (DuckDB)

This module explored how DuckDB and Parquet can be used for analytical workloads that have outgrown an operational SQLite database. I extended the reporting data from Module 5, converted it into Parquet, compared query performance between SQLite and DuckDB, examined query execution plans, and measured where DuckDB is not the appropriate engine.

The main objective was to move analytical reporting out of the operational database and support that decision with measurements, query plans and a refresh strategy.

## Learning Goals

<a id="lg1"></a>
### LG1 — `reproducibility`

Move a table out of SQLite into Parquet reproducibly, from a script.

**Evidence:** [Task 1 — Build the History](#task-build-the-history) and [Task 2 — Convert to Parquet](#task-convert-to-parquet)

<a id="lg2"></a>
### LG2 — `performance`

Run the same aggregate in SQLite and DuckDB and report the difference honestly using interleaved runs and the median.

**Evidence:** [Task 3 — The Race](#task-the-race)

<a id="lg3"></a>
### LG3 — `execution-plan`

Read `EXPLAIN ANALYZE` and name the operator and row count that dominate.

**Evidence:** [Task 4 — The Plan](#task-the-plan)

<a id="lg4"></a>
### LG4 — `boundary`

State, with a number, where DuckDB is the wrong engine.

**Evidence:** [Task 5 — The Boundary](#task-the-boundary)

<a id="lg5"></a>
### LG5 — `freshness`

Recommend what moves to the analytical copy and how that copy stays fresh.

**Evidence:** [Task 6 — The Decision](#task-the-decision) and [Task 7 — Zstd Compression Homework](#task-zstd-compression-homework)

<a id="task-build-the-history"></a>
## Task 1 — Build the History

**Proves:** [LG1](#lg1)

**What I did**

I reused the `report_jobpart` table from Module 5 rather than generating a completely different dataset. This allowed me to extend the same reporting data and compare the engines using consistent information.

The original reporting table contained 200,000 rows covering approximately 90 days. I created ten quarterly copies, shifting the dates by 91 days for each copy.

I stored the expanded history in `history.db` in a table called `report_history`.

**Results**

| Measurement | Result |
|---|---:|
| Original reporting rows | 200,000 |
| Number of quarterly copies | 10 |
| Final history rows | 2,000,000 |
| CSV file size | 10,609,002 bytes |

This produced a two-million-row historical dataset for the analytical experiments.

**Evidence:**

- [History row count](Pictures/T1_History_Rows.png)
- [Preparation script](prepare.py)
- [DuckDB notes][def]

<a id="task-convert-to-parquet"></a>
## Task 2 — Convert to Parquet

**Proves:** [LG1](#lg1)

**What I did**

I used DuckDB to convert the reporting data into the Parquet columnar file format.

The conversion was performed using the `to_parquet.py` script. DuckDB read the CSV data, expanded it to two million rows and wrote the result to `report_history.parquet`.

I then checked whether the SQLite and Parquet datasets contained matching information by comparing their row counts and total `part_price` values.

**Results**

| Measurement | Result |
|---|---:|
| Parquet row count | 2,000,000 |
| Parquet file size | 2.39 MB |
| Total `part_price` in both datasets | 21,000,000.00 |
| Aggregate check | Matching |

The matching row counts and total values provided evidence that the two datasets agreed on these checks.

Parquet stores data in columns rather than complete rows. This allows DuckDB to read only the columns required by an analytical query, reducing the amount of data that needs to be processed.

**Evidence:**

- [Parquet conversion and result checks](Pictures/T2_Parquet_Check.png)
- [Parquet conversion script](to_parquet.py)
- [DuckDB notes][def]

<a id="task-the-race"></a>
## Task 3 — The Race (SQLite vs. DuckDB)

**Proves:** [LG2](#lg2)

**What I did**

I compared SQLite and DuckDB using two analytical queries:

1. A dashboard query grouping costs by machine, site and technician.
2. A monthly report grouping jobs and costs by month and machine.

I used five interleaved runs for each engine. Both engines received a warm-up run before the measurements. I then alternated the engines and compared their median execution times.

Using the median helped reduce the influence of unusually slow individual runs.

**Results**

| Query | SQLite median | DuckDB median | DuckDB performance |
|---|---:|---:|---:|
| Dashboard | 3,074.2 ms | 27.3 ms | About 112.8× faster |
| Monthly report | 2,528.3 ms | 74.1 ms | About 34.1× faster |

DuckDB was considerably faster for both analytical queries in my experiment.

The dashboard query showed the largest performance difference. The monthly query also benefited from DuckDB, although its performance advantage was smaller.

These results apply to my dataset, machine and test conditions. They should not be treated as universal timings for every SQLite and DuckDB workload.

**Evidence:**

- [Race benchmark results](Pictures/T3_Race_Results.png)
- [Benchmark script](race.py)
- [DuckDB notes][def]

<a id="task-the-plan"></a>
## Task 4 — The Plan (EXPLAIN ANALYZE)

**Proves:** [LG3](#lg3)

**What I did**

I used DuckDB's `EXPLAIN ANALYZE` to examine how the analytical dashboard query was executed.

The query read the Parquet file, grouped the data by machine, site and technician, and calculated the total part price.

I examined the operators, projected columns and row counts to understand where most of the processing work occurred.

**Results**

| Execution-plan detail | Observation |
|---|---|
| Data source | `READ_PARQUET` |
| Rows scanned | 2,000,000 |
| Row groups scanned | 17 out of 17 |
| Projected columns | `machine_id`, `site`, `technician`, `part_price` |
| Grouping operator | `HASH_GROUP_BY` |
| Final output rows | 350 |
| Total execution time | 0.0409 seconds |

The plan showed that DuckDB read four required columns instead of all seven columns in the dataset.

The scan and projection processed two million rows, while the grouping operation produced 350 result rows.

This helped me understand why columnar storage is useful for analytical queries: the engine can avoid reading columns that are not needed by the query.

**Evidence:**

- [Execution plan](Pictures/T4_Execution_Plan.png)
- [Execution-plan script](plan.py)
- [DuckDB notes][def]

<a id="task-the-boundary"></a>
## Task 5 — The Boundary (Where DuckDB Is the Wrong Engine)

**Proves:** [LG4](#lg4)

**What I did**

I tested the other side of the performance comparison by measuring 1,000 individual insert operations and 1,000 individual lookups in SQLite and DuckDB.

The purpose was to identify a workload where SQLite performs better and understand why DuckDB is not the best choice for every database operation.

**Results**

| Operation | SQLite | DuckDB |
|---|---:|---:|
| 1,000 individual inserts | 2.1 ms | 1,151.0 ms |
| 1,000 individual lookups | 2.2 ms | 723.2 ms |

SQLite was much faster for both individual inserts and lookups in this experiment.

This demonstrated that DuckDB is designed for analytical workloads involving large scans and aggregations, rather than repeated individual database operations.

SQLite is more suitable for operational workloads that frequently insert, update or retrieve individual records.

**Evidence:**

- [Boundary test results](Pictures/T5_Boundary_Results.png)
- [Boundary experiment script](boundary.py)
- [DuckDB notes][def]

<a id="task-the-decision"></a>
## Task 6 — The Decision (Memo to Lea and Yasmin)

**Proves:** [LG5](#lg5)

**What I did**

I prepared a decision memo explaining which data should remain in SQLite and which data should move to the analytical copy in Parquet.

My recommendation was to keep operational data and frequent individual database operations in SQLite, while using DuckDB with Parquet for large historical reports.

The benchmark results supported this decision:

- The dashboard query took 3,074.2 ms in SQLite and 27.3 ms in DuckDB.
- The monthly report took 2,528.3 ms in SQLite and 74.1 ms in DuckDB.
- The Parquet file contained two million rows and occupied 2.39 MB.

**Refresh strategy**

The analytical copy must be refreshed regularly so that reports do not become outdated.

My proposed approach was to use a scheduled refresh process, such as a nightly script, to rebuild the Parquet reporting file from the operational data.

The refresh should include checks such as row counts and total values to detect incomplete or incorrect copies. It should also record the last successful refresh time and report failures.

If the refresh stops silently, the dashboard could continue displaying old figures. For historical analysis, a one-day delay may be acceptable, but the reporting data should clearly show when it was last refreshed.

I also concluded that frequent individual writes and lookups should remain in SQLite rather than being moved to DuckDB.

**Evidence:**

- [Decision memo](decision-memo.md)
- [DuckDB notes][def]

<a id="task-zstd-compression-homework"></a>
## Task 7 — Zstd Compression Homework

**Proves:** [LG5](#lg5)

**What I did**

I completed the Zstd compression experiment to investigate whether the Parquet reporting file could be made smaller without changing its data.

I used DuckDB to create a compressed Parquet copy named `report_zstd.parquet`.

I compared the compressed file size with the original Parquet file.

**Results**

| File | Size |
|---|---:|
| Original Parquet | 2.39 MB |
| Zstd-compressed Parquet | 1.41 MB |
| Approximate storage reduction | 41% |

The Zstd-compressed file stored the same two million rows while using approximately 41% less storage.

This demonstrated that compression can reduce storage requirements without changing the underlying reporting data.

**Evidence:**

- [Zstd compression results](Pictures/T7_Zstd_Results.png)
- [Compression script](compress.py)
- [DuckDB notes][def]

## Reflection 6a

[Module 6a Reflection](../Reflections/ref06a.md)

[def]: duckdb-notes.md