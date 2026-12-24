# Settings such as the database path
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(
    BASE_DIR, "database", "nexus_erp.db"
)

EXPORT_DIR = os.path.join(BASE_DIR, "exports")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

APP_NAME = "NEXUS ERP"
APP_VERSION = "1.0"

TAX_RATE = 0.18

DEFAULT_ADMIN = {
    "username": "admin",
    "password": "Admin@123"
}

ROLES = [
    "Admin",
    "HR Manager",
    "Finance Manager",
    "Sales Manager",
    "Employee"
]

for folder in [EXPORT_DIR, REPORT_DIR]:
    os.makedirs(folder, exist_ok=True)