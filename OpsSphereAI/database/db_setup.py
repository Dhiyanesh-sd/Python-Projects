import os
import config
from database import connection as db
from database.connection import run
from services.authentication import PERMISSIONS, new_user

def setup():
    with db.conn:
        for role, actions in PERMISSIONS.items():
            run("INSERT OR IGNORE INTO roles(name) VALUES(?)", role)
            for a in actions:
                run("INSERT OR IGNORE INTO permissions(role_id,action) SELECT id,? FROM roles WHERE name=?", a, role)
        if not run("SELECT 1 FROM users").fetchone():
            new_user("admin", "admin123", "Admin")

def init(path=config.DB_PATH):
    db.connect(path)
    with open(os.path.join(config.BASE, "database", "schema.sql")) as f:
        db.conn.executescript(f.read())
    setup()
