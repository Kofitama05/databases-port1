# Module 05 — Normalization vs. Denormalization

## Round 1 — See it: Dependencies and Two Pictures

### 1. Functional Dependencies (FDs)

A functional dependency means that one attribute, or a group of attributes, determines the value of another attribute.

Based on the five-row example and the meaning of the data, I identified the following functional dependencies:

| Functional dependency | Explanation | Classification |
|---|---|---|
| `job_id → technician` | Each job is assigned to one technician | Assumed business rule |
| `job_id → machine_id` | Each job is assigned to one machine | Assumed business rule |
| `machine_id → site` | Each machine belongs to one site | Assumed business rule |
| `part_no → part_price` | A part number identifies its price | Assumed business rule |
| `job_id → site` | A job's site follows from its assigned machine | Implied dependency |

The dependency `job_id → site` follows from the combination of `job_id → machine_id` and `machine_id → site`. Therefore, it is an implied dependency rather than an independent rule.

These relationships are based on the assumed meaning of the data. The five sample rows alone cannot prove that the dependencies always hold. They must be supported by the actual business rules.

### 2. Candidate Key

The candidate key for the original job-part table is:

**`(job_id, part_no)`**

Both attributes are required because one job can contain multiple parts, and the same part can appear in different jobs.

Together, `job_id` and `part_no` uniquely identify each job-part row in the example.

### 3. ER Sketch — Original Flat Table

The first sketch represents the original flat table, where job, machine, site, technician and part information are stored together.

![ER Sketch 1 — Original flat table](<ER Sketch 1.jpg>)

### 4. ER Sketch — Normalized Design

The second sketch represents the normalized design. It separates machine, part, job and job-part information into different tables.

![ER Sketch 2 — Normalized design](<ER Sketch 2-1.jpg>)

### 5. LLM Comparison

I compared my functional dependency list with an LLM-generated list.

The main dependencies identified by both were:

- `job_id → technician`
- `machine_id → site`
- `part_no → part_price`

The LLM also identified `job_id → machine_id` and the implied dependency `job_id → site`.

I treated the dependencies involving technician, machine and site as assumptions based on the meaning of the data rather than conclusions that could be proven from the five sample rows.

This exercise taught me that functional dependencies should be based on the actual rules of the data, not simply on patterns that happen to appear in a small sample.

---

## Round 2 — Break it: Cause the Anomalies

### 1. Update Anomaly

I updated the site of machine `cnc-01` from Gütersloh to Bielefeld using the following SQL statement:

```sql
UPDATE flat5
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-01';
```

Three rows were affected because `cnc-01` appeared three times in the table.

This demonstrated an update anomaly because the same machine-site information was stored repeatedly. If only some of these rows were updated, the database could contain conflicting site information for the same machine.

### 2. Insert Anomaly

I inserted a new part, `P-0004`, with a price of 9.50, even though it was not assigned to a job.

To insert the part into the flat table, I had to use `NULL` values for `job_id`, `machine_id`, `site` and `technician`.

This demonstrated an insert anomaly because the flat table mixes part information with job information. A separate `part` table would allow a new part to be stored independently without requiring an associated job.

### 3. Delete Anomaly

I deleted the only row containing part `P-0002` using:

```sql
DELETE FROM flat5
WHERE job_id = 1 AND part_no = 'P-0002';
```

After deletion, a search for `P-0002` returned no rows.

The information that disappeared was that part `P-0002` exists and has a price of 7.00.

This demonstrated a delete anomaly because deleting a job-part relationship also removed the only stored information about the part.

### 4. Conclusion

The three experiments showed that storing different types of information in one flat table creates update, insert and delete anomalies.

Separating jobs, machines, parts and job-part relationships into different tables can reduce these problems and improve data consistency.

---

## Round 3 — Build it

### 1. Building the Flat Table

I created the `flat_jobpart` table with 200,000 rows, representing 20,000 jobs with exactly 10 parts per job.

The table contains the following columns:

- `job_id`
- `machine_id`
- `site`
- `technician`
- `part_no`
- `part_price`
- `done_on`

I also created an index on `machine_id` called `ix_flat_machine`.

### 2. Decomposition into Normalized Tables

I decomposed the flat table into four tables:

- `machine`
- `part`
- `job`
- `job_part`

The normalized structure separates machine information, part information, job information and the relationship between jobs and parts.

This reduces unnecessary repetition and allows each type of information to be maintained separately.

### 3. Table Row Counts

After decomposition, I checked the number of rows in each normalized table.

| Table | Number of rows |
|---|---:|
| `machine` | 50 |
| `part` | 10 |
| `job` | 20,000 |
| `job_part` | 200,000 |

