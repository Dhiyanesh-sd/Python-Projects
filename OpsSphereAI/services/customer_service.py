import csv
from database.connection import run
from services.authentication import require
from utils.exceptions import check
from models.customer import Customer

@require("customer")
def add_customer(user, name, phone, kind):
    c = Customer(name, phone, kind)
    check(c.is_valid(), "Name and 10-digit phone needed")
    check(not run("SELECT 1 FROM customers WHERE phone=?", phone).fetchone(), "Duplicate customer: " + phone)
    return run("INSERT INTO customers(name,phone,type) VALUES(?,?,?)", c.name, c.phone, c.kind).lastrowid

@require("customer")
def import_customers(user, path):
    """CSV headings: name,phone,type. One bad row cancels the whole import."""
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            check({"name", "phone", "type"} <= row.keys(), "CSV needs name,phone,type")
            add_customer.__wrapped__(user, row["name"] or "", row["phone"] or "", row["type"])
