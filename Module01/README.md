# Module 1 — Introduction & Local-First Databases

This module introduces the HSBI Databases course, the portfolio-based learning approach and the local-first database concept. The practical work covers setting up a reproducible Python and SQLite environment, learning the SQLite command-line shell, practising SQL through SQL Island, loading machine telemetry into SQLite and verifying an LLM-generated SQL query.

## Learning Goals

<a id="lg1"></a>
### LG1 — How the class works

Explain how this class works — the CBL/PBL philosophy, the portfolio-based project work assessment, and the "moving bar" of a first-time course.

**Evidence:**
- [Module 1 reflection](../Reflections/ref01.md)
- [Portfolio README](../README.md)

<a id="lg2"></a>
### LG2 — GitHub portfolio

Set up your personal GitHub portfolio from the course template, with a clean first commit and a `.gitignore` that keeps databases and secrets out of Git.

**Evidence:**
- [Portfolio README](../README.md)
- [Git ignore configuration](../.gitignore)

<a id="lg3"></a>
### LG3 — Reproducible toolchain

Set up the entire toolchain reproducibly with `uv` — one fixed Python plus SQLite, DuckDB, Datasette, and more — on Windows, macOS, or Linux, and verify it.

**Evidence:**
- [Python project configuration](../pyproject.toml)
- [Pinned Python version](../.python-version)
- [Toolchain verification script](../uv-check.py)

<a id="lg4"></a>
### LG4 — Embedded vs. client/server databases

Explain — with a measurement, not a slide — the difference between an embedded database and a client/server database, and why most local apps should not run a server.

**Evidence:**
- [Database comparison](pictures/database.png)
- [Telemetry database check](pictures/telemetry-database-check.png.png)

<a id="lg5"></a>
### LG5 — Load and query real data

Load real rows into SQLite and query them from Python using bound parameters.

**Evidence:**
- [Readings per machine](pictures/readings-per-machine.png.png)
- [Peak vibration per machine](pictures/peak-vibration.png.png)
- [Peak vibration timing](pictures/peak-vibration-timing.png.png)
- [Vibration threshold results](pictures/vibration-threshold.png.png)
- [Vibration threshold timing](pictures/vibration-threshold-timing.png.png)

<a id="lg6"></a>
### LG6 — LLM-generated SQL verification

Take a first LLM-generated query, run it, and begin the habit that defines this course: verify before you trust.

**Evidence:**
- [LLM verification notes](llm-verification.md)
- [All-day comparison](pictures/llm-all-day-comparison.png.png)
- [Overnight average results](pictures/llm-overnight-average.png.png)
- [Overnight count verification](pictures/llm-overnight-count-check.png.png)

---

<a id="task-1"></a>
## Task 1 — Form your pod and create your portfolio