The original flat table contained 200,000 rows, and the normalized `job_part` table also contained 200,000 rows.

**Why does `part` have 10 rows instead of 40?**

The data-generation instructions create exactly 10 parts per job. The generated part numbers therefore contain only 10 distinct values.

The `% 40` expression does not generate 40 different parts in this setup because of how the part numbers are generated.

### 4. Integrity Check

I compared the number of rows in the original flat table with the number of rows in the normalized `job_part` table.

| Measurement | Number of rows |
|---|---:|
| `flat_rows` | 200,000 |
| `normalized_rows` | 200,000 |

Both counts matched, so all 200,000 job-part relationships were preserved during decomposition.

### 5. Foreign-Key Enforcement

SQLite has foreign-key enforcement switched off by default.

I added the following statement to the decomposition SQL file:

```sql
PRAGMA foreign_keys = ON;
```

I then reran the decomposition. The tables loaded successfully again, with 200,000 rows in both the flat table and `job_part`.

Afterwards, I ran:

```sql
PRAGMA foreign_key_check;
```

It returned no rows, meaning no foreign-key violations were reported.

This check helped confirm that the foreign-key relationships in the normalized design were valid.

---

## Round 4 — Normalized versus Denormalized Performance

### 1. Reporting Table

I created `report_jobpart` by joining the `job`, `machine`, `job_part` and `part` tables.

The reporting table contains 200,000 rows and copies the site, technician and part price into each reporting row.

I also created an index on `machine_id` called `ix_report_machine`.

### Query Results

Both the normalized query (Query A) and the denormalized query (Query B) returned the same grouped results.

I executed each query three times and calculated the median execution time.

| Measurement | Execution time |
|---|---:|
| Normalized A — Run 1 | 1.092591 s |
| Normalized A — Run 2 | 1.124909 s |
| Normalized A — Run 3 | 1.146640 s |
| **Normalized A — Median** | **1.124909 s** |
| Denormalized B — Run 1 | 1.129639 s |
| Denormalized B — Run 2 | 1.136586 s |
| Denormalized B — Run 3 | 1.085538 s |
| **Denormalized B — Median** | **1.129639 s** |

The denormalized query was approximately 0.42% slower by median in this experiment.

Therefore, denormalization did not produce a measurable speed improvement in this test.

### Query Plan Comparison

I compared the query execution plans for both designs.

The normalized query scanned `job_part`, searched the other tables using their keys or indexes, and used a temporary B-tree for grouping.

The denormalized query scanned `report_jobpart` using `ix_report_machine` and also used a temporary B-tree for grouping.

This showed that the normalized design required joins across multiple tables, while the denormalized design could retrieve the reporting information from one table.

### Index Experiment

I dropped `ix_report_machine` and checked the query plan again.

The query plan changed to a full table scan of `report_jobpart`.

One additional timed run without the index took 1.014999 seconds. This was faster than the three indexed runs, although it was only one run and is not directly comparable with the indexed median.

I recreated `ix_report_machine` afterwards and verified that it was restored.

### Conclusion

Denormalization removes row-level joins to the machine and part tables and the job-part relationship at reporting time.

However, it does not guarantee a faster query. The reporting table still has to be scanned, and using an index can add overhead depending on the query and data.

In this experiment, the normalized and denormalized queries had very similar performance. The denormalized query was slightly slower by median.

### 2. Normalization and Denormalization Across the Modules

Normalization reduces data duplication and helps prevent update, insert and delete anomalies.

Examples include:

- **Module 3:** Separate `customer`, `orders` and `order_line` tables.
- **Module 5:** Separate `machine`, `part`, `job` and `job_part` tables.

Accidental denormalization creates unnecessary repetition. An example is storing several parts in one `parts_used` field, as discussed in Module 2.

Mild denormalization copies information to simplify queries. An example is storing the machine name with every reading, as discussed in Module 1.

Deliberate denormalization duplicates data for reporting purposes. In Module 5, `report_jobpart` stores site, technician and part price together to reduce joins.

Other examples include:

- **Module 6b:** JSON metadata allows flexible device information.
- **Star schemas:** Fact and dimension tables organize data for analytical queries.

**Conclusion**

Normalization improves data consistency, while denormalization can simplify reporting queries and may improve read performance.

However, the Round 4 experiment showed that denormalization does not always make queries faster. Performance depends on the query plan, indexes and workload.

### Individual Consideration — Comparing Query Plans

The normalized query used joins across several tables, while the denormalized query scanned `report_jobpart`.

Removing the index changed the query plan to a full table scan. This demonstrated how indexes can influence SQLite's query execution.

