
import sqlite3, hashlib
from pathlib import Path

FOLDER = Path(__file__).parent
current_user = None   # id of the logged-in person


def connect():
    con = sqlite3.connect(FOLDER / "labpulse.db")
    con.row_factory = sqlite3.Row            # read columns by name
    con.execute("PRAGMA foreign_keys = ON")  # SQLite has this off by default
    return con


def query(sql, params=()):
    """Run a SELECT and return all rows."""
    con = connect()
    rows = con.execute(sql, params).fetchall()
    con.close()
    return rows


def execute(sql, params=(), action=None):
    """Run one INSERT/UPDATE/DELETE and log it in the same transaction."""
    con = connect()
    try:
        with con:  # commit on success, rollback on error
            changed = con.execute(sql, params).rowcount
            if changed == 0:
                raise ValueError("No matching record was changed")
            if action:
                log(con, action)
    finally:
        con.close()


def log(con, action):
    con.execute("INSERT INTO activity_logs(user_id, action) VALUES(?,?)",
                (current_user, action))


def hashed(password):
    return hashlib.sha256(password.encode()).hexdigest()


def initialise():
    con = connect()
    con.executescript((FOLDER / "schema.sql").read_text())
    with con:
        for code, role, pw in [("ADMIN", "Admin", "admin123"),
                               ("LAB", "Lab Staff", "lab123")]:
            con.execute("INSERT OR IGNORE INTO users(user_code,name,role,department,"
                        "contact,password) VALUES(?,?,?,?,?,?)",
                        (code, role, role, "Lab", "-", hashed(pw)))
    con.close()
