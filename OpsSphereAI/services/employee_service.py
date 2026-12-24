from database.connection import run
from services.authentication import require, new_user
from utils.exceptions import check

@require("staff")
def add_employee(user, name, username, password, role, department, salary):
    check(role in ("Employee", "Manager", "Inventory Manager"), "Role: Employee, Manager or Inventory Manager")
    check(name.strip() and department.strip(), "Name and department needed")
    uid = new_user(username, password, role)
    run("INSERT OR IGNORE INTO departments(name) VALUES(?)", department)
    return run("""INSERT INTO employees(user_id,dept_id,name,salary)
                  SELECT ?,id,?,? FROM departments WHERE name=?""", uid, name, float(salary), department).lastrowid
