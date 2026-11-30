## Round 1 — See it: Dependencies and two pictures 

1. Functional dependencies (FDs) : A functional dependency means that one attribute or a group of attributes determines another attribute.
Based on the five-row example and the meaning of the data, I identified these dependencies:
Functional dependency                      Explanation            
job_id → machine_id               Each job is assigned to a machine.
job_id → technician            Each job is assigned to a technician.
machine_id → site                   A machine belongs to a site.
part_no → part_price             A part number identifies its price.
job_id → site                A job's site follows from its assigned machine.

2. Candidate key
The candidate key for the original job-part table is: (job_id, part_no)
Both attributes are needed because one job can contain multiple parts, and the same part can appear in different jobs. Together, they uniquely identify each job-part row.

3. ER sketch — Original table

4. ER sketch — normalized design

5. LLM comparison
I compared my functional dependency list with an LLM-generated list.
The main dependencies agreed upon were: job_id → technician , machine_id → site,
part_no → part_price.
The LLM also identified job_id → machine_id and the implied dependency job_id → site.
I treated the dependencies involving technician, machine_id and site as observed patterns rather than guaranteed rules. Five rows are not enough to prove that these relationships always hold.
This exercise taught me that functional dependencies should be based on the actual rules of the data, not simply on patterns that happen to appear in a small sample.

## Round 2 — Break it: Cause the anomalies
1. Update anomaly
I updated the site of machine cnc-01 from Gütersloh to Bielefeld using:
UPDATE flat5
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-01';

Three rows were affected because cnc-01 appeared three times in the table.

This demonstrated an update anomaly because the same machine-site information was stored repeatedly. If only some of these rows were updated, the database could contain conflicting site information for the same machine.

2. Insert anomaly
I inserted a new part, P-0004, with a price of 9.50 even though it was not assigned to a job.
I had to use NULL values for job_id, machine_id, site and technician.

This demonstrated an insert anomaly because the flat table mixes part information with job information. A separate PART table would allow a new part to be stored independently.

3. Delete anomaly
I deleted the only row containing part P-0002:
DELETE FROM flat5
WHERE job_id = 1 AND part_no = 'P-0002';

After deletion, a search for P-0002 returned no rows.

The information that disappeared was that part P-0002 exists and has a price of 7.00. This demonstrated a delete anomaly because deleting a job-part relationship also removed the only stored information about the part.

4. Conclusion
The three experiments showed that storing different types of information in one flat table creates update, insert and delete anomalies. Separating jobs, machines, parts and job-part relationships into different tables can reduce these problems.

## Round 3: Build it
1. Building the flat table
I created the flat_jobpart table with 200,000 rows, representing 20,000 jobs with exactly 10 parts per job.
The table contains: job_id , machine_id, site, technician,part_no,part_price and done_on
I also created an index on machine_id called ix_flat_machine.

2. Decomposition into normalized tables
I decomposed the flat table into four tables: machine ,part ,job ,job_part.
The normalized structure separates machine information, part information, job information and the relationship between jobs and parts.

3. Table row counts
Table                                                    Number of rows
machine                                                        50
part                                                           10
job                                                           20,000
job_part                                                      200,000

The original flat table contained 200,000 rows, and the normalized job_part table also contains 200,000 rows.

Why does part have 10 rows, not 40?

The data-generation instructions create exactly 10 parts per job. The generated part numbers therefore contain only 10 distinct values. The % 40 expression does not generate 40 different parts in this setup.

4. Integrity check

I compared the number of rows in the original flat table with the number of rows in the normalized job_part table.
flat_rows: 200,000
normalized_rows: 200,000
Both counts matched, so all 200,000 job-part relationships were preserved.

5. Foreign-key enforcement
SQLite has foreign-key enforcement switched off by default.
I added: PRAGMA foreign_keys = ON; to the decomposition SQL file and reran the decomposition.
The tables loaded successfully again with 200,000 rows in both the flat table and job_part.
I then ran PRAGMA foreign_key_check;. It returned no rows, meaning no foreign-key violations were reported.

## Round 4 — Normalized versus denormalized performance
1. Reporting table
I created report_jobpart by joining job, machine, job_part and part. The reporting table contains 200,000 rows and copies the site, technician and part price into each reporting row. I also created the index ix_report_machine on machine_id.

Query results
Both the normalized query A and denormalized query B returned the same grouped results.

Measurement                                                     Time
Normalized A — Run 1                                           1.092591 s
Normalized A — Run 2                                           1.124909 s
Normalized A — Run 3                                           1.146640 s
Normalized A — median                                          1.124909 s
Denormalized B — Run 1                                         1.129639 s
Denormalized B — Run 2                                         1.136586 s
Denormalized B — Run 3                                         1.085538 s
Denormalized B — median                                        1.129639 s

The denormalized query was approximately 0.42% slower by median in this experiment. Therefore, denormalization did not produce a measurable speed improvement in this test.

