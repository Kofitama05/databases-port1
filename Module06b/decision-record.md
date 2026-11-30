## Task 3: Decision Record

# Module 6b — Task 3: Decision Record

| Workload | Engine | Why | Evidence | Cost accepted | What breaks if stale or missing? |
|---|---|---|---|---|---|
| Month-end report over two years | DuckDB + Parquet | DuckDB was much faster for the analytical reports, while Parquet provides a compact historical data copy. | Dashboard: SQLite 3,074.2 ms; DuckDB 27.3 ms. Monthly report: SQLite 2,528.3 ms; DuckDB 74.1 ms. The Parquet file held 2,000,000 rows and used 2.39 MB. | The Parquet copy must be refreshed, and the dashboard may not contain the latest operational data. | A failed refresh could leave the dashboard showing outdated figures. |
| Sensor/job ingest every 30 seconds; a crash must not lose rows | SQLite | SQLite supports transactional storage and the Module 4 constraints and UPSERT prevent invalid or duplicate readings. | The unique index on `(sensor_id, ts)` handled repeated readings. Running `ingest.py` twice left the total at 2 readings. | SQLite serializes writes; a competing writer may have to wait or receive a lock error. | Missing or uncommitted readings could leave gaps in the machine history. |
| Vendor metadata that gains fields | SQLite with JSON | JSON allows vendor-specific fields to be added without changing the table structure for every new field. | `json_valid` checked the JSON; `json_each` expanded its properties. The expression index was used by the matching `json_extract` query, while the `->>` query performed a table scan. | JSON fields are less convenient to validate, join and index than ordinary relational columns. Queries must use the indexed expression consistently. | Missing or invalid metadata could make vendor information incomplete; the JSON validity check rejects invalid JSON. |
| Dashboard session state | SQLite | SQLite was much faster at writing 20,000 session records in our benchmark and supports SQL queries across sessions. | Shelve: 99.019 s to write and 0.326 s to read. SQLite: 0.068 s to write and 1.984 s to read. | Individual key lookups were slower than Shelve in this test. | Missing session records could interrupt or reset users' dashboard sessions. |
| Concurrent users on a network | PostgreSQL | A shared database server is designed to provide database access to multiple network clients. | In the SQLite fallback experiment, Writer 1 held a `BEGIN IMMEDIATE` transaction and Writer 2 received `database is locked`. | PostgreSQL requires server availability, network connectivity, credentials and administration. | A server or network outage could prevent all connected clients from accessing the database. |

## Individual defence notes

**Which row has no measurement behind it?**

The PostgreSQL choice for concurrent network users has no direct performance measurement from my experiment because the shared classroom server was unavailable. The SQLite two-writer experiment provides an observation about SQLite locking, but it is not a PostgreSQL benchmark.

**Where does the choice duplicate data, and who updates it?**

The Parquet reporting copy duplicates historical data from SQLite. The scheduled refresh process must update it. The Module 5 reporting table also duplicated site, technician and part-price information; our experiment showed that changing the site required updating 4,000 rows instead of one.

**What breaks if two people write at the same time?**

In my SQLite experiment, the second writer received `database is locked` while the first writer held its write transaction. A shared multi-user system would need an engine and transaction design that handles concurrent clients.

**Why is this a database and not three spreadsheets?**

The database provides structured tables, relationships, constraints, transactions, indexes and queries. These features help maintain consistent data and retrieve information reliably.

## Individual review and change

I reviewed the decisions against the measurements. I would keep SQLite for operational ingestion, JSON metadata and dashboard sessions, while using DuckDB with Parquet for large historical reports. I would use PostgreSQL if concurrent network access becomes a requirement.

## If only one engine were allowed

If only one engine could be used, I would choose **SQLite** for this workload because it supports the operational data, constraints, transactions and JSON queries in one local database. The first major compromise would be analytical reporting: our dashboard test took 3,074.2 ms in SQLite compared with 27.3 ms in DuckDB. Concurrent writers would also need careful handling because the second writer encountered a lock in our experiment.

