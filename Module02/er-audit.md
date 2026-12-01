# Module 2 — ER Audit: Reconstructing Legacy Schemas and Data Contracts

## Introduction

The purpose of this audit was to investigate an undocumented legacy maintenance database, reconstruct its Entity Relationship (ER) model, identify data integrity problems using SQL queries and develop a better database design using Pydantic and SQLAlchemy.

The audit also helped identify business rules that the original database did not properly represent or enforce.

---

# Task 1: Reconstruct the ER Model

## 1. Identify the Entities and Attributes

After inspecting the legacy database schema, I identified the following entities and their attributes.

### 1.1 Machine

- `machine_name`
- `serial_no`
- `site`
- `installed`

### 1.2 Part

- `part_no`
- `description`
- `unit_price`

### 1.3 MaintenanceJob

- `job_id`
- `machine_name`
- `technician`
- `done_on`
- `parts_used`

### 1.4 Technician

No separate technician table exists in the legacy database. Technician names are currently stored directly in the `maint_job` table.

However, Technician is a conceptual entity in the reconstructed ER model because technicians perform maintenance jobs and can be associated with multiple jobs.

## 2. Identify the Relationships and Cardinalities

I identified three main relationships.

### 2.1 Machine – MaintenanceJob (One-to-Many)

- One machine can have many maintenance jobs.
- Each maintenance job belongs to one machine.

**Cardinality:** 1:N

### 2.2 Technician – MaintenanceJob (One-to-Many)

- One technician can perform many maintenance jobs.
- Each maintenance job currently records one technician.

**Cardinality:** 1:N

### 2.3 MaintenanceJob – Part (Many-to-Many)

- One maintenance job can use many parts.
- One part can be used in many maintenance jobs.
- This relationship requires a junction table, for example `job_part`.

**Cardinality:** M:N

## 3. Verify Cardinalities with SQL

### 3.1 Machine → MaintenanceJob

**SQL query:**

```sql
SELECT machine_name, COUNT(*) AS job_count
FROM maint_job
GROUP BY machine_name;
```

**Query results:**

| machine_name | job_count |
|---|---:|
| cnc-01 | 2 |
| cnc-02 | 1 |
| cnc-05 | 1 |

**Interpretation**

The results show that one machine can have multiple maintenance jobs.

The record for `cnc-05` also reveals a referential integrity problem because this machine does not exist in the machine table.

### 3.2 Technician → MaintenanceJob

**SQL query:**

```sql
SELECT technician, COUNT(*) AS job_count
FROM maint_job
GROUP BY technician;
```

**Query results:**

| technician | job_count |
|---|---:|
| Beier | 2 |
| Klaas | 1 |
| Werther | 1 |

**Interpretation**

The results support the intended one-to-many relationship: one technician can perform multiple maintenance jobs, while each maintenance job currently records one technician.

## 4. Hidden Many-to-Many Relationship in the Legacy Schema

The legacy schema hides a many-to-many relationship between MaintenanceJob and Part.

**Evidence:**

Job 1 stores `P-1001,P-1002` in a single `parts_used` field.

This demonstrates that:
- One maintenance job can use multiple parts.
- The same part can also be used in different maintenance jobs.
- Storing several part numbers in one column makes it difficult to query and join the data correctly.

**Proposed solution:**

Create a junction table called `job_part`, with each job-part combination stored in a separate row.

---

# Task 2: Identify Integrity Defects Using SQL Queries

I used SQL queries to investigate five integrity defects in the legacy database.

## Defect 1: Orphan Maintenance Jobs

An orphan record is a record that refers to another record that does not exist.

### SQL query

```sql
SELECT m.job_id, m.machine_name
FROM maint_job m
LEFT JOIN machine x
    ON m.machine_name = x.machine_name
WHERE x.machine_name IS NULL;
```

### Query results

| job_id | machine_name |
|---:|---|
| 3 | cnc-05 |

### Understanding the results

- Maintenance job 3 refers to machine `cnc-05`.
- There is no machine named `cnc-05` in the machine table.
- Therefore, maintenance job 3 is an orphan record.

### Production impact

An orphan maintenance job cannot be reliably attributed to a machine or its site. This can result in incomplete maintenance histories and inaccurate maintenance reports.

### Repair idea

The improved database design should:

1. Introduce `machine_id` as the primary key in the machine table.
2. Store `machine_id` in the maintenance job table.
3. Define it as a foreign key referencing the machine table.
4. Correct the existing `cnc-05` reference or add the missing machine, based on the actual records.

---

## Defect 2: Duplicate Natural Keys in the Part Table

A natural key is an existing attribute that can uniquely identify a record.

In this database, `part_no` is intended to identify each part uniquely.

### SQL query