---

## Round 5 — Price it: Writes and Storage

### 1. Update Cost

I compared the cost of changing the site of machine `cnc-02` in the normalized and denormalized designs.

**Normalized update:**

```sql
UPDATE machine
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-02';
```

- Rows changed: 1
- Run time: 0.021883 seconds

**Denormalized update:**

```sql
UPDATE report_jobpart
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-02';
```

- Rows changed: 4,000
- Run time: 0.120924 seconds

The denormalized table required 4,000 rows to be updated because the site value was repeated across the reporting records.

In the normalized design, the site was stored once in the `machine` table, so only one row needed to be updated.

This demonstrated that duplicated data increases the amount of work required when shared information changes.

### 2. Storage Cost

I used SQLite's `dbstat` virtual table to measure the storage used by each design.

| Design | Storage (bytes) | Storage (KB) |
|---|---:|---:|
| Normalized (`job`, `job_part`, `part`, `machine`) | 4,071,424 | 3,976 |
| Denormalized (`report_jobpart`) | 10,932,224 | 10,676 |

The denormalized reporting table used 6,700 KB more storage than the normalized tables combined.

This showed that storing repeated information increases storage requirements.

### 3. Performance and Cost Comparison

The dashboard query timings below are the median measurements from Round 4.

| Measurement | Normalized (3NF) | Denormalized (`report_jobpart`) |
|---|---:|---:|
| Dashboard query median | 1,124.909 ms | 1,129.639 ms |
| Rows changed by one site update | 1 | 4,000 |
| Storage | 3,976 KB | 10,676 KB |
| Redundancy | None in the compared design | Site, technician and part price repeated |

### 4. Conclusion

In this experiment, denormalization did not make the dashboard query faster.

The denormalized table also used more storage and required many more rows to be changed when the site value was updated.

The normalized design stored the site once and required only one row to be updated. The denormalized design copied the site value into 4,000 reporting rows.

This demonstrated the trade-off between the two designs:

- Normalization reduces duplication, storage requirements and the cost of maintaining shared information.
- Denormalization can simplify reporting queries, but increases storage requirements and the cost of maintaining duplicated data.

In this experiment, the normalized design performed slightly better in the dashboard benchmark and required less storage and fewer updates.

### 5. Individual Consideration — Exchange Question

My measurements showed that the normalized query median was 1,124.909 ms, while the denormalized query median was 1,129.639 ms.

The results were very close, and the denormalized query was slightly slower in this experiment.

This showed me that removing joins does not automatically make a query faster. The overall performance also depends on the query plan, indexes and amount of data being processed.

---

## Round 6 — Decide and Defend

I recommend keeping the transactional tables normalized in 3NF while using a denormalized reporting table for dashboard queries when the reporting requirements justify it.

The benchmark showed very similar query times: 1,124.909 ms for the normalized design and 1,129.639 ms for the denormalized design.

The normalized tables used 3,976 KB of storage, compared with 10,676 KB for the denormalized reporting table.

The denormalized table also required 4,000 rows to be updated when the site of one machine changed, compared with only one row in the normalized design.

Therefore, my recommendation is not based on a measured speed improvement. Instead, the reporting table may still be useful because it simplifies reporting queries and reduces the number of joins required.

If the reporting table is used, I recommend rebuilding or refreshing it on a defined schedule. The refresh frequency should depend on how current the dashboard information needs to be. This would help control data staleness while keeping the transactional data in 3NF.

---

## Round 7 — Harvest and Stretch

### 1. Curiosities

During this module, I explored several additional aspects of the database implementation:

- Using `CROSS JOIN` to generate 200,000 rows from 20,000 jobs multiplied by 10 parts per job.
- Using `printf('%.2f', …)` to format prices and store them as TEXT.
- Using SQLite's `dbstat` virtual table to measure storage consumption.
- Examining the query plan for the denormalized reporting table.
- Using `SELECT DISTINCT` based on the assumption that each job has one technician.

These observations helped me understand more about data generation, storage measurement and query execution in SQLite.

### 2. DuckDB Experiment

I imported the 200,000-row dataset into DuckDB 2.0.0 and ran the dashboard query.

The results were:

| Measurement | Result |
|---|---:|
| Rows returned | 350 |
| Wall-clock time | 12.28 ms |

DuckDB was much faster than the SQLite queries in this experiment.

Its columnar engine may reduce the need for a separate denormalized reporting table in some analytical workloads.

However, this was only one run, and the DuckDB flat-table query was not identical to SQLite's normalized join query.

Therefore, the result is an interesting observation rather than a controlled performance comparison.

---

