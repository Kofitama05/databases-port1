# Module 2 — Data Contracts and Legacy Schemas

This module explored how to understand and improve an existing database schema. I examined a legacy maintenance database, reconstructed its entities and relationships, identified data-integrity problems, and developed a data contract using Pydantic and SQLAlchemy.

The main objective was to understand how database structures represent real-world information, identify weaknesses in an existing schema, and define rules that help keep data accurate and consistent.

## Learning Goals

### LG1 — `reconstruct-erd`

Reconstruct an ER model by identifying entities, attributes, keys, relationships and cardinalities.

**Evidence:** [Task 1 — Reconstruct the ER Model](#task-1--reconstruct-the-er-model), [ER Audit](er-audit.md), [ER Examples](er-examples.md)

### LG2 — `integrity-defects`

Identify data-integrity defects in a legacy database using SQL queries and explain their possible production impact.

**Evidence:** [Task 2 — Audit the Legacy Database](#task-2--audit-the-legacy-database), [Legacy SQL](legacy.sql), [ER Audit](er-audit.md)

### LG3 — `keys-and-relationships`

Distinguish between entities, attributes and relationships, and understand the difference between natural keys and surrogate keys.

**Evidence:** [Task A — Study and Research](#task-a--study-and-research), [Task B — ER Practice](#task-b--er-practice), [Study Log](study-log.md)

### LG4 — `data-contract`

Express a database schema as a code-first contract using Pydantic and SQLAlchemy.

**Evidence:** [Task 3 — Build the Data Contract](#task-3--build-the-data-contract), [Contract](contract.py), [Repaired Schema](repaired-schema.sql)

### LG5 — `business-rules`

Identify business rules that are missing from the legacy schema and explain how they should be enforced.

**Evidence:** [Task 2 — Audit the Legacy Database](#task-2--audit-the-legacy-database), [Task 3 — Build the Data Contract](#task-3--build-the-data-contract), [ER Audit](er-audit.md)

## Task A — Study and Research

**Proves:** [LG3](#lg3--keys-and-relationships)

**What I did**

I studied the basic concepts needed to understand and reconstruct a database schema.

The topics included:

- Entities, attributes and relationships.
- Entity Relationship Diagrams (ERDs).
- One-to-one (1:1), one-to-many (1:N) and many-to-many (M:N) relationships.
- Natural keys and surrogate keys.
- The importance of database keys and referential integrity.

I used online learning resources to understand the concepts and recorded my research and learning notes in the study log.

**What I learned**

An entity represents something about which information is stored. Attributes describe the entity, while relationships describe how entities are connected.

I also learned that cardinality describes how many records in one entity can be associated with records in another entity.

**Evidence:**

- [Study Log](study-log.md)
- [ER Examples](er-examples.md)
- [Entity vs. Attribute vs. Relationship](pictures/Entity%20vs%20attribute%20vs%20relationship%20MaintenanceJob.jpg)

## Task B — ER Practice

**Proves:** [LG1](#lg1--reconstruct-erd) and [LG3](#lg3--keys-and-relationships)

**What I did**

I created four ER examples to practise identifying entities, attributes and relationships.

The examples covered:

1. One-to-one (1:1): Machine and Nameplate.
2. One-to-many (1:N): Machine and Sensor.
3. Many-to-many (M:N): WorkOrder and Part.
4. Entity vs. Attribute vs. Relationship: MaintenanceJob, Machine and Technician.

These examples helped me understand how relationships are represented in an ER diagram and how the choice of relationship affects database design.

**Results**

- A 1:1 relationship connects one record to one corresponding record.
- A 1:N relationship allows one record to be associated with several records on the other side.
- An M:N relationship allows several records on both sides and normally requires a junction table in a relational database.

**Evidence:**

- [One-to-one — Machine and Nameplate](pictures/One-to-one%20(11)%20Machine%20and%20Nameplate.jpg)
- [One-to-many — Machine and Sensor](pictures/One-to-many%20(1N)%20Machine%20and%20Sensor.jpg)
- [Many-to-many — WorkOrder and Part](pictures/Many-to-many%20(MN)%20WorkOrder%20and%20Part.jpg)
- [Entity vs. Attribute vs. Relationship](pictures/Entity%20vs%20attribute%20vs%20relationship%20MaintenanceJob.jpg)
- [ER Examples](er-examples.md)

## Task C — Pod Discussion

**Proves:** [LG1](#lg1--reconstruct-erd) and [LG3](#lg3--keys-and-relationships)

**What I did**

I discussed my study log and ER examples with the neighbouring pod. We discussed cardinality, entities and inheritance, and compared how different database relationships should be represented.

I explained the problem with storing two part numbers in one `parts_used` field and how this affects the relationship between maintenance jobs and parts.

The discussion also helped me understand why the foreign key belongs on the many side in a one-to-many relationship, using Machine and Sensor as an example.

**What I learned**

The discussion helped me understand how to explain database relationships using practical examples rather than only definitions.

I also identified a question about how to enforce the rule that each machine must belong to exactly one subtype.

**Evidence:**

- [Study Log — Pod Discussion](study-log.md)
- [ER Examples](er-examples.md)

## Task 1 — Reconstruct the ER Model

**Proves:** [LG1](#lg1--reconstruct-erd)

**What I did**

I examined the legacy maintenance database and identified its main entities and attributes.

The entities identified were:

| Entity | Attributes identified |
|---|---|
| Machine | `machine_name`, `serial_no`, `site`, `installed` |
| Part | `part_no`, `description`, `unit_price` |
| MaintenanceJob | `job_id`, `machine_name`, `technician`, `done_on`, `parts_used` |
| Technician | Technician information was stored as names in `maint_job`; there was no separate Technician table |

I then examined how the entities were connected.

**Relationships identified**

1. Machine–MaintenanceJob: 1:N. One machine can have several maintenance jobs, while each job belongs to one machine.
2. Technician–MaintenanceJob: 1:N. One technician can perform several maintenance jobs, while each job is assigned to one technician.
3. MaintenanceJob–Part: M:N. One maintenance job can use several parts, and one part can be used in several maintenance jobs.

The many-to-many relationship was hidden in the legacy schema because multiple part numbers were stored in one `parts_used` field.

**Results**

The database contained the following job counts:

| Machine | Number of jobs |
|---|---:|
| cnc-01 | 2 |
| cnc-02 | 1 |
| cnc-05 | 1 |

The technician counts were:

| Technician | Number of jobs |
|---|---:|
| Beier | 2 |
| Klaas | 1 |
| Werther | 1 |

These counts helped me understand how the records were connected in the existing database.

**Evidence:**

- [ER Audit](er-audit.md)
- [Legacy Database](legacy.db)
- [Legacy SQL](legacy.sql)
- [ER Examples](er-examples.md)

## Task 2 — Audit the Legacy Database

**Proves:** [LG2](#lg2--integrity-defects) and [LG5](#lg5--business-rules)

**What I did**

I used SQL queries to investigate the legacy database and identify data-integrity problems.

I examined the machine, part and maintenance-job records and tested whether the data followed the expected relationships and constraints.

**Defects identified**

1. **Orphan maintenance job:** Job 3 references `cnc-05`, which does not exist in the machine table. This can cause incomplete maintenance histories and unreliable reports.
2. **Duplicate part number:** Part number `P-1003` appears twice. This can cause incorrect inventory records and unreliable purchasing information.
3. **Incorrect data type:** The `unit_price` column is stored as TEXT instead of a numeric data type. This can cause incorrect comparisons and calculations.
4. **Invalid installation date:** An installation date contains an invalid value. This can affect maintenance scheduling and reporting.
5. **Many-to-many relationship stored incorrectly:** Multiple part numbers are stored in one `parts_used` field. This makes it difficult to query and maintain the relationship between maintenance jobs and parts.

**What I learned**

The audit showed that a database can contain records that look usable but still have serious integrity problems.

I also learned that identifying a defect is not enough. It is important to explain its possible impact and propose a suitable correction.

**Evidence:**

- [ER Audit — Defects and SQL Results](er-audit.md)
- [Legacy SQL](legacy.sql)
- [Legacy Database](legacy.db)
- [Repaired Schema](repaired-schema.sql)

## Task 3 — Build the Data Contract

**Proves:** [LG4](#lg4--data-contract) and [LG5](#lg5--business-rules)

**What I did**

I created a code-first data contract using Pydantic and SQLAlchemy.

The purpose was to translate the database rules into application-level validation and database-level constraints.

**Pydantic validation**

I used Pydantic to validate incoming data before it is stored.

The contract included:

- `machine_id` must be at least 1.
- `serial_no` must contain at least three characters.
- `serial_no` must start with `SN-`.
- `installed` and `done_on` must be valid dates.

**SQLAlchemy schema**

I used SQLAlchemy to define the database structure and constraints.

The schema included:

- Primary keys for machines, parts and maintenance jobs.
- A unique constraint for `serial_no`.
- A foreign key connecting maintenance jobs to existing machines.
- A `job_part` junction table to represent the many-to-many relationship.
- A composite primary key for the junction table.
- `NUMERIC(9,2)` for `unit_price` instead of TEXT.
- `nullable=False` for required fields.

**What I learned**

Pydantic and SQLAlchemy serve different purposes.

Pydantic validates incoming application data, while SQLAlchemy defines the database structure and its constraints. Database constraints are important because they protect data even when it is inserted or changed by another application.

**Evidence:**

- [Contract](contract.py)
- [Repaired Schema](repaired-schema.sql)
- [ER Audit — Data Contract](er-audit.md)

## Task 4 — Inheritance Exploration

**Proves:** [LG1](#lg1--reconstruct-erd) and [LG5](#lg5--business-rules)

**What I did**

I explored two possible ways of representing machine subtypes in a database.

**Alternative A — Single-table inheritance**

All machine records are stored in one table, with a discriminator column such as `machine_type` identifying the type of machine.

**Alternative B — Joined-table inheritance**

Common machine information is stored in a parent table, while subtype-specific information is stored in separate child tables.

**What I learned**

Both approaches have advantages and limitations.

Single-table inheritance keeps the structure simpler but can contain columns that are not relevant to every machine type.

Joined-table inheritance separates common and subtype-specific attributes, but additional constraints are needed to ensure that each machine belongs to exactly one subtype.

**Evidence:**

- [Inheritance Exploration](inheritance.md)

## Reflection

[Module 2 Reflection](../Reflections/ref02.md)


