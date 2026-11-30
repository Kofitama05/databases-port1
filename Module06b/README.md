# Module 6b — Polyglot Persistence & the Decision

This module explored how different database storage approaches can serve different workloads. I compared local SQLite with a shared PostgreSQL server, stored and queried semi-structured JSON data, evaluated key-value storage against SQLite, and prepared a decision record explaining which database engine is appropriate for different workloads.

The main objective was to understand that one database engine does not necessarily serve every workload equally well. Database choices should be supported by evidence, measurements and an understanding of the trade-offs.

## Learning Goals

<a id="lg1"></a>
### LG1 — `json`

Store semi-structured data (JSON) in SQLite and query it with `json_extract`/`json_each` and an expression index.

**Evidence:** [Task 2 — The Shape (JSON Metadata)](#task-the-shape)

<a id="lg2"></a>
### LG2 — `key-value`

Implement and evaluate a key-value access pattern against SQLite.

**Evidence:** [Task 2 — Key-Value Benchmark](#task-key-value-benchmark)

<a id="lg3"></a>
### LG3 — `consistency`

Explain ACID vs. BASE and the CAP theorem in terms of the systems you actually ran.

**Evidence:** [Task 1 — The Boundary](#task-the-boundary)

<a id="lg4"></a>
### LG4 — `decision`

Choose an engine per workload and defend the choice with a measurement.

**Evidence:** [Task 3 — The Decision](#task-the-decision)

<a id="lg5"></a>
### LG5 — `server`

Say what changes — and what gets harder — when the same data lives on a server.

**Evidence:** [Task 1 — The Boundary](#task-the-boundary)

<a id="task-the-boundary"></a>
## Task 1 — The Boundary (Local vs. Remote)

**Proves:** [LG3](#lg3), [LG5](#lg5)

**What I did**

I explored the difference between using a local SQLite database and a shared PostgreSQL server.

During the classroom session, I connected to the shared PostgreSQL database through pgweb. After the lecturer disconnected the database server, pgweb lost its database connection and I could no longer log in.

This demonstrated that a remote database depends on server availability, network connectivity and login credentials. A local SQLite database does not depend on a separate database server or network connection.

**Three observations**

- **What becomes easier?** A shared PostgreSQL server allows multiple users to connect to the same database without passing database files between computers.
- **What becomes harder?** A remote database requires server availability, network connectivity, login credentials and additional administration.
- **What failure does the server introduce?** If the remote database server becomes unavailable, clients lose access to the database.

**Two-writer experiment**

Because the classroom PostgreSQL server was unavailable for the two-writer experiment, I completed the SQLite fallback experiment using two independent connections.

Writer 1 started a transaction with `BEGIN IMMEDIATE` and updated the machine record. While Writer 1 held the write lock, Writer 2 attempted to update the same record.

| Experiment | Observation |
|---|---|
| Writer 1 | Started a write transaction |
| Writer 2 | Received `database is locked` |
| Writer 1 | Successfully committed the transaction |
| Final `parts_produced` value | 1 |

The experiment showed that SQLite supports multiple connections, but only one writer can hold a write transaction at a time.

**ACID, BASE and CAP**

The experiment helped me understand the difference between local transactional storage and a distributed database system.

- **ACID:** SQLite uses transactions. In my experiment, Writer 1 started and committed a transaction, while the competing writer could not proceed during the write lock.
- **BASE:** BASE describes a deliberate distributed-systems trade-off involving basic availability, soft state and eventual consistency. I did not run a BASE system in this experiment.
- **CAP:** During a network partition, a distributed system must choose between consistency and availability. The classroom server disconnection demonstrated the dependency on server availability, but it was not a direct network-partition experiment.

**Evidence:**

- [Two-writer locking experiment](Pictures/T1_Two_Writer_Locking.png)
- [Boundary experiment script](boundary.py)
- [Polyglot notes](polyglot-notes.md)

<a id="task-the-shape"></a>
## Task 2 — The Shape (JSON Metadata)

**Proves:** [LG1](#lg1)

**What I did**

I explored how SQLite can store flexible JSON metadata and query individual properties without creating a separate table column for every possible vendor field.

I created a `device` table in SQLite containing:

- `device_id` — the primary key.
- `name` — the device name.
- `meta` — JSON metadata stored as text.

The table uses `CHECK (json_valid(meta))` to ensure that the metadata contains valid JSON.

I inserted 1,000 device records containing information such as vendor names and firmware versions.

I tested three JSON features:

- `json_extract()` retrieved values such as vendor names.
- `->>` retrieved individual scalar values such as firmware versions.
- `json_each()` expanded JSON properties into separate rows.

I then created an expression index:

```sql
CREATE INDEX ix_device_vendor
ON device(json_extract(meta, '$.vendor'));
```

I used `EXPLAIN QUERY PLAN` to compare two queries.

The query using `json_extract(meta, '$.vendor')` used the expression index. However, the query using `meta ->> 'vendor'` performed a table scan.

This demonstrated that SQLite expression indexes depend on the exact expression used in the query. Although both expressions can retrieve a vendor value, they are not interchangeable when using this index.

**Evidence:**

- [JSON query plan](Pictures/T2_JSON_Query_Plan.png)
- [JSON benchmark script](json_bench.py)
- [Polyglot notes](polyglot-notes.md)

<a id="task-key-value-benchmark"></a>
## Task 2 — Key-Value Benchmark (Shelve vs. SQLite)

**Proves:** [LG2](#lg2)

**What I did**

I compared Python's Shelve key-value storage with SQLite using 20,000 dashboard session keys.

Each session contained a user identifier and a filter value. I measured the time required to write and read all 20,000 records.

**Results**

| Operation | Shelve | SQLite |
|---|---:|---:|
| Write 20,000 records | 99.019 seconds | 0.068 seconds |
| Read 20,000 records | 0.326 seconds | 1.984 seconds |

SQLite was much faster when writing the session records, while Shelve was faster when reading them.

The results showed that the choice of storage depends on the workload. SQLite performed better for writing in this experiment, while Shelve performed better for reading. These measurements apply to this particular test and do not establish that one option is always faster.

**Evidence:**

- [Key-value benchmark results](Pictures/T2_Key_Value_Benchmark.png)
- [Key-value benchmark script](kv_compare.py)
- [Benchmark notes](polyglot-notes.md)

<a id="task-the-decision"></a>
## Task 3 — The Decision (Record and Defence)

**Proves:** [LG4](#lg4)

**What I did**

I prepared a decision record comparing database choices for different workloads. I considered the performance measurements, data integrity, storage requirements, operational costs and possible failures for each workload.

**My decisions**

| Workload | Selected engine | Reason |
|---|---|---|
| Month-end reporting over two years | DuckDB + Parquet | Better analytical query performance and compact historical storage |
| Sensor/job ingestion every 30 seconds | SQLite | Supports transactions, constraints and UPSERT |
| Vendor metadata with changing fields | SQLite with JSON | Supports flexible metadata and JSON queries |
| Dashboard session state | SQLite | Much faster writing in my benchmark |
| Concurrent network users | PostgreSQL | Provides a shared database server for multiple network clients |

**Individual defence and review**

I considered the following questions when reviewing my decisions:

**Which row has no direct measurement?**

The PostgreSQL choice for concurrent network users has no direct performance measurement because the shared classroom server was unavailable for the two-writer benchmark. The SQLite fallback experiment provides an observation about SQLite locking, not a PostgreSQL performance benchmark.

**Where does the choice duplicate data, and who updates it?**

The Parquet reporting copy duplicates historical data from SQLite. A scheduled refresh process must update it. The Module 5 reporting experiment also demonstrated the additional update work associated with duplicated data.

**What breaks if two people write at the same time?**

In my SQLite experiment, the second writer received `database is locked` while the first writer held the write transaction.

**Why is this a database and not three spreadsheets?**

A database provides structured tables, relationships, constraints, transactions, indexes and queries. These features help maintain consistent data and retrieve information reliably.

**If only one engine were allowed**

If only one engine could be used, I would choose SQLite because it supports operational data, transactions, constraints and JSON queries in one local database.

The first major compromise would be analytical reporting. My earlier Module 6a dashboard benchmark took 3,074.2 ms in SQLite compared with 27.3 ms in DuckDB.

**Evidence:**

- [Decision record](decision-record.md)
- [Polyglot notes](polyglot-notes.md)

## Project Ticket — Aircraft Performance Analytics

**What I did**

I prepared a project proposal titled **Aircraft Performance Analytics**.

The proposed project focuses on identifying aircraft engines showing signs of performance deterioration before failure occurs.

The planned analysis includes:

- Investigating unusual temperature and pressure trends.
- Examining fuel-related indicators where suitable measurements are available.
- Identifying abnormal engine performance and possible warning signs.
- Estimating remaining useful life to support maintenance planning.

The proposed data source is the publicly available NASA C-MAPSS Turbofan Engine Degradation dataset, which contains simulated engine operating cycles and sensor measurements.

The first database query will identify engine units showing abnormal performance trends or warning signs that may require maintenance.

**Evidence:**

- [Aircraft Performance Analytics project ticket](project-ticket.md)

## Reflection 6b

[Module 6b Reflection](../Reflections/ref06b.md)