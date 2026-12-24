import services as s

STAFF = ("""SELECT e.id,e.name,d.name AS department,e.salary,
    COUNT(sr.resolved) AS completed,
    ROUND(AVG((julianday(sr.resolved)-julianday(sr.created))*24),1) AS avg_hours,
    ROUND(AVG(f.rating),1) AS rating, COUNT(sr.id)-COUNT(sr.resolved) AS workload
    FROM employees e LEFT JOIN departments d ON d.id=e.dept_id
    LEFT JOIN service_requests sr ON sr.employee_id=e.id
    LEFT JOIN customer_feedback f ON f.ticket_id=sr.id GROUP BY e.id""", [
    ("Add", s.add_employee, ["Name", "Username", "Password", "Role", "Department", "Salary"])])


# STAFF = ("""SELECT e.id,e.name,e.user_id,u.username,d.name AS department,e.salary,
#     COUNT(sr.resolved) AS completed,
#     ROUND(AVG((julianday(sr.resolved)-julianday(sr.created))*24),1) AS avg_hours,
#     ROUND(AVG(f.rating),1) AS rating, COUNT(sr.id)-COUNT(sr.resolved) AS workload
#     FROM employees e LEFT JOIN users u ON u.id=e.user_id LEFT JOIN departments d ON d.id=e.dept_id
#     LEFT JOIN service_requests sr ON sr.employee_id=e.id
#     LEFT JOIN customer_feedback f ON f.ticket_id=sr.id GROUP BY e.id""", [
#     ("Add", s.add_employee, ["Name", "Username", "Password", "Role", "Department", "Salary"])])