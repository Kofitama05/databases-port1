# Reflection 6a
### Take-away

This module helped me understand the difference between a database used for everyday operations and one designed for analysing large amounts of data. Before this module, I mainly worked with SQLite, but I now understand why DuckDB and Parquet are useful when working with large datasets. The most interesting part was seeing how much faster DuckDB could process analytical queries compared with SQLite.

### What was good?

I enjoyed working with the 2-million-row dataset because it allowed me to see the performance differences for myself rather than just reading about them. DuckDB was approximately 112.8 times faster for the dashboard query and 34.1 times faster for the monthly report. I also liked converting the data into Parquet and checking that the row count and total values matched the SQLite database.

### What was difficult?

Understanding the execution plan was initially challenging because there were different operators and technical terms to interpret. I had to understand what `TABLE_SCAN`, `HASH_GROUP_BY` and column projection meant. Another interesting challenge was comparing individual inserts and lookups. I expected DuckDB to be faster because of the earlier results, but SQLite performed much better for these operations.

### Exploration and show stoppers

I explored Parquet compression using Zstandard. The original Parquet file was 2.39 MB, while the compressed version was only 1.41 MB, saving approximately 41% of storage. I also learned that DuckDB is not necessarily the right choice for every database task. It performs very well for analytical queries, but SQLite is more suitable for frequent individual inserts and lookups.

### Interaction with peers and instructors

I followed the lecturer's instructions and worked through the practical tasks individually. I also considered the discussion questions about keeping analytical data up to date and what could happen if a scheduled refresh failed. These questions helped me think beyond query performance and consider how a database solution would work in a real environment.

### How did you verify AI suggestions?

I did not rely only on explanations or suggested SQL commands. I ran the Python scripts and checked the actual results. I verified the 2-million-row count, compared the total part prices between SQLite and Parquet, checked the query timings and inspected DuckDB's execution plan. I also checked that the compressed Parquet file still contained all 2 million rows.

### Help and extra work

I used Python, SQLite and DuckDB to complete the practical exercises. I also created scripts to automate the data preparation, Parquet conversion, benchmarking, execution-plan inspection and compression. The module improved my confidence in working with different database tools and helped me understand how to choose a suitable database depending on the workload.