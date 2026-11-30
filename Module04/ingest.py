import csv
import sqlite3
from pathlib import Path

folder = Path(__file__).parent
db_path = folder / "edge.db"
csv_path = folder / "readings.csv"

with sqlite3.connect(db_path) as conn:
    conn.execute("PRAGMA foreign_keys = ON;")

    with open(csv_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        rows = [
            (int(row["sensor_id"]), row["ts"], float(row["value"]), int(row["interval_s"]))
            for row in reader
        ]

    conn.executemany(
        """
        INSERT INTO reading(sensor_id, ts, value, interval_s)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(sensor_id, ts)
        DO UPDATE SET value = excluded.value;
        """,
        rows
    )

print(f"Processed {len(rows)} readings.")
