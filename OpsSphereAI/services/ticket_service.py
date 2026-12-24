from database.connection import run
from services.authentication import require
from utils.exceptions import check
from models.service_request import HOURS, NEXT

def notify(employee_id, message):
    run("INSERT INTO notifications(user_id,message) SELECT user_id,? FROM employees WHERE id=?", message, employee_id)

def history(ticket, status, note):
    run("INSERT INTO ticket_history(ticket_id,status,note) VALUES(?,?,?)", ticket, status, note)

@require("ticket")
def create_ticket(user, customer_id, description, priority):
    """Creates a ticket and assigns the least busy available employee."""
    priority = priority.title()
    check(description.strip() and priority in HOURS, "Give a description and Low/Medium/High/Critical")
    tid = run("""INSERT INTO service_requests(customer_id,description,priority,deadline)
                 VALUES(?,?,?,datetime('now',?))""",
              int(customer_id), description, priority, f"+{HOURS[priority]} hours").lastrowid
    history(tid, "Open", description)
    emp = run("""SELECT e.id FROM employees e JOIN users u ON u.id=e.user_id
                 JOIN roles r ON r.id=u.role_id WHERE e.available=1 AND r.name='Employee'
                 ORDER BY (SELECT COUNT(*) FROM service_requests s
                   WHERE s.employee_id=e.id AND s.resolved IS NULL) LIMIT 1""").fetchone()
    if emp:
        run("UPDATE service_requests SET employee_id=?, status='Assigned' WHERE id=?", emp[0], tid)
        run("INSERT INTO task_assignments(ticket_id,employee_id) VALUES(?,?)", tid, emp[0])
        history(tid, "Assigned", f"Employee {emp[0]}")
        notify(emp[0], f"Ticket {tid} assigned to you ({priority})")
    return tid

def my_ticket(user, ticket_id):
    row = run("""SELECT s.status, e.user_id FROM service_requests s
                 LEFT JOIN employees e ON e.id=s.employee_id WHERE s.id=?""", int(ticket_id)).fetchone()
    check(row, "Ticket not found")
    check(user.tabs() != ["Tickets", "Alerts"] or row[1] == user.id, "Not your ticket")
    return row[0]

@require("work")
def advance_ticket(user, ticket_id, note):
    status = NEXT.get(my_ticket(user, ticket_id))
    check(status, "This ticket cannot move forward")
    check(status != "Resolved" or note.strip(), "Write the resolution")
    run("UPDATE service_requests SET status=? WHERE id=?", status, ticket_id)
    if status == "Resolved":
        run("UPDATE service_requests SET resolved=CURRENT_TIMESTAMP, resolution=? WHERE id=?", note, ticket_id)
    history(ticket_id, status, note)

@require("ticket")
def feedback(user, ticket_id, rating, comment):
    check(my_ticket(user, ticket_id) in ("Resolved", "Closed"), "Resolve the ticket first")
    run("INSERT INTO customer_feedback(ticket_id,rating,comment) VALUES(?,?,?)", ticket_id, int(rating), comment)