```sql
SELECT part_no, COUNT(*) AS copies
FROM part
GROUP BY part_no
HAVING COUNT(*) > 1;
```

### Query results

| part_no | copies |
|---|---:|
| P-1003 | 2 |

### Understanding the results

Part number `P-1003` appears twice in the part table.

This means the database does not currently guarantee that each part number identifies only one record.

### Production impact

Duplicate part numbers can cause:
- Incorrect stock counts.
- Duplicate purchasing records.
- Unreliable inventory reports.
- Confusion when identifying and referencing parts.

### Repair idea

1. Investigate why `P-1003` appears twice.
2. Confirm whether both rows represent the same physical part.
3. Check whether other records reference either row.
4. Remove or merge duplicate records only after checking their references.
5. Make `part_no` a primary key or add a `UNIQUE` constraint to prevent future duplicates.

---

## Defect 3: Unit Price Stored as TEXT

The `unit_price` column stores prices as TEXT instead of a numeric data type.

### SQL query

```sql
SELECT part_no, unit_price
FROM part
WHERE unit_price < '15';
```

### Query results

| part_no | unit_price |
|---|---|
| P-1001 | 12.50 |

### Understanding the results

The price is stored as text rather than a numeric value.

This can cause problems when performing numerical comparisons, sorting, calculations and price-related queries.

### Production impact

Text-based price comparisons can select the wrong parts and lead to incorrect invoices, discounts and purchasing decisions.

### Repair idea

Change `unit_price` to a numeric type, such as `NUMERIC(9, 2)`.

For this exercise, `REAL` can also be used, but storing money as integer cents is another option that avoids floating-point rounding issues.

---

## Defect 4: Installation Dates That Are Not Valid Dates

The `installed` column contains values that do not follow the expected date format.

### SQL query

```sql
SELECT machine_name, installed
FROM machine
WHERE installed NOT GLOB
    '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]';
```

### Query results

| machine_name | installed |
|---|---|
| RANDOM-NAME | unknown |

### Understanding the results

The machine `RANDOM-NAME` has `unknown` in its `installed` column instead of a date in the expected `YYYY-MM-DD` format.

For example, a date could be stored as:

`2021-07-02`

The query checks the date's text format; it does not prove that every matching date is a valid calendar date.

### Production impact

Invalid installation dates can cause:
- Incorrect maintenance schedules.
- Incorrect warranty calculations.
- Inaccurate machine-age reports.
- Problems when sorting or filtering dates.

### Repair idea

1. Find the actual installation date for `RANDOM-NAME`.
2. Replace `unknown` with the verified date.
3. Store dates consistently.
4. Add application-level date validation to prevent invalid dates from being accepted.

---

## Defect 5: Many-to-Many List Fails to Join Correctly

The `parts_used` column stores multiple part numbers in one field.

This violates First Normal Form (1NF), because each field should contain one atomic value.

### SQL query

```sql
SELECT j.job_id, p.description
FROM maint_job j
JOIN part p
    ON p.part_no = j.parts_used;
```

### Query results

| job_id | description |
|---:|---|
| 2 | Coolant filter |
| 2 | Coolant filter |
| 3 | Ball bearing 6203 |

### Understanding the results

- Job 1 is missing because its `parts_used` value contains two part numbers separated by a comma.
- Job 2 appears twice because `P-1003` is duplicated in the part table.
- Job 3 appears with its matching part.

The direct equality join cannot correctly match a comma-separated list against individual part numbers.

### Production impact

The database cannot reliably show which parts were used for each maintenance job. This can lead to incomplete maintenance records, incorrect part usage reports and inventory problems.

### Repair idea

Create a junction table called `job_part`.

Each row should represent one maintenance job and one part.

The junction table should contain:
- `job_id` as a foreign key.
- `part_no` as a foreign key.
- A composite primary key consisting of `job_id` and `part_no`.

This correctly represents the many-to-many relationship.

---

# Task 3: Write the Data Contract in Code

I developed a code-first data contract using Pydantic and SQLAlchemy to improve data validation and database integrity.

The purpose was to define rules that incoming application data and the database must follow.

## 1. Constraints Enforced by the Application (Pydantic)

The Pydantic models enforce the following validation rules:

| Field | Validation rule |
|---|---|
| `machine_id` | Must be at least 1 using `Field(ge=1)`. |
| `serial_no` | Must contain at least 3 characters using `Field(min_length=3)`. |
| `serial_no` | Must start with `SN-`, using a `field_validator`. |
| `installed` | Must be a valid date using the `date` type. |
| `done_on` | Must be a valid date using the `date` type. |

### Why is this important?

These checks validate incoming application data before it is accepted or passed to the database.

They also provide clear validation errors to the application when invalid data is submitted.

## 2. Constraints Enforced by the Database (SQLAlchemy)

