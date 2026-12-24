from datetime import date, timedelta
import database as db
import services as s

db.initialise()
if not db.query("SELECT 1 FROM equipment"):
    for name, cat, sn, cost in [("Oscilloscope", "Electronics", "SN001", 25000),
                                ("Multimeter", "Electronics", "SN002", 1500),
                                ("Laptop", "Computer", "SN003", 45000),
                                ("Projector", "Display", "SN004", 30000)]:
        s.add_equipment(dict(name=name, category=cat, serial_no=sn,
                             purchase_date="2025-06-15", cost=cost))
    for name, dept in [("Arun", "ECE"), ("Priya", "CSE")]:
        s.add_user(dict(name=name, role="Student", department=dept, contact="0000000000"))
    today = date.today()
    s.issue("EQ0001", "U0003", (today - timedelta(3)).isoformat(),
            (today - timedelta(10)).isoformat())   # an overdue example
    s.issue("EQ0003", "U0004", (today + timedelta(7)).isoformat())
    s.report_damage("EQ0004", "Lamp not working")
print("Sample data ready")
