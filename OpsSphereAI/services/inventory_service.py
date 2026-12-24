from database.connection import run
from services.authentication import require
from utils.exceptions import check
from models.inventory import Product
from services.ticket_service import my_ticket

@require("stock")
def add_stock(user, name, price, qty, minimum):
    p = Product(name, price, qty, minimum)
    check(p.is_valid(), "Name, price and positive quantity needed")
    run("""INSERT INTO products(name,price,stock,min_stock) VALUES(?,?,?,?)
           ON CONFLICT(name) DO UPDATE SET stock=stock+excluded.stock,
           price=excluded.price, min_stock=excluded.min_stock""", name.strip(), float(price), int(qty), int(minimum))
    run("INSERT INTO inventory_transactions(product_id,qty) SELECT id,? FROM products WHERE name=?", int(qty), name.strip())

@require("work")
def use_stock(user, ticket_id, product_id, qty):
    check(my_ticket(user, ticket_id) == "In Progress", "Ticket must be In Progress")
    qty = int(qty)
    check(qty > 0, "Quantity must be positive")
    changed = run("UPDATE products SET stock=stock-? WHERE id=? AND stock>=?", qty, int(product_id), qty).rowcount
    check(changed, "Not enough stock")
    run("INSERT INTO inventory_transactions(product_id,ticket_id,qty) VALUES(?,?,?)", product_id, ticket_id, -qty)
