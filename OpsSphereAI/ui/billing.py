import services as s

BILLING = ("SELECT id AS invoice,ticket_id,total,due FROM balances", [
    ("Invoice", s.make_invoice, ["Ticket ID", "Service charge", "Discount %", "Tax %"]),
    ("Payment", s.pay, ["Invoice ID", "Amount"])])
