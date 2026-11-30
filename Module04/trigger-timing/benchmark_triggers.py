import shutil
import sqlite3
import time
from pathlib import Path

folder = Path(__file__).parent
source_db = folder.parent / "edge.db"

with_db = folder / "with_trigger.db"
without_db = folder / "without_trigger.db"

# Create two fresh copies of the original database.
for target in (with_db, without_db):
    if target.exists():
        target.unlink()
    shutil.copy2(source_db, target)

# Remove only the vibration alarm trigger from the second copy.
with sqlite3.connect(without_db) as conn:
    conn.execute("DROP TRIGGER trg_vib_alarm")

# Generate 10,000 readings that activate the vibration alarm trigger.
rows = [
    (2, f"2026-03-02 00:{i // 60:02d}:{i % 60:02d}", 2.7, 1)
    for i in range(10000)
]

def measure(db_path):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        start = time.perf_counter()
        conn.executemany(
            """
            INSERT INTO reading(sensor_id, ts, value, interval_s)
            VALUES (?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
        elapsed = time.perf_counter() - start

    return elapsed

with_time = measure(with_db)
without_time = measure(without_db)

print(f"Rows inserted in each test: {len(rows)}")
print(f"With alarm trigger:    {with_time:.6f} seconds")
print(f"Without alarm trigger: {without_time:.6f} seconds")
print(f"Difference:            {with_time - without_time:.6f} seconds")