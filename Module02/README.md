# Module 2 — Data Contracts & Reading Legacy Schemas (ERD Audits)

## Learning Goals

<a id="lg1"></a>
### LG1 — ER/EER Modelling

Reconstruct an ER/EER model (entities, attributes, keys, relationships, cardinalities) from an undocumented SQL schema.

**Evidence:**
- [ER audit and reconstructed entities](er-audit.md)
- [Study log: ER modelling concepts](study-log.md)
- [One-to-one relationship: Machine and Nameplate](pictures/One-to-one%20(11)%20Machine%20and%20Nameplate.jpg)
- [One-to-many relationship: Machine and Sensor](pictures/One-to-many%20(1N)%20Machine%20and%20Sensor.jpg)
- [Many-to-many relationship: WorkOrder and Part](pictures/Many-to-many%20(MN)%20WorkOrder%20and%20Part.jpg)

<a id="lg2"></a>
### LG2 — Data Integrity

Identify integrity defects — missing foreign keys, orphan rows, redundant data, normalization violations — with queries, not intuition.

**Evidence:**
- [Legacy database audit, SQL queries and results](er-audit.md)
- [Original legacy schema](legacy.sql)
- [Repaired schema](repaired-schema.sql)

<a id="lg3"></a>
### LG3 — Keys and Relationships

Distinguish an entity relationship from an attribute, and a surrogate key from a natural key, and justify the choice.

**Evidence:**
- [Study log: entities, attributes, relationships and keys](study-log.md)
- [ER audit and relationship analysis](er-audit.md)

<a id="lg4"></a>
### LG4 — Code-First Data Contract

Express a schema as a code-first data contract (Pydantic / SQLAlchemy) that an application can enforce.

**Evidence:**
- [Pydantic and SQLAlchemy implementation](contract.py)
- [Generated repaired database schema](repaired-schema.sql)
- [Constraint decisions and explanations](er-audit.md)

<a id="lg5"></a>
### LG5 — Business Requirements

Write the requirements the schema forgot: the business rules nobody encoded.

**Evidence:**
- [Legacy database audit](er-audit.md)

*Further evidence is needed to document the business rules explicitly.*

---

<a id="task-a"></a>
## Task A — Study: From Rows to Meaning

I studied the basic ER modelling concepts, including entities, attributes, relationships, natural keys, surrogate keys and cardinality.

I also explored the differences between one-to-one, one-to-many and many-to-many relationships.

**Evidence:**
- [Study log](study-log.md)
- [ER examples](er-examples.md)

## Task B — From Words to Sketch

I explored the three main relationship types through practical examples:

1. One-to-one: one machine has one nameplate.
2. One-to-many: one machine can have many sensors.
3. Many-to-many: work orders can use several parts, and parts can be used in several work orders.

**Evidence:**
- [One-to-one diagram](pictures/One-to-one%20(11)%20Machine%20and%20Nameplate.jpg)
- [One-to-many diagram](pictures/One-to-many%20(1N)%20Machine%20and%20Sensor.jpg)
- [Many-to-many diagram](pictures/Many-to-many%20(MN)%20WorkOrder%20and%20Part.jpg)
- [ER examples](er-examples.md)

## Task C — Explain and Share with Another Pod

*Pod discussion and agreed-learning evidence still needs to be added to the study log.*

**Evidence:** [Study log](study-log.md)

---

<a id="task-1"></a>
## Task 1 — Reconstruct the ER Model

I inspected the legacy maintenance database and identified the main entities:

- Machine
- Part
- MaintenanceJob
- Technician

I identified their attributes and examined the intended relationships:

- Machine to MaintenanceJob: one-to-many.
- Technician to MaintenanceJob: one-to-many.
- MaintenanceJob to Part: many-to-many.

I used SQL queries to examine the number of maintenance jobs associated with each machine and technician. The results also revealed that maintenance job 3 refers to `cnc-05`, which does not exist in the machine table.

**Evidence:** [ER audit](er-audit.md)

## Task 2 — Find the Integrity Defects with Queries

I used SQL queries to investigate five integrity defects in the legacy database.

| Defect | Finding |
|---|---|
| Orphan maintenance jobs | Job 3 refers to a machine that does not exist. |
| Duplicate natural keys | Part number `P-1003` appears twice. |
| Incorrect data type | `unit_price` is stored as TEXT instead of a numeric type. |
| Invalid installation date | `RANDOM-NAME` has `unknown` instead of a valid date. |
| Many-to-many list problem | Job 1 contains two part numbers in one column and disappears in a direct join. |

These problems can cause unreliable maintenance records, incorrect inventory reports, inaccurate price comparisons and incomplete relationships between jobs and parts.

**Evidence:** [SQL queries, results, interpretations and repair ideas](er-audit.md)

## Task 3 — Write the Data Contract in Code

I created a code-first data contract using Pydantic and SQLAlchemy.

The Pydantic models validate application data, including machine IDs, serial numbers and dates.

The SQLAlchemy schema enforces database constraints, including:

- Primary keys for machines, parts and maintenance jobs.
- A unique constraint on machine serial numbers.
- Foreign keys connecting maintenance jobs to machines.
- A composite primary key and foreign keys in the `job_part` junction table.
- A numeric data type for unit prices.
- Required fields using `nullable=False`.

The `job_part` junction table resolves the many-to-many relationship and avoids storing multiple part numbers in one column.

I also generated the corrected DDL from the Python contract.

**Evidence:**
- [contract.py](contract.py)
- [Generated repaired schema](repaired-schema.sql)
- [Constraint decisions](er-audit.md)

---

## Additional Exploration — Stretcher Tasks

### Task 4 — Model Inheritance

**Evidence:** [Inheritance exploration](inheritance.md)

### Task 5 — Mermaid ER Diagrams

**Evidence:** [Mermaid ER diagram lab](mermaid-lab.md)

---

## Reflection

My personal reflection on the module is available here:

[Reflection 2](../Reflections/ref02.md)

---

## Main Learning Outcome

Module 2 helped me understand how to reconstruct a database model from an existing schema, identify integrity problems using SQL queries and improve the design through a code-first data contract.

I learned that a database should not rely only on the application to maintain correct data. Primary keys, foreign keys, unique constraints, appropriate data types and junction tables are important for maintaining data integrity.