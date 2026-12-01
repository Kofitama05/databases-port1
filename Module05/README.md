# Module 5 — Normalization vs. Denormalization Benchmarking Studio

This module explored how database normalization and denormalization affect data integrity, query performance, write operations and storage.

I investigated functional dependencies and candidate keys, demonstrated update, insert and delete anomalies, created a dataset containing 200,000 rows, decomposed it into a normalized 3NF schema, and compared its performance with a denormalized reporting table.

The main objective was to understand that database design involves trade-offs. A normalized schema reduces redundancy and makes updates safer, while deliberate denormalization can simplify analytical queries. However, denormalization can also increase storage requirements and the cost of maintaining duplicated information.

## Learning Goals

<a id="lg1"></a>
### LG1 — `dependencies`

Derive functional dependencies from a relation and identify candidate keys.

**Evidence:** [Task 1 — See It](#task-see-it)

<a id="lg2"></a>
### LG2 — `normalization`

Normalize a relation to 1NF, 2NF and 3NF, explaining the anomalies and dependencies addressed by the decomposition.

**Evidence:** [Task 2 — Break It](#task-break-it) and [Task 3 — Build It](#task-build-it)

<a id="lg3"></a>
### LG3 — `denormalization`

Denormalize deliberately to simplify a reporting query and evaluate the additional costs on writes and storage.

**Evidence:** [Task 4 — Race It](#task-race-it) and [Task 5 — Price It](#task-price-it)

<a id="lg4"></a>
### LG4 — `measurement`

Measure the trade-offs in query latency, write cost and database size before and after denormalization.

**Evidence:** [Task 4 — Race It](#task-race-it) and [Task 5 — Price It](#task-price-it)

<a id="lg5"></a>
### LG5 — `decision`

Decide and defend where a schema should sit on the normalization spectrum for a given workload.

**Evidence:** [Task 6 — Decide and Defend](#task-decide-and-defend)

---

<a id="task-see-it"></a>
## Task 1 — See It (Functional Dependencies and Candidate Keys)

**Proves:** [LG1](#lg1)

### What I did

I examined a five-row example of a flat job-part table containing:

- `job_id`
- `machine_id`
- `site`
- `technician`
- `part_no`
- `part_price`

I identified the functional dependencies and considered which relationships were based on assumed business rules and which could only be observed in the five example rows.

The functional dependencies I identified were:

| Functional dependency | Meaning |
|---|---|
| `job_id → machine_id` | Each job identifies its machine |
| `job_id → technician` | Each job identifies its technician |
| `machine_id → site` | Each machine determines its site |
| `part_no → part_price` | Each part number determines its price |
| `job_id → site` | A job's assigned machine determines its site |

The dependency `job_id → site` is implied by `job_id → machine_id` and `machine_id → site`.

The candidate key for a job-part row is:

**`(job_id, part_no)`**

This combination identifies each individual part used in a job. Both attributes are necessary because one job can contain multiple parts, and the same part can appear in different jobs.

I also considered why five example rows are not enough to prove every functional dependency. Some relationships must be supported by business rules rather than simply assumed from the sample data.

Finally, I compared the original flat-table design with the proposed normalized design using two ER sketches.

### Evidence

- [Functional dependency notes and ER sketches](normalization-notes.md)

---

<a id="task-break-it"></a>
## Task 2 — Break It (Update, Insert and Delete Anomalies)

**Proves:** [LG2](#lg2)

### What I did

I used the original five-row flat table to demonstrate three problems that can occur when the same information is stored repeatedly.

**1. Update anomaly**

I changed the site of machine `cnc-01` from Gütersloh to Bielefeld.

Because the machine's site was repeated in multiple rows, I had to update more than one record. If one row is not updated, the database can contain conflicting information about the same machine.

**2. Insert anomaly**

I demonstrated that a new part could not be recorded independently when the flat table required it to be associated with a job.

This meant that information about a part could not be stored without also providing job-related information, even when the part had not yet been assigned to a job.

**3. Delete anomaly**

I deleted the only job-part row containing part `P-0002`.

This also removed the only stored information about that part, including its price. Deleting a job-part relationship therefore caused another business fact to disappear.

These experiments showed why storing different types of information in the same flat table creates update, insert and delete anomalies.

### Evidence

- [Update anomaly](Pictures/R2_01_Update_Anomaly.png.png)
- [Insert anomaly](Pictures/R2_02_Insert_Anomaly.png.png)
- [Delete anomaly — first example](Pictures/R2_03_Delete_Anomaly01.png.png)
- [Delete anomaly — second example](Pictures/R2_03_Delete_Anomaly02.png.png)
- [Normalization notes](normalization-notes.md)

---

<a id="task-build-it"></a>
## Task 3 — Build It (200,000 Rows and 3NF)

**Proves:** [LG2](#lg2)

### What I did

I created a deliberately unnormalized table containing 200,000 rows to provide a larger dataset for the performance experiments.

The dataset contained:

- 20,000 jobs.
- 10 parts per job.
- 50 machines.
- 10 distinct part numbers in the generated dataset.

I then decomposed the flat table into four normalized tables:

1. `machine`
2. `part`
3. `job`
4. `job_part`

The design separated machine information, part information, job information and the relationship between jobs and parts.

I used primary keys and foreign-key relationships to represent the connections between the tables. I also compared the row counts to check whether the normalized `job_part` table preserved the original job-part records.

### Results

| Table | Row count |
|---|---:|
| `machine` | 50 |
| `part` | 10 |
| `job` | 20,000 |
| `job_part` | 200,000 |
| Original `flat_jobpart` | 200,000 |

The row-count integrity check returned matching counts for the original flat table and the normalized `job_part` table.

The decomposition demonstrated the purpose of normalization:

- **1NF:** Stores atomic values instead of repeating groups or lists.
- **2NF:** Removes partial dependencies, such as `part_no → part_price` from a relation with the composite key `(job_id, part_no)`.
- **3NF:** Removes transitive dependencies, such as `machine_id → site`, by storing machine information separately.

### Evidence

- [Original flat table](Pictures/R3_01_Flat_Table.png.png)
- [Normalized table counts](Pictures/R3_02_Normalized_Table_Counts.png.png)
- [Row-count integrity check](Pictures/R3_03_Row_Count_Integrity.png.png)
- [Decomposition SQL script](round3_decompose.sql)

---

<a id="task-race-it"></a>
## Task 4 — Race It (Normalized vs. Denormalized)

**Proves:** [LG3](#lg3), [LG4](#lg4)

### What I did

I created a denormalized reporting table called `report_jobpart`.

The table copied information such as site, technician and part price into every reporting row. This allowed the dashboard query to read from one table instead of joining the four normalized tables.

I compared two versions of the same analytical query:

- **Normalized query:** Joined `job`, `machine`, `job_part` and `part`.
- **Denormalized query:** Read directly from `report_jobpart`.

I executed each query three times and compared the median execution times. I also examined the query plans to understand how SQLite executed each query.

### Results

| Measurement | Result |
|---|---:|
| Normalized query median | 1.124909 seconds |
| Denormalized query median | 1.129639 seconds |
| Difference | Denormalized query was approximately 0.42% slower |

The denormalized table did not improve query performance in this particular experiment. It was slightly slower than the normalized query.

This was an important finding because it showed that removing joins does not automatically make a query faster. Table size, indexes, row width, query execution plans and cache conditions can affect the result.

The query-plan comparison also helped me understand how the two designs execute the same reporting task differently.

### Evidence

- [Reporting table row count](Pictures/R4_01_Report_Table_Count.png.png)
- [Normalized query plan](Pictures/R4_02_Normalized_Query_Plan.png.png)
- [Denormalized query plan](Pictures/R4_03_Denormalized_Query_Plan.png.png)
- [Timed comparison](Pictures/R4_04_Timed_Comparison.png.png)
- [Benchmark SQL script](round4_report.sql)

---

<a id="task-price-it"></a>
## Task 5 — Price It (Write Cost and Storage)

**Proves:** [LG3](#lg3), [LG4](#lg4)

### What I did

I measured the additional cost of maintaining duplicated information in the denormalized reporting table.

I changed the site of one machine and compared the number of rows that needed to be updated in the normalized and denormalized designs.

In the normalized design, the site was stored once in the `machine` table. In the reporting table, the site was repeated across every row belonging to that machine.

I also compared the storage requirements of the normalized tables with the denormalized reporting table.

### Results

| Measurement | Normalized design | Denormalized design |
|---|---:|---:|
| Rows updated for one machine's site | 1 | 4,000 |
| Storage | 3,976 KB | 10,676 KB |

The normalized design required changing one row, while the denormalized reporting table required changing 4,000 rows.

The denormalized reporting table also used considerably more storage because it repeated information that was stored only once in the normalized design.

### Update timing

| Operation | Measured time |
|---|---:|
| Normalized update | 0.021883 seconds |
| Denormalized update | 0.120924 seconds |

The results demonstrated that denormalization introduced additional write and storage costs in this experiment.

A design that may be convenient for reporting can become more expensive to maintain when duplicated information changes.

### Evidence

- [Storage comparison](Pictures/R5_01_Storage_Comparison.png.png)
- [Normalization notes](normalization-notes.md)

---

<a id="task-decide-and-defend"></a>
## Task 6 — Decide and Defend (Recommendation Memo)

**Proves:** [LG5](#lg5)

### What I did

I prepared a recommendation based on the results of the normalization and denormalization experiments.

My recommendation is to keep the transactional tables normalized to 3NF because this reduces redundancy, helps prevent update anomalies and makes it easier to maintain consistent data.

I would only use a denormalized reporting table when the actual reporting workload demonstrates a meaningful benefit that justifies its additional storage and maintenance costs.

The experiment showed that:

- The denormalized query was approximately 0.42% slower.
- The denormalized table used 10,676 KB compared with 3,976 KB for the normalized tables.
- Changing one machine's site required updating 4,000 reporting rows instead of one normalized row.

### Keeping the reporting table fresh

If a denormalized reporting table is needed, it must be refreshed whenever the underlying operational data changes.

Possible approaches include:

- A trigger that updates the reporting table after changes.
- A scheduled process that rebuilds the reporting table.
- A materialized-view approach where supported by the database system.

For this workload, I would retain the normalized transactional tables and use a reporting copy only if its convenience or measured performance benefits justify the additional maintenance and storage costs.

### Evidence

- [Decision memo and supporting measurements](normalization-notes.md)

---

<a id="task-harvest"></a>
## Task 7 — Harvest and Stretch

**Proves:** [LG3](#lg3), [LG5](#lg5)

### What I did

I completed the final round by considering the questions and ideas raised during the experiments.

Some of the topics I investigated included:

- How `CROSS JOIN` generated 200,000 rows from 20,000 jobs multiplied by 10 parts per job.
- Why `printf('%.2f', ...)` stored the generated part price as text in the original flat table.
- How SQLite's `dbstat` virtual table helped measure storage for individual database objects.
- How indexes affected the query plan and benchmark results.
- Why the `SELECT DISTINCT` decomposition relied on the assumption that each job had one technician.

### DuckDB experiment

I also completed the DuckDB stretch experiment. I imported the 200,000-row dataset into DuckDB 2.0.0 and ran the dashboard query.

The experiment returned:

| Measurement | Result |
|---|---:|
| Rows returned | 350 |
| Wall-clock time | 12.28 ms |

DuckDB was much faster than the SQLite queries in this experiment. Its columnar engine may reduce the need for a separate denormalized reporting table in some analytical workloads.

However, this was only one run, and the DuckDB flat-table query was not identical to SQLite's normalized join query. Therefore, this result is an interesting observation rather than a controlled performance comparison.

### Evidence

- [DuckDB dashboard result](Pictures/R7_01_DuckDB_Dashboard_Result.png.png)
- [DuckDB experiment database](round7.duckdb)

---

## Reflection

[Module 5 Reflection](../Reflections/ref05.md)