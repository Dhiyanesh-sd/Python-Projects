
import sqlite3
import hashlib
import os

from config import DATABASE_PATH, DEFAULT_ADMIN, ROLES
from database.connection import get_connection


def hash_password(password):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        b"nexus_erp_salt",
        200000
    ).hex()


def initialize_database():

    conn = get_connection()

    try:
        # Get the absolute path of schema.sql
        BASE_DIR = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        schema_path = os.path.join(
            BASE_DIR,
            "database",
            "schema.sql"
        )

        # Check whether schema file exists
        if not os.path.exists(schema_path):
            raise FileNotFoundError(
                f"Schema file not found: {schema_path}"
            )

        with open(schema_path, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        # Insert default roles
        for role in ROLES:
            conn.execute(
                """
                INSERT OR IGNORE INTO roles(role_name)
                VALUES (?)
                """,
                (role,)
            )

        # Seed standard departments so employee registration has valid IDs.
        default_departments = [
            "Human Resources",
            "Engineering",
            "Sales",
            "Finance",
            "Operations",
            "Information Technology",
            "Marketing",
            "Customer Support",
        ]
        for department_name in default_departments:
            conn.execute(
                "INSERT OR IGNORE INTO departments(department_name) VALUES (?)",
                (department_name,)
            )

        # Seed product categories so product setup is usable immediately.
        default_categories = [
            "Electronics", "Office Supplies", "Furniture",
            "Raw Materials", "Software", "Accessories"
        ]
        for category_name in default_categories:
            conn.execute(
                "INSERT OR IGNORE INTO categories(category_name) VALUES (?)",
                (category_name,)
            )

        # Find Admin role
        admin_role = conn.execute(
            """
            SELECT role_id
            FROM roles
            WHERE role_name = ?
            """,
            ("Admin",)
        ).fetchone()

        # Create default admin
        conn.execute(
            """
            INSERT OR IGNORE INTO users
            (username, password_hash, role_id)
            VALUES (?, ?, ?)
            """,
            (
                DEFAULT_ADMIN["username"],
                hash_password(DEFAULT_ADMIN["password"]),
                admin_role["role_id"]
            )
        )

        conn.commit()

        print("Database initialized successfully!")
        print("Default admin account created or already exists.")

    except Exception as error:
        conn.rollback()
        print("Database initialization failed:", error)
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
