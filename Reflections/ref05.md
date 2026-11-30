## Reflection 5
## Take-away
I learned how normalization reduces data duplication and prevents anomalies, while denormalization can simplify reporting queries. I also compared their performance, update costs and storage requirements.

## What was good?
Building the 200,000-row dataset and comparing the normalized and denormalized designs helped me understand the practical differences.

## What was difficult?
Understanding functional dependencies, identifying anomalies and interpreting SQLite query plans were challenging.

## Exploration and show stoppers
I tested DuckDB with the same dataset. It returned 350 rows in 12.28 ms, showing the potential performance benefits of a columnar database.

## Interaction with peers and instructors
I reviewed the lecturer's instructions and worked through the exchange questions individually.

## How did you verify AI suggestions?
I checked SQL commands by executing them and verifying the resulting tables, row counts, query plans and timings.

## Help and extra work
I used SQLite, Python and DuckDB to complete the practical exercises and document the results.