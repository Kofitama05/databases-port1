# Module 3 — LLM-Assisted SQL & Query Profiling

## Learning Goals

<a id="lg1"></a>
### LG1 — Complex DQL queries

Build complex **DQL** queries: joins, aggregation with `GROUP BY`/`HAVING`, subqueries, and window functions.

**Evidence:** [Task 1](#task-1), [Task 4](#task-4)

<a id="lg2"></a>
### LG2 — Query plans

Read **`EXPLAIN QUERY PLAN`** as *primary evidence*: say what the engine will do for a given query, tell a `SCAN` from a `SEARCH`, and a table lookup from a covering index.

**Evidence:** [Task 1](#task-1), [Task 2](#task-2), [Task 4](#task-4)


<a id="lg3"></a>
### LG3 — Index benchmarking

**Benchmark** the effect of an index and explain when the planner ignores one.

**Evidence:** [Task 2](#task-2)

<a id="lg4"></a>
### LG4 — LLM verification

Generate a query with an **LLM**, then **verify** it: correctness, performance, and edge cases.

**Evidence:** [Task 1](#task-1)

<a id="lg5"></a>
### LG5 — SQL injection prevention

**Prevent SQL injection** with bound parameters and demonstrate why string concatenation is exploitable.

**Evidence:** [Task 3](#task-3)

---

<a id="task-1"></a>
## Task 1 — Ask the LLM, then check the plan

**Proves:** [LG1](#lg1), [LG2](#lg2), [LG4](#lg4)

I asked an LLM to generate a dashboard query showing the number of distinct customers and total revenue for each city in 2025. The query joined `customer`, `orders`, `order_line` and `product`, filtered orders to 2025, grouped by city and sorted by revenue.

Before executing it, I predicted the query plan. I then checked the prediction using SQLite's `EXPLAIN QUERY PLAN`.

The actual plan showed a scan of `order_line`, primary-key lookups for orders, customers and products, and temporary B-trees for grouping, distinct counting and sorting. I executed the query and checked that it returned four cities with the requested calculations.

**Evidence:**
- [SQL notes and query explanation](sql-notes.md)
- [Setup script](setup.sql)
- [Warehouse database](warehouse.db)
- [Warehouse record counts](pictures/01-warehouse-record-counts.png.png)
- [Dashboard query results](pictures/dashboard-query-results.png.png)
- [Baseline query plan](pictures/baseline-query-plan.png.png)
- [Actual query results](pictures/actual%20query%20results.png)
- [Relational algebra work](pictures/workstream1-result.png.png)

<a id="task-2"></a>
## Task 2 — Index benchmark

**Proves:** [LG2](#lg2), [LG3](#lg3)

I tested indexes on the date, customer ID, order ID and product ID columns. I compared the query plans and measured execution times instead of assuming that adding an index would improve performance.

The dashboard query showed that an index does not always improve performance. The date index alone did not change its execution plan, while adding the order-line index changed the plan but made the measured dashboard query slower.

I also tested a separate single-day lookup. For that query, the date index reduced the median time from 5.7128 ms to 0.2908 ms, approximately 19.6 times faster.

Finally, I tested how wrapping an indexed date column in the `date()` function caused SQLite to perform a table scan instead of using the ordinary index.

**Evidence:**
- [Benchmark script](bench.py)
- [Index benchmark results](pictures/index-benchmark.png.png)
- [Date index query plan](pictures/date-index-query-plan.png.png)
- [Direct date index used](pictures/direct-date-index-used.png.png)
- [Date function index ignored](pictures/date-function-index-ignored.png.png)
- [Product index used](pictures/product-index-used.png.png)
- [Order-line index query plan](pictures/orderline-index-query-plan.png-1.png)
- [Single-day benchmark](pictures/single-day-benchmark.png.png)
- [Detailed results and explanations](sql-notes.md)

<a id="task-3"></a>
## Task 3 — The injection drill

**Proves:** [LG5](#lg5)

I tested a SQL injection payload using the input `' OR '1'='1`. The normal lookup returned one customer, while the injected query returned multiple customers.

I then used a parameterized query. The safe version treated the supplied input as data rather than executable SQL and returned no matches.

This demonstrated why bound parameters are safer than building SQL statements by concatenating user input or trying to escape characters manually.

**Evidence:**
- [Injection demonstration script](injection_demo.py)
- [Injection demonstration output](pictures/injection-demo-output.png.png)
- [Payload and explanation](sql-notes.md)

<a id="task-4"></a>
## Task 4 — One query, from algebra to plan

**Proves:** [LG1](#lg1), [LG2](#lg2)

I used the 2025 dashboard query to connect relational algebra with executable SQL.

I represented the filtering operation using selection (σ), the combination of tables using joins (⋈), grouping and aggregation using (γ), and the selection of output columns using projection (π).

I also explained why `COUNT(DISTINCT c.customer_id)` is necessary: a customer may place several orders, but should only be counted once within their city.

The final SQL query followed the same logical operations as the relational algebra expression. I checked the query's execution plan to understand how SQLite carried out the work.

**Evidence:**
- [Task 4 relational algebra and SQL explanation](sql-notes.md)
- [Relational algebra result](pictures/workstream1-result.png.png)
- [Dashboard query plan](pictures/baseline-query-plan.png.png)

## Reflection

See [Module 3 Reflection](../Reflections/ref03.md).