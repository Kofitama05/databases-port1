import sqlite3

db_path = "Module04a/edge.db"

with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
    for row in conn.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table' AND name = 'reading';
    """):
        print(row)

    print("\nSensor rows:")
    for row in conn.execute("SELECT * FROM sensor"):
        print(row)