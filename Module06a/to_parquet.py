
"""Convert the CSV into a 2-million-row Parquet file using DuckDB."""

import duckdb
import sqlite3
from pathlib import Path

here = Path(__file__).parent
csv_path = here / "report_jobpart.csv"
parquet = here / "report_history.parquet"

# Use forward slashes in paths passed to DuckDB.
csv_file = csv_path.as_posix()
parquet_file = parquet.as_posix()

con = duckdb.connect()

con.execute(f"""
    COPY (
      SELECT r.job_id + k * 1000000 AS job_id, r.machine_id, r.site,
             r.technician, r.part_no, r.part_price,
             CAST(r.done_on AS DATE) + CAST(k * 91 AS INTEGER) AS done_on
      FROM read_csv_auto('{csv_file}', header = true, encoding = 'utf-8') AS r,
           range(0, 10) t(k)
    ) TO '{parquet_file}' (FORMAT parquet)
""")

print("parquet rows:", con.execute(
    f"SELECT COUNT(*) FROM read_parquet('{parquet_file}')"
).fetchone()[0])

print("parquet MB  :", round(parquet.stat().st_size / 1e6, 2))

# Verify the total part price in Parquet.
parquet_sum = con.execute(
    f"SELECT ROUND(SUM(part_price), 2) FROM read_parquet('{parquet_file}')"
).fetchone()[0]

# Compare with the SQLite history database.
sqlite_con = sqlite3.connect(here / "history.db")
sqlite_sum = sqlite_con.execute(
    "SELECT ROUND(SUM(part_price), 2) FROM report_history"
).fetchone()[0]

print("Parquet total:", parquet_sum)
print("SQLite total :", sqlite_sum)
print("Totals match :", parquet_sum == sqlite_sum)

sqlite_con.close()
con.close()
