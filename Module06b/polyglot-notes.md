## Task 1 — The Boundary (local vs. remote)
Three observations
What becomes easier?
A shared PostgreSQL server allows multiple users to connect to the same database without passing database files between computers.

What becomes harder?
A remote database requires server availability, network connectivity, login credentials and additional administration.

What failure does the server introduce?
During the class session, the lecturer connected us to the shared PostgreSQL server through pgweb. Later, the lecturer disconnected the server. pgweb lost its database connection, and we could not log in again. This demonstrated that when a remote database server becomes unavailable, clients lose access to the database. A local SQLite database does not depend on a separate database server or network connection.

Classroom PostgreSQL experience
During the class session, we accessed the shared PostgreSQL database through pgweb. After the lecturer disconnected the server, we could no longer log in. This showed the importance of server availability when using a remote database.

Two-writer experiment

Because the classroom PostgreSQL server was unavailable, I completed the SQLite fallback experiment using two independent connections.

Experiment                                                       Observation
Writer 1 started BEGIN IMMEDIATE                              Write transaction started
Writer 2 attempted an update                                     database is locked
Writer 1 committed                                                  Successful
Final parts_produced value                                              1

Conclusion: SQLite allows multiple connections, but only one writer can hold a write transaction at a time. The second writer could not update the row while the first connection held the write lock.

## Task 2 — The Shape (JSON metadata)
I stored vendor metadata as JSON in SQLite and tested different ways of querying it.
json_extract() retrieved vendor names from the JSON documents.
->> retrieved individual scalar values such as firmware versions.
json_each() expanded the JSON properties into separate rows.
I created an expression index on json_extract(meta, '$.vendor').

The first query plan used ix_device_vendor and performed an indexed search. However, the second query using meta ->> 'vendor' performed a full table scan.

Conclusion: SQLite expression indexes depend on the exact expression used in the query. Although both expressions retrieve the vendor value, they are not interchangeable when using this index.

Key-value benchmark — Shelve vs SQLite
I compared Python's Shelve key-value storage with SQLite using 20,000 session keys.

Operation                             Shelve                               SQLite
Write                               99.019 seconds                     0.068 seconds
Read                                 0.326 seconds                     1.984 seconds

SQLite was much faster when writing the 20,000 records, while Shelve was faster when reading them.

Conclusion: The results show that the choice of storage depends on the workload. SQLite performed better for writing in this experiment, while Shelve performed better for reading. These measurements apply to this particular test and do not establish that one option is always faster.