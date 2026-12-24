"""Supplier, attendance, leave and project operations for NEXUS ERP."""
from datetime import date
from database.connection import get_db
from utils.exceptions import ValidationError
from utils.validators import validate_email


class OperationsService:
    def add_supplier(self, name, email="", phone="", address=""):
        name = (name or "").strip()
        if not name:
            raise ValidationError("Supplier name is required.")
        if email:
            validate_email(email)
        with get_db() as conn:
            cur = conn.execute(
                "INSERT INTO suppliers(supplier_name,email,phone,address) VALUES(?,?,?,?)",
                (name, email or None, phone or None, address or None))
            return cur.lastrowid

    def list_suppliers(self):
        with get_db() as conn:
            return conn.execute("SELECT * FROM suppliers ORDER BY supplier_name").fetchall()

    def record_attendance(self, employee_id, attendance_date, status):
        try:
            date.fromisoformat(attendance_date)
        except (TypeError, ValueError):
            raise ValidationError("Date must use YYYY-MM-DD format.")
        if status not in {"Present", "Absent", "Late", "Leave"}:
            raise ValidationError("Status must be Present, Absent, Late or Leave.")
        with get_db() as conn:
            if not conn.execute("SELECT 1 FROM employees WHERE employee_id=?", (employee_id,)).fetchone():
                raise ValidationError("Employee not found.")
            conn.execute("""INSERT INTO attendance(employee_id,attendance_date,status)
                            VALUES(?,?,?) ON CONFLICT(employee_id,attendance_date)
                            DO UPDATE SET status=excluded.status""",
                         (employee_id, attendance_date, status))

    def apply_leave(self, employee_id, start_date, end_date, reason=""):
        try:
            start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
        except (TypeError, ValueError):
            raise ValidationError("Leave dates must use YYYY-MM-DD format.")
        if end < start:
            raise ValidationError("Leave end date cannot be before start date.")
        with get_db() as conn:
            if not conn.execute("SELECT 1 FROM employees WHERE employee_id=?", (employee_id,)).fetchone():
                raise ValidationError("Employee not found.")
            cur = conn.execute("""INSERT INTO leave_requests(employee_id,start_date,end_date,reason)
                                  VALUES(?,?,?,?)""", (employee_id,start_date,end_date,reason))
            return cur.lastrowid

    def review_leave(self, leave_id, decision):
        if decision not in {"Approved", "Rejected"}:
            raise ValidationError("Decision must be Approved or Rejected.")
        with get_db() as conn:
            cur = conn.execute("UPDATE leave_requests SET status=? WHERE leave_id=? AND status='Pending'",
                               (decision, leave_id))
            if cur.rowcount == 0:
                raise ValidationError("Pending leave request not found.")

    def create_project(self, name, budget, start_date="", end_date=""):
        name = (name or "").strip()
        try:
            budget = float(budget)
        except (TypeError, ValueError):
            raise ValidationError("Project budget must be numeric.")
        if not name or budget < 0:
            raise ValidationError("Project name is required and budget cannot be negative.")
        if start_date and end_date:
            try:
                if date.fromisoformat(end_date) < date.fromisoformat(start_date):
                    raise ValidationError("Project end date cannot precede start date.")
            except ValueError:
                raise ValidationError("Project dates must use YYYY-MM-DD format.")
        with get_db() as conn:
            cur = conn.execute("INSERT INTO projects(project_name,budget,start_date,end_date) VALUES(?,?,?,?)",
                               (name,budget,start_date or None,end_date or None))
            return cur.lastrowid

    def assign_employee(self, project_id, employee_id):
        with get_db() as conn:
            if not conn.execute("SELECT 1 FROM projects WHERE project_id=?", (project_id,)).fetchone():
                raise ValidationError("Project not found.")
            if not conn.execute("SELECT 1 FROM employees WHERE employee_id=?", (employee_id,)).fetchone():
                raise ValidationError("Employee not found.")
            conn.execute("INSERT INTO project_assignments(project_id,employee_id) VALUES(?,?)",
                         (project_id,employee_id))

    def add_task(self, project_id, task_name, employee_id=None, deadline="", priority="Medium"):
        if not (task_name or "").strip():
            raise ValidationError("Task name is required.")
        if priority not in {"Low", "Medium", "High", "Critical"}:
            raise ValidationError("Invalid task priority.")
        with get_db() as conn:
            if not conn.execute("SELECT 1 FROM projects WHERE project_id=?", (project_id,)).fetchone():
                raise ValidationError("Project not found.")
            if employee_id and not conn.execute("SELECT 1 FROM employees WHERE employee_id=?", (employee_id,)).fetchone():
                raise ValidationError("Assigned employee not found.")
            cur = conn.execute("""INSERT INTO tasks(project_id,employee_id,task_name,deadline,priority)
                                  VALUES(?,?,?,?,?)""",
                               (project_id,employee_id,task_name.strip(),deadline or None,priority))
            return cur.lastrowid

    def update_task_status(self, task_id, status):
        if status not in {"Pending", "In Progress", "Completed", "Blocked"}:
            raise ValidationError("Invalid task status.")
        with get_db() as conn:
            cur = conn.execute("UPDATE tasks SET status=? WHERE task_id=?", (status,task_id))
            if cur.rowcount == 0:
                raise ValidationError("Task not found.")

    def add_expense(self, description, amount, project_id=None):
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValidationError("Expense amount must be numeric.")
        if not (description or "").strip() or amount < 0:
            raise ValidationError("Expense description is required and amount cannot be negative.")
        with get_db() as conn:
            if project_id is not None and not conn.execute("SELECT 1 FROM projects WHERE project_id=?", (project_id,)).fetchone():
                raise ValidationError("Project not found.")
            cur = conn.execute("INSERT INTO expenses(project_id,description,amount) VALUES(?,?,?)",
                               (project_id,(description or "").strip(),amount))
            return cur.lastrowid

    def project_report(self):
        with get_db() as conn:
            return conn.execute("""SELECT p.project_id,p.project_name,p.budget,p.status,
                COALESCE(SUM(e.amount),0) AS expenses,
                CASE WHEN p.budget=0 THEN 0 ELSE ROUND(COALESCE(SUM(e.amount),0)*100.0/p.budget,2) END AS budget_used_percent,
                (SELECT COUNT(*) FROM tasks t WHERE t.project_id=p.project_id AND t.status='Completed') AS completed_tasks,
                (SELECT COUNT(*) FROM tasks t WHERE t.project_id=p.project_id) AS total_tasks
                FROM projects p LEFT JOIN expenses e ON e.project_id=p.project_id
                GROUP BY p.project_id ORDER BY p.project_id DESC""").fetchall()