The SQLAlchemy schema defines database-level constraints.

| Constraint | Purpose |
|---|---|
| Primary keys | Uniquely identify machines, parts and maintenance jobs. |
| Unique constraint on `serial_no` | Prevents duplicate machine serial numbers. |
| Foreign keys | Ensure maintenance jobs reference existing machines. |
| Composite primary key in `job_part` | Prevents duplicate job-part combinations. |
| Foreign keys in `job_part` | Ensure job-part records reference existing jobs and parts. |
| `NUMERIC(9, 2)` for `unit_price` | Stores prices using a numeric data type rather than TEXT. |
| `nullable=False` | Ensures required fields cannot contain NULL values. |

### Why is this important?

Database constraints protect data integrity even when records are inserted or changed by different applications.

The application should validate data before it reaches the database, while the database should also enforce its own rules.

## 3. Generated Repaired Database Schema

I generated the corrected database schema from the Python data contract.

The improved design addresses the problems identified during the legacy database audit by introducing primary keys, foreign keys, unique constraints, appropriate data types and a junction table for the many-to-many relationship.

**Evidence:**
- `contract.py`
- `repaired-schema.sql`

---

# LG5: Business Requirements and Missing Rules

## 1. Introduction

During the legacy database audit, I identified several business rules that were not properly represented or enforced by the original schema.

A business rule describes a condition that the database must respect to support the organisation's operations and maintain reliable information.

The following rules are derived from the problems discovered during the audit. They represent my proposed interpretation of the requirements, rather than a list of rules explicitly supplied by the lecturer.

## Rule 1: Every Maintenance Job Must Belong to an Existing Machine

**Business requirement:**

Every maintenance job must reference a machine that exists in the machine table.

**Evidence from the audit:**

Maintenance job 3 refers to `cnc-05`, which does not exist in the machine table.

**Why is this important?**

A maintenance job must be associated with the correct machine so that its maintenance history, location and related reports remain reliable.

**Possible enforcement:**

A foreign key from `maint_job.machine_id` to `machine.machine_id`.

## Rule 2: Every Part Number Must Identify One Unique Part

**Business requirement:**

Each part number must identify one specific part record.

**Evidence from the audit:**

Part number `P-1003` appears twice in the part table.

**Why is this important?**

Unique part numbers prevent confusion when identifying parts, calculating stock levels and recording purchasing information.

**Possible enforcement:**

A PRIMARY KEY or UNIQUE constraint on `part_no`.

## Rule 3: Parts Used in Maintenance Jobs Must Be Recorded Separately

**Business requirement:**

A maintenance job can use several parts, but each part reference must be stored as a separate record.

**Evidence from the audit:**

Job 1 stores `P-1001,P-1002` in one `parts_used` field.

**Why is this important?**

Storing multiple part numbers in one field makes it difficult to search, join and report part usage correctly.

**Possible enforcement:**

A junction table such as `job_part`, with one row for each job-part combination.

## Rule 4: Machine Installation Dates Must Be Valid

**Business requirement:**

A machine's installation date must be a valid date rather than an arbitrary text value.

**Evidence from the audit:**

The machine `RANDOM-NAME` contains `unknown` in the `installed` column.

**Why is this important?**

Reliable installation dates are needed for machine-age calculations, maintenance planning and warranty-related information.

**Possible enforcement:**

Application-level date validation and appropriate database constraints.

## Rule 5: Part Prices Must Be Valid Numerical Values

**Business requirement:**

Each part must have a valid, non-negative unit price.

**Evidence from the audit:**

The `unit_price` column is stored as TEXT instead of a numeric data type.

**Why is this important?**

Correct numerical prices are necessary for reliable calculations, purchasing records and price comparisons.

**Possible enforcement:**

A numeric database column, an appropriate CHECK constraint to prevent negative prices, and application-level validation.

## 6. LG5 Conclusion

The audit showed me that identifying database defects is not enough. A database must also represent and enforce the business rules governing its data.

Primary keys, foreign keys, unique constraints, appropriate data types, validation and junction tables help prevent invalid or inconsistent maintenance records.

This exercise helped me understand the relationship between business requirements, data modelling and database integrity.

---

# Overall Audit Conclusion

The legacy database contained several design and data integrity problems, including missing primary keys, missing foreign keys, duplicate part numbers, incorrect data types, invalid dates and a many-to-many relationship stored as a comma-separated list.

Through SQL queries, I was able to identify these problems and understand their potential impact on maintenance records, inventory information and reporting.

I reconstructed the intended ER model and developed a code-first data contract using Pydantic and SQLAlchemy to improve the database design.

The audit also helped me understand that database design should reflect business requirements, not simply store information. Constraints and validation rules are important because they help ensure that the stored data remains accurate, consistent and reliable.