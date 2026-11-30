
from pathlib import Path
import duckdb

here = Path(__file__).parent
source = here / "report_history.parquet"
target = here / "report_zstd.parquet"

con = duckdb.connect()

con.execute(f"""
    COPY (
        SELECT * FROM read_parquet('{source.as_posix()}')
    )
    TO '{target.as_posix()}'
    (FORMAT parquet, COMPRESSION zstd);
""")

print("Original Parquet size:", round(source.stat().st_size / 1e6, 2), "MB")
print("Zstandard Parquet size:", round(target.stat().st_size / 1e6, 2), "MB")
print("Rows in Zstandard file:",
      con.execute(f"SELECT COUNT(*) FROM read_parquet('{target.as_posix()}')").fetchone()[0])

con.close()