**Proves:** [LG1](#lg1) · [LG2](#lg2)

**What I did**

I set up my personal HSBI Databases portfolio using the course project structure. I created the `Module01` folder to organise my work and began documenting the practical exercises and learning evidence.

The portfolio provides a central place to store my SQL exercises, Python scripts, database work, screenshots and module reflections.

I also worked with the repository's `.gitignore` configuration so that local databases and environment files do not become part of the Git repository.

**Evidence:**
- [Portfolio README](../README.md)
- [Git ignore configuration](../.gitignore)
- [Module 1 reflection](../Reflections/ref01.md)

<a id="task-2"></a>
## Task 2 — Git and Markdown proficiency

**Proves:** [LG2](#lg2)

**What I did**

I used Markdown to organise my learning notes and document the work completed in Module 1.

I created separate files for the SQL Island learning notes, LLM verification notes and SQLite shell session. This makes the portfolio easier to navigate and allows the practical work to be reviewed independently.

The module README also connects the learning goals to the relevant tasks and evidence.

**Evidence:**
- [Module 1 README](README.md)
- [SQL Island learning notes](sql-island.md)
- [LLM verification notes](llm-verification.md)
- [SQLite shell session](shell-tour.txt)
- [SQLite SQL dump](tour.sql)

<a id="task-3"></a>
## Task 3 — Install the whole toolchain with `uv`

**Proves:** [LG3](#lg3)

**What I did**

I installed and configured `uv` as the Python environment and package manager for the database course.

I created the project environment, installed Python 3.14 and added the required database libraries and tools, including DuckDB, Datasette, SQLite utilities, Pydantic and SQLAlchemy.

I also installed the SQLite command-line shell and tested the environment to check that the required tools and libraries were available.

The Python environment was verified using the `uv-check.py` script.

**Evidence:**
- [Python project configuration](../pyproject.toml)
- [Pinned Python version](../.python-version)
- [Toolchain verification script](../uv-check.py)

<a id="task-4"></a>
## Task 4 — Meet the `sqlite3` shell

**Proves:** [LG4](#lg4)

**What I did**

I explored the SQLite command-line shell and learned the difference between SQL statements and SQLite dot-commands.

I used commands such as:

- `.help` to display available shell commands.
- `.tables` to list database tables.
- `.schema` to inspect a table's structure.
- `.mode column` and `.headers on` to make query results easier to read.
- `.timer on` to measure query execution time.
- `.dump` to export the database structure and data as SQL.

I created a `reading` table, inserted sample machine readings and queried the maximum vibration value for each machine.

This helped me understand how to create, inspect and query a SQLite database directly from the terminal.

**Evidence:**
- [SQLite shell help](pictures/sqlite-shell-help.png.png)
- [SQLite table creation](pictures/sqlite-shell-table-creation.png.png)
- [SQLite table setup](pictures/sqlite-shell-table-setup.png.png)
- [Captured shell session](shell-tour.txt)
- [SQL database dump](tour.sql)

<a id="task-5"></a>
## Task 5 — Play SQL Island

**Proves:** [LG5](#lg5)

**What I did**

I completed SQL Island exercises to practise the fundamentals of SQL through a browser-based game.

I learned how to retrieve information from database tables and filter records according to specific conditions.

The exercises involved:

- `SELECT` to retrieve information.
- `WHERE` to filter records.
- `AND` to combine conditions.
- `LIKE` to search for text patterns.
- `INSERT` to add a new record.
- `UPDATE` to change existing data.
- `IS NULL` to identify records without an assigned value.

One thing I noticed was that searching for `butcher` and `Butcher` could produce different results because the game treated the values as case-sensitive.

I also documented the meaning of tables, rows, columns and queries in my learning notes.

**Evidence:**
- [SQL Island learning notes](sql-island.md)
- [SQL Island completion certificate](pictures/sql_island_certificate.png)

<a id="task-6"></a>
## Task 6 — Load real telemetry and query it from Python

**Proves:** [LG4](#lg4) · [LG5](#lg5)

**What I did**

I worked with machine telemetry data representing readings from CNC machines.

I created a Python script to generate telemetry data and save it as a CSV file. I then used another Python script to load the CSV data into a SQLite database.

The database contains readings with the following fields:

- `ts` — timestamp of the reading.
- `machine` — machine identifier.
- `temp_c` — temperature.
- `vib_rms` — vibration measurement.
- `spindle_load` — spindle load.

After loading the data, I used SQL queries to investigate the machine readings.

The queries answered three practical questions:

1. How many readings were recorded for each machine?
2. What was the peak vibration for each machine?
3. How many readings exceeded the 2.0 mm/s vibration threshold?

I also inspected the database file and its record count to understand how a local SQLite database can store and process telemetry without requiring a separate database server.

**Evidence:**
- [Telemetry generator](generate_telemetry.py)
- [Python telemetry loader](load_telemetry.py)
- [Generated telemetry CSV](telemetry.csv)
- [Telemetry database check](pictures/telemetry-database-check.png.png)
- [Readings per machine](pictures/readings-per-machine.png.png)
- [Peak vibration per machine](pictures/peak-vibration.png.png)
- [Peak vibration timing](pictures/peak-vibration-timing.png.png)
- [Vibration threshold results](pictures/vibration-threshold.png.png)
- [Vibration threshold timing](pictures/vibration-threshold-timing.png.png)

<a id="task-7"></a>
## Task 7 — The first LLM-assisted SQL profiling task

**Proves:** [LG6](#lg6)

**What I did**

I asked an LLM to generate a SQL query that calculates the average spindle load for each machine using readings taken after 18:00.

The generated query used `AVG()`, `WHERE`, `GROUP BY` and `ORDER BY` to calculate and sort the average spindle load for each machine.

I then ran the query in SQLite and checked the results rather than assuming that the generated SQL was correct.

I also used `EXPLAIN QUERY PLAN` to inspect how SQLite executed the query. The plan showed a scan of the `readings` table and temporary B-trees for grouping and sorting.

To verify the result, I compared the overnight query with a query using all readings. This helped me understand why checking the time filter is important.

The exercise taught me that an LLM can help generate SQL, but its output must still be executed, checked and verified.

**Evidence:**
- [LLM prompt, generated SQL and verification notes](llm-verification.md)
- [All-day comparison](pictures/llm-all-day-comparison.png.png)
- [Overnight average results](pictures/llm-overnight-average.png.png)
- [Overnight count verification](pictures/llm-overnight-count-check.png.png)

---

## Reflection

See [Module 1 Reflection](../Reflections/ref01.md) for my learning reflection, challenges, practical results and lessons from this module.
