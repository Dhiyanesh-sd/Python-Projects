# Open SQLite connections
import sqlite3
from contextlib import contextmanager
from config import DATABASE_PATH


def get_connection():
    conn = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")

    return conn


@contextmanager
def get_db():
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def backup_database(destination):
    source = get_connection()
    target = sqlite3.connect(destination)

    try:
        source.backup(target)
    finally:
        source.close()
        target.close()