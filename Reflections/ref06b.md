## Relection 6b

## 1. What is my main takeaway?

My biggest takeaway from this module is that there is no single database system that is automatically suitable for every situation. Different workloads have different requirements, and choosing a database depends on what the application needs to do. I learned that SQLite is useful for local data storage and transactions, while DuckDB is better suited to large analytical queries. I also understood how PostgreSQL supports shared access through a database server and how JSON can be used to store flexible metadata.

## 2. What went well?

I enjoyed working with JSON metadata because it showed me how a database can store information that does not always have the same structure. I was able to use `json_extract()`, `json_each()` and `json_valid()` and see how they work in practice.

The comparison between Shelve and SQLite was also interesting. I was surprised by the results: Shelve was faster when reading records, but SQLite was much faster when writing them in my experiment. This helped me understand why it is important to test a database with the actual workload instead of choosing one based only on assumptions.

I also completed the decision record and compared different database options using measurements from the previous modules.

## 3. What was difficult?

Understanding the difference between local and remote databases was initially difficult. During the classroom session, we connected to the shared PostgreSQL server through pgweb. When the lecturer disconnected the server, we lost the connection and could not log in again. This helped me understand that remote database access depends on server availability and network connectivity.

The SQLite two-writer experiment also helped me understand database locking. When the first connection started a `BEGIN IMMEDIATE` transaction, the second connection received a `database is locked` error. Seeing this happen made the limitation of SQLite's write concurrency clearer to me.

Another challenge was understanding why an expression index worked with `json_extract()` but not with the `->>` shorthand. I learned that SQLite may require the query expression to match the expression used when creating the index.

## 4. What did I explore, and what were the show stoppers?

I explored the performance differences between Shelve and SQLite using 20,000 session keys. The results showed that SQLite completed the writes in 0.068 seconds, compared with 99.019 seconds for Shelve. However, Shelve completed the reads in 0.326 seconds, compared with 1.984 seconds for SQLite.

I also explored JSON indexing and observed that using a different expression could cause SQLite to perform a full table scan instead of using the index.

One limitation was that the shared PostgreSQL server was no longer available after the classroom session. I therefore completed the lecturer's SQLite fallback experiment rather than claiming to have tested PostgreSQL concurrency myself.

## 5. Interaction with peers and instructors

The classroom connection to PostgreSQL was useful because it allowed us to experience working with a shared database server. The lecturer's decision to disconnect the server also demonstrated what happens when a remote database becomes unavailable.

I completed the remaining experiments and decision-making work individually. I did not carry out a separate exchange with another pod, so my decision record reflects my own observations and reasoning.

## 6. How did I verify AI suggestions?

I followed the lecturer's instructions and checked the results of the SQL and Python experiments rather than relying only on explanations. I verified the JSON query plans, checked the SQLite locking result, and compared the actual Shelve and SQLite timings.

For the decision record, I used measurements from my previous modules, including the SQLite and DuckDB performance comparison. This helped me make decisions based on evidence rather than assumptions.

## 7. Help and extra work

Overall, this module helped me understand that database selection is not just about which system is fastest. It is about matching the database to the workload, understanding its limitations and being able to explain why a particular choice makes sense.

I chose **Aircraft Performance Analytics** as my project idea. The intended user is an aircraft maintenance engineer. The project will investigate engine performance deterioration, unusual fuel consumption, temperature and pressure trends, and remaining useful life to support maintenance planning. I selected the publicly available NASA C-MAPSS Turbofan Engine Degradation dataset as the proposed data source.

