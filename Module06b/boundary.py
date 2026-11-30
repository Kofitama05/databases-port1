
"""Module 6b — Task 1: SQLite two-writer comparison."""

import sqlite3
from pathlib import Path

db_path = Path(__file__).parent / "boundary.db"

# Prepare a separate test database.
setup = sqlite3.connect(db_path)
setup.execute("""
    CREATE TABLE IF NOT EXISTS machine (
        machine_id INTEGER PRIMARY KEY,
        site TEXT NOT NULL,
        parts_produced INTEGER NOT NULL DEFAULT 0
    )
""")
setup.execute("""
    INSERT OR IGNORE INTO machine
    (machine_id, site, parts_produced)
    VALUES (1, 'guetersloh', 0)
""")
setup.commit()
setup.close()

# Open two independent database connections.
writer1 = sqlite3.connect(db_path, timeout=5)
writer2 = sqlite3.connect(db_path, timeout=0)

try:
    # Writer 1 obtains the write lock.
    writer1.execute("BEGIN IMMEDIATE")
    writer1.execute("""
        UPDATE machine
        SET parts_produced = parts_produced + 1
        WHERE machine_id = 1
    """)
    print("Writer 1: write transaction started.")

    # Writer 2 attempts to write while Writer 1 holds the lock.
    try:
        writer2.execute("""
            UPDATE machine
            SET parts_produced = parts_produced + 1
            WHERE machine_id = 1
        """)
        writer2.commit()
        print("Writer 2: write succeeded.")
    except sqlite3.OperationalError as error:
        print("Writer 2:", error)

    # Complete Writer 1's transaction.
    writer1.commit()
    print("Writer 1: transaction committed.")

finally:
    writer1.close()
    writer2.close()

# Display the final stored value.
check = sqlite3.connect(db_path)
result = check.execute("""
    SELECT machine_id, site, parts_produced
    FROM machine
""").fetchall()

print("Final machine row:", result)
check.close()
