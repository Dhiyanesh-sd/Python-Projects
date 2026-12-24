ISSUES = """SELECT i.id, e.code, e.name AS equipment, u.user_code, u.name AS user,
 u.department, i.issue_date, i.due_date, i.return_date
 FROM issue_records i
 JOIN equipment e ON e.id=i.equipment_id
 JOIN users u ON u.id=i.user_id"""
OVERDUE = " WHERE i.return_date IS NULL AND i.due_date < date('now','localtime')"

REPORTS = {
 "Equipment usage": """SELECT e.code, e.name, COUNT(i.id) AS times_issued
   FROM equipment e LEFT JOIN issue_records i ON i.equipment_id=e.id
   GROUP BY e.id ORDER BY times_issued DESC""",
 "Issued more than average": """SELECT e.code, e.name, COUNT(*) AS times_issued
   FROM issue_records i JOIN equipment e ON e.id=i.equipment_id
   GROUP BY e.id HAVING COUNT(*) >
   (SELECT COUNT(*)*1.0/(SELECT COUNT(*) FROM equipment) FROM issue_records)""",
 "Department usage": """SELECT u.department, COUNT(*) AS issues
   FROM issue_records i JOIN users u ON u.id=i.user_id
   GROUP BY u.department ORDER BY issues DESC""",
 "High usage departments (2+)": """SELECT u.department, COUNT(*) AS issues
   FROM issue_records i JOIN users u ON u.id=i.user_id
   GROUP BY u.department HAVING COUNT(*) >= 2""",
 "Overdue returns": ISSUES + OVERDUE,
 "Maintenance history": """SELECT e.code, e.name, m.description, m.status, m.cost,
   m.reported_on, m.repaired_on
   FROM maintenance m JOIN equipment e ON e.id=m.equipment_id""",
 "Total costs": """SELECT
   (SELECT COALESCE(SUM(cost),0) FROM equipment) AS equipment_cost,
   (SELECT COALESCE(SUM(cost),0) FROM maintenance) AS maintenance_cost""",
 "Equipment by purchase date": """SELECT code, name, purchase_date, cost
   FROM equipment ORDER BY purchase_date""",
 "Low availability (under 2)": """SELECT category,
   SUM(status='Available') AS available, COUNT(*) AS total
   FROM equipment GROUP BY category HAVING SUM(status='Available') < 2""",
}
