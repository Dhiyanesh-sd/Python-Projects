from database.connection import run
from services.authentication import require
from utils.exceptions import check
from models.invoice import Line, subtotal
from services.ticket_service import my_ticket

@require("billing")
def make_invoice(user, ticket_id, charge, discount, tax):
    charge, discount, tax = float(charge), float(discount), float(tax)
    check(charge >= 0 and 0 <= discount <= 100 and tax >= 0, "Invalid amounts")
    check(my_ticket(user, ticket_id) in ("Resolved", "Closed"), "Resolve the ticket first")
    lines = [Line("Service charge", 1, charge)]
    lines += [Line(*r) for r in run("""SELECT p.name, -SUM(t.qty), p.price FROM inventory_transactions t
              JOIN products p ON p.id=t.product_id WHERE t.ticket_id=? GROUP BY p.id""", ticket_id)]
    total = round(subtotal(lines) * (1 - discount / 100) * (1 + tax / 100), 2)
    inv = run("INSERT INTO invoices(ticket_id,total) VALUES(?,?)", ticket_id, total).lastrowid
    for x in lines:
        run("INSERT INTO invoice_items(invoice_id,label,qty,price) VALUES(?,?,?,?)", inv, x.label, x.qty, x.price)
    return inv

@require("billing")
def pay(user, invoice_id, amount):
    row = run("SELECT due FROM balances WHERE id=?", int(invoice_id)).fetchone()
    check(row, "Invoice not found")
    check(0 < float(amount) <= row[0], f"Amount must be between 0 and {row[0]}")
    run("INSERT INTO payments(invoice_id,amount) VALUES(?,?)", invoice_id, float(amount))
