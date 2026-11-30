# Module 4 — Data Integrity, Constraints & Edge Triggers

## Task 1 — Prove the constraints work

**What I did**

I created SQLite tables using `STRICT` mode and tested the constraints by inserting both valid and invalid data.

The tests covered:
- Domain constraints using `CHECK`.
- Data types using `STRICT`.
- Referential integrity using foreign keys.
- Entity integrity using a unique constraint.
- A generated `energy_j` column.

I checked that invalid values were rejected and that the generated column calculated the expected value for a valid reading.

**Evidence:**
- [Integrity notes and SQL results](integrity-notes.md)
- [Integrity database setup and tests](integrity.db)
- [Unconstrained table results](pictures/01-unconstrained-table-results.png.png)
- [Generated energy results](pictures/02-studio-lab-generated-energy-results.png.png)

<a id="task-2"></a>
## Task 2 — Idempotent edge ingestion with UPSERT

**What I did**

I created a unique index on `(sensor_id, ts)` so that repeated readings could be identified by their natural key.

I used an `UPSERT` statement to update an existing reading instead of inserting a duplicate. I then implemented a Python ingestion script using `executemany` and ran it twice on the same CSV file.

The final row count remained at two readings, demonstrating that replaying the same input did not create duplicate records.

**Evidence:**
- [Python ingestion script](ingest.py)
- [Input readings CSV](readings.csv)
- [UPSERT and verification notes](integrity-notes.md)
- [UPSERT verification](pictures/03-studio-lab-upsert-verification.png.png)
- [SELECT verification](pictures/04-studio-lab-upsert-select-verification.png.png)
- [Double-run row-count proof](pictures/05-studio-lab-double-run-row-count.png.png)

<a id="task-3"></a>
## Task 3 — Triggers for alarms and audit

**What I did**

I created two SQLite triggers:

1. `trg_vib_alarm` creates an alarm when a vibration reading exceeds 2.0 mm/s.
2. `trg_reading_audit` records the old and new values whenever a reading's value is updated.

I inserted a vibration reading with a value of 2.7 mm/s and verified that an alarm record was created. I then changed the reading to 1.4 and verified that the audit trigger recorded the change.

I also measured the cost of inserting 10,000 readings with and without the alarm trigger.

| Measurement | Result |
|---|---:|
| With alarm trigger | 0.086328 seconds |
| Without alarm trigger | 0.048740 seconds |
| Difference | 0.037589 seconds |

The trigger increased the insertion time in this test, but it automatically created alarm records when the threshold was exceeded.

**Evidence:**
- [Trigger definitions](pictures/Task3_01_Trigger_Definitions.png.png)
- [Alarm table](pictures/Task3_02_Alarm_Table.png.png)
- [Audit table](pictures/Task3_03_Audit_Table.png.png)
- [Trigger benchmark](pictures/Task3_04_Trigger_Benchmark.png.png)
- [Benchmark script](trigger-timing/benchmark_triggers.py)
- [Trigger notes](integrity-notes.md)

<a id="task-4"></a>
## Task 4 — Access control without a server

**What I did**

I created a `machine_health` view to expose a limited set of machine-health information.

I then demonstrated read-only access using a SQLite connection opened with `mode=ro`. A `SELECT` query succeeded, while a `DELETE` statement failed with the error `attempt to write a readonly database`.

For the file-level permission demonstration, I used Windows access-control permissions (ACLs) instead of Unix `chmod` because I was working in Windows PowerShell. I applied read-only permissions to the database file, checked the permissions, and then restored the original permissions.

**Comparison with PostgreSQL**

PostgreSQL manages access through the database server using users, roles and privileges such as `GRANT` and `REVOKE`. SQLite has no built-in `GRANT` system, so access can be controlled through operating-system file permissions and read-only connections. This is acceptable for a small local database, but not for a multi-tenant web application because users who can access the same database file may be able to bypass application-level restrictions or access other users' data.

**Evidence:**
- [Machine health view](pictures/Task4_01_Machine_Health_View.png.png)
- [Read-only permissions](pictures/Task4_02_Read_Only_Permissions.png.png)
- [Read-only tests](pictures/Task4_03_Read_Only_Tests.png.png)
- [Restored permissions](pictures/Task4_04_Restored_Permissions.png.png)
- [Access-control explanation](integrity-notes.md)

<a id="task-5"></a>
## Task 5 — Stretcher: Break your own alarm

**What I did**

I tested the optional stretcher by changing the alarm trigger from `AFTER INSERT` to `BEFORE INSERT` in a separate test database copy.

The new trigger still created an alarm when a vibration reading exceeded 2.0 mm/s, and the reading was inserted successfully.

I kept the original database unchanged. I concluded that `AFTER INSERT` was the appropriate default because the alarm responds to a reading that has already been inserted.

**Evidence:**
- [BEFORE trigger experiment](Task5_Evidence/edge_task5.db)
- [BEFORE trigger screenshot](pictures/Task5_01_Before_Trigger.png.png)
- [Alarm results](pictures/Task5_02_Alarm_Results.png.png)
- [Stretcher reflection](../Reflections/task5.md)

## Reflection

See [Module 4 Reflection](../Reflections/ref04.md).