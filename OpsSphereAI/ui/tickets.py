import services as s

TICKETS = ("""SELECT s.id,c.name AS customer,s.description,s.priority,s.status,e.name AS employee,s.deadline,
    CASE WHEN s.resolved IS NULL AND s.deadline<datetime('now') THEN 'YES' ELSE '' END AS overdue
    FROM service_requests s JOIN customers c ON c.id=s.customer_id LEFT JOIN employees e ON e.id=s.employee_id""", [
    ("New", s.create_ticket, ["Customer ID", "Description", "Priority"]),
    ("Next status", s.advance_ticket, ["Ticket ID", "Note / resolution"]),
    ("Use stock", s.use_stock, ["Ticket ID", "Product ID", "Quantity"]),
    ("Feedback", s.feedback, ["Ticket ID", "Rating 1-5", "Comment"])])
