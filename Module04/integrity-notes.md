## Task A: What an unconstrained table accepts

## Table created

CREATE TABLE t(sensor_id INTEGER, metric TEXT, value REAL);

This table was created without primary keys, foreign keys, UNIQUE, NOT NULL or CHECK constraints.

## Test data inserted

INSERT INTO t VALUES
(1,'temp_c',9000),
(1,'temp_c','hot'),
(2,'bogus',-500);

## Observed result
![alt text](<actual query results.png>)

## What I observed

The same sensor ID (1) appeared twice because there was no primary key or UNIQUE constraint.

The value hot was accepted in a column declared as REAL because the table was not STRICT.

The metric bogus was accepted because there was no CHECK constraint restricting the allowed metric names.

The value -500 was accepted because there was no CHECK constraint limiting the value range.

## Main takeaway

This experiment showed me that declaring column types alone does not guarantee valid data in an ordinary SQLite table. Constraints are important because they make the database reject invalid or inconsistent records instead of relying only on the application to check them.

## Constrained table — rejected test rows

The constrained table rejected all three invalid test rows when I inserted them separately.

## Test 1: Value outside the permitted range
Input: INSERT INTO t VALUES (1,'temp_c',9000);
Error: CHECK constraint failed: value BETWEEN -273.15 AND 5000

## Test 2: Incorrect data type

Input: INSERT INTO t VALUES (1,'temp_c','hot');
Error: cannot store TEXT value in REAL column t.value

## Test 3: Invalid metric
Input: INSERT INTO t VALUES (2,'bogus',-500);
Error: CHECK constraint failed: metric IN ('temp_c', 'vib_rms', 'spindle_load')

Observation: The constraints rejected values that did not satisfy the defined data rules. SQLite's STRICT table also rejected text in the REAL column.

## Follow-up 1: What does CHECK do with NULL?

I created a temporary table:
CREATE TABLE check_null_test (value REAL CHECK(value > 0));

I then inserted a NULL value:
INSERT INTO check_null_test VALUES (NULL);

Result: The insert succeeded without an error.

Observation: A CHECK constraint does not reject NULL when its condition evaluates to NULL (unknown). It rejects a row when the condition evaluates to false. A separate NOT NULL constraint is needed to prevent NULL values.

## Follow-up 2: Plausible but wrong values

A value of 30 for temp_c is plausible but could still be incorrect.

The constraints allow it because it is a valid numeric value within the permitted range and temp_c is an allowed metric.

Observation: The constraints check whether a value follows the defined rules, but they cannot confirm whether the sensor measurement is actually correct.

## Task 1: Prove the constraints work

Valid test data

Inserted two sensor records successfully:

INSERT INTO sensor VALUES
(1,'cnc-01','temp_c','degC'),
(2,'cnc-01','vib_rms','mm/s');

Inserted one valid reading successfully:

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00', 41.5, 1);

Rejected test 1 — Domain check

SQL:

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:01', 9000, 1);

Exact error: CHECK constraint failed: value >= -273.15 AND value <= 5000
Observation: The CHECK constraint rejected the impossible temperature value of 9000.

Rejected test 2 — STRICT type enforcement

SQL:

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:02', 'hot', 1);

Exact error: cannot store TEXT value in REAL column reading.value
Observation: STRICT typing rejected text in the REAL column.

Rejected test 3 — Referential integrity

SQL:

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (99,'2026-03-01 08:00:03', 40, 1);

Exact error: FOREIGN KEY constraint failed
Observation: The foreign key rejected a reading that referred to sensor ID 99, because that sensor does not exist.

Rejected test 4 — Entity integrity (UNIQUE)

SQL:

INSERT INTO sensor VALUES (3,'cnc-01','temp_c','degC');

Exact error: UNIQUE constraint failed: sensor.machine_id, sensor.metric
Observation: The UNIQUE constraint prevented a duplicate combination of machine_id and metric.

Generated column — energy_j

SQL:

SELECT reading_id, sensor_id, ts, value, interval_s, energy_j
FROM reading;

Observed result:
![alt text](02-studio-lab-generated-energy-results.png.png)

Observation: SQLite automatically calculated energy_j as value * interval_s. The generated column worked without being supplied manually during insertion.

## Task 2: Idempotent edge ingestion with UPSERT

Unique index
Created a unique index on sensor_id and ts:
CREATE UNIQUE INDEX ux_reading_sensor_ts
ON reading(sensor_id, ts);

UPSERT test
INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00', 41.7, 1)
ON CONFLICT(sensor_id, ts) DO UPDATE SET value = excluded.value;

Observed result
![alt text](03-studio-lab-upsert-verification.png.png)


Observation: The existing row was updated instead of creating a duplicate. The generated energy_j value also updated automatically.

Conclusion: UPSERT supports idempotent ingestion by handling repeated readings with the same sensor ID and timestamp.

## Verification query
SELECT sensor_id, ts, value FROM reading WHERE sensor_id = 1;

Observed result: One row was returned with sensor_id = 1, timestamp 2026-03-01 08:00:00, and value 41.7.

Observation: The UPSERT updated the existing reading instead of creating a second row with the same sensor ID and timestamp.

## Double-run verification
After running ingest.py twice using the same CSV file, I checked the total number of records:

SELECT COUNT(*) AS total_readings FROM reading;

Observed result: 2 readings.

Observation: The row count remained at 2 after both runs. This demonstrates that the UPSERT handled the repeated sensor readings without creating duplicate records.

## Task 3: Triggers for alarms and audit

Trigger cost measurement

I measured the time required to insert 10,000 vibration readings into SQLite using Python 3.14.9.

With the vibration alarm trigger enabled: 0.086328 seconds
Without the vibration alarm trigger: 0.048740 seconds
Measured difference: 0.037589 seconds

The benchmark showed that the alarm trigger increased the insertion time in this test. The trigger checks each inserted reading and creates an alarm record when the vibration value exceeds 2.0 mm/s. This demonstrates that triggers add processing overhead in exchange for automatic database integrity and event handling.


## Task 4: Access control without a server
In PostgreSQL, access control is managed by the database server using users, roles and privileges such as GRANT and REVOKE. This allows different users to receive different permissions on specific tables and views without giving them access to the database files. SQLite has no built-in GRANT system, so access can be controlled through operating-system file permissions and read-only connections. This is acceptable for a small, local database, but not for a multi-tenant web application because users who can access the same database file may be able to bypass application-level restrictions or access data belonging to other users.

## Task 5 — Breaking and testing the alarm trigger
I changed the trg_vib_alarm trigger from AFTER INSERT to BEFORE INSERT while keeping the same condition and alarm insertion action. The trigger still created an alarm when a vibration reading exceeded 2.0 mm/s. The new reading was also inserted successfully, showing that the BEFORE trigger worked in this experiment.

The original AFTER INSERT trigger was the right default because the alarm is a response to a reading that has been inserted. Using AFTER makes the sequence clear: first the reading is stored, then the alarm record is created. This is appropriate for recording an event that has already occurred.

