import sqlite3

conn = None

def run(sql, *args):
    """Run one parameterized query (safe from SQL injection)."""
    return conn.execute(sql, args)

def connect(path):
    global conn
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys=ON")
