import csv, sqlite3
from database import connection as db
from database.connection import run

def export_csv(sql, args, path):
    cursor = run(sql, *args)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(c[0] for c in cursor.description)
        writer.writerows(row for row in cursor)  # generator: one row at a time

def backup(path):
    target = sqlite3.connect(path)
    db.conn.backup(target)
    target.close()
