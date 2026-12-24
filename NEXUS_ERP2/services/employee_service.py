# Employee service (services)
from database.connection import get_db

from utils.decorators import require_role
from utils.exceptions import (
    ValidationError,
    DuplicateRecordError
)
from utils.validators import validate_email, validate_amount


class EmployeeService:

    def __init__(self, auth_service):
        self.auth = auth_service
        self.current_user = auth_service.current_user

    @require_role("Admin", "HR Manager")
    def add_employee(
        self,
        first_name,
        last_name,
        email,
        department_id,
        designation,
        salary
    ):

        validate_email(email)
        salary = validate_amount(salary)

        if not first_name.strip() or not last_name.strip():
            raise ValidationError("Employee name is required.")

        with get_db() as conn:

            department = conn.execute(
                "SELECT department_id FROM departments WHERE department_id=?",
                (department_id,)
            ).fetchone()
            if not department:
                available = conn.execute(
                    "SELECT department_id, department_name FROM departments ORDER BY department_id"
                ).fetchall()
                choices = ", ".join(
                    f"{row['department_id']} - {row['department_name']}" for row in available
                ) or "No departments are configured"
                raise ValidationError(
                    f"Invalid Department ID {department_id}. Available departments: {choices}"
                )

            existing = conn.execute(
                "SELECT employee_id FROM employees WHERE email=?",
                (email,)
            ).fetchone()

            if existing:
                raise DuplicateRecordError(
                    "Employee already registered."
                )

            employee_code = (
                "EMP" +
                str(conn.execute(
                    "SELECT COALESCE(MAX(employee_id), 0)+1 FROM employees"
                ).fetchone()[0]).zfill(4)
            )

            conn.execute(
                """
                INSERT INTO employees (
                    employee_code,
                    first_name,
                    last_name,
                    email,
                    department_id,
                    designation,
                    salary
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    employee_code,
                    first_name,
                    last_name,
                    email,
                    department_id,
                    designation,
                    salary
                )
            )

        return employee_code

    def list_employees(self, search=""):

        with get_db() as conn:

            return conn.execute(
                """
                SELECT e.*, d.department_name
                FROM employees e
                LEFT JOIN departments d
                ON e.department_id = d.department_id
                WHERE e.first_name LIKE ?
                   OR e.last_name LIKE ?
                   OR e.employee_code LIKE ?
                ORDER BY e.employee_id DESC
                """,
                (
                    f"%{search}%",
                    f"%{search}%",
                    f"%{search}%"
                )
            ).fetchall()