Query plan comparison
The normalized query scanned job_part, searched the other tables using their keys or indexes, and used a temporary B-tree for grouping.

The denormalized query scanned report_jobpart using ix_report_machine and also used a temporary B-tree for grouping.

Index experiment
After dropping ix_report_machine, the query plan changed to a full table scan of report_jobpart. One additional timed run without the index took 1.014999 seconds. This was faster than the three indexed runs, although it was only one run and is not a directly comparable median.

I recreated ix_report_machine afterwards and verified that it was restored.

Conclusion
Denormalization removes row-level joins to the machine and part tables and the job-part relationship at reporting time. However, it does not guarantee a faster query. The reporting table still has to be scanned, and the index scan can add overhead. In this experiment, the normalized and denormalized queries had very similar performance.

2. Normalization and denormalization across the modules
Normalization reduces data duplication and prevents update, insert and delete anomalies. Examples include:
Module 3: separate customer, orders and order_line tables.
Module 5: machine, part, job and job_part.

Accidental denormalization creates unnecessary repetition, such as storing several parts in one parts_used field (Module 2).

Mild denormalization copies information to simplify queries, such as storing the machine name with every reading (Module 1).

Deliberate denormalization duplicates data for faster reporting. In Module 5, report_jobpart stores site, technician and part price together to reduce joins.

Other examples:
Module 6b: JSON metadata allows flexible device information.
Star schemas use fact and dimension tables for analytical queries.

Conclusion: Normalization improves data consistency, while denormalization can simplify reporting and improve read performance. However, our Round 4 experiment showed that denormalization does not always make queries faster. Performance depends on the query plan, indexes and workload.

Individual consideration — Comparing query plans
The normalized query used joins across several tables, while the denormalized query scanned report_jobpart. Removing the index changed the plan to a full table scan, showing how indexes influence SQLite's query execution.

## Round 5 — Price it: writes and storage
1. Update cost
I compared the cost of changing the site of machine cnc-02 in the normalized and denormalized designs.

Normalized update:
UPDATE machine
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-02';
Rows changed: 1
Run time: 0.021883 seconds

Denormalized update:
UPDATE report_jobpart
SET site = 'Bielefeld'
WHERE machine_id = 'cnc-02';
Rows changed: 4,000
Run time: 0.120924 seconds

The denormalized table required 4,000 rows to be updated because the site value was repeated across the reporting records. In the normalized design, the site was stored once in the machine table.

2. Storage cost
I used SQLite's dbstat virtual table to measure the storage used by each design.

Design                                        Storage (bytes)     Storage (KB)
Normalized (job, job_part, part, machine)       4,071,424           3,976
Denormalized (report_jobpart)                   10,932,224          10,676

The denormalized reporting table used 6,700 KB more storage than the normalized tables combined.

3. Performance and cost comparison

The dashboard query timings below are the medians measured in Round 4.

Design       Dashboard query median   Rows changed by one site update  Storage   Redundancy
Normalized (3NF)  1,124.909 ms                       1                 3,976 KB    None
Denormalized      1,129.639 ms                     4,000               10,676 KB    Site,  
(report_jobpart)                                                                 technician and part price repeated

4. Conclusion
In this experiment, denormalization did not make the dashboard query faster. The denormalized table also used more storage and required many more rows to be changed when the site value was updated.
The normalized design stored the site once and required only one row to be updated. The denormalized design copied the site value into 4,000 reporting rows.
This demonstrates the trade-off: denormalization can simplify reporting queries, but it increases storage requirements and the cost of maintaining duplicated data.

5. Individual consideration — Exchange question
My measurements showed that the normalized query median was 1,124.909 ms and the denormalized query median was 1,129.639 ms. The results were very close, and the denormalized query was slightly slower in this experiment.

## Round 6 — Decide and defend
I recommend a denormalized reporting table for the dashboard while keeping transactional tables in 3NF. Our benchmark showed similar query times: 1,124.909 ms normalized and 1,129.639 ms denormalized. The normalized tables used 3,976 KB, compared with 10,676 KB for the reporting table. I recommend a scheduled rebuild to keep the reporting table up to date and prevent stale data.

## Round 7 — Harvest and stretch

Curiosities
CROSS JOIN generating 200,000 rows from 20,000 × 10.
printf('%.2f', …) storing prices as TEXT.
The storage measurements from dbstat.
The query plan for the denormalized reporting table.
The SELECT DISTINCT assumption that each job has one technician.

DuckDB experiment
I imported the 200,000-row dataset into DuckDB 2.0.0 and ran the dashboard query.
Rows returned: 350
Wall-clock time: 12.28 ms
DuckDB was much faster than the SQLite queries in this experiment. Its columnar engine may reduce the need for a separate denormalized reporting table. However, this was one run, and the DuckDB flat-table query was not identical to SQLite's normalized join query.
