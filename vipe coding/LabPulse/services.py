"""Business rules and validation."""
from datetime import date
import database as db


def required(data):
    if any(not str(v).strip() for v in data.values()):
        raise ValueError("Fill in all the fields")


def next_code(table, prefix):
    n = db.query(f"SELECT COALESCE(MAX(id),0)+1 AS n FROM {table}")[0]["n"]
    return f"{prefix}{n:04d}"


def find(table, column, value):
    rows = db.query(f"SELECT * FROM {table} WHERE {column}=?", (value.strip().upper(),))
    if not rows:
        raise ValueError(f"{value} was not found")
    return rows[0]


def add_equipment(d):
    required(d)
    date.fromisoformat(d["purchase_date"])   # must be YYYY-MM-DD
    db.execute("INSERT INTO equipment(code,name,category,serial_no,purchase_date,cost)"
               " VALUES(?,?,?,?,?,?)",
               (next_code("equipment", "EQ"), d["name"], d["category"],
                d["serial_no"].upper(), d["purchase_date"], float(d["cost"])),
               f"Added equipment {d['name']}")


def update_equipment(id, d):
    required(d)
    date.fromisoformat(d["purchase_date"])
    db.execute("UPDATE equipment SET name=?,category=?,serial_no=?,purchase_date=?,cost=?"
               " WHERE id=?",
               (d["name"], d["category"], d["serial_no"].upper(), d["purchase_date"],
                float(d["cost"]), id), f"Updated equipment #{id}")


def add_user(d):
    required(d)
    db.execute("INSERT INTO users(user_code,name,role,department,contact) VALUES(?,?,?,?,?)",
               (next_code("users", "U"), d["name"], d["role"], d["department"],
                d["contact"]), f"Registered {d['name']}")


def update_user(id, d):
    required(d)
    db.execute("UPDATE users SET name=?,role=?,department=?,contact=?"
               " WHERE id=? AND password IS NULL",
               (d["name"], d["role"], d["department"], d["contact"], id),
               f"Updated user #{id}")


def issue(equipment_code, user_code, due, issued=None):
    issued = issued or date.today().isoformat()
    if date.fromisoformat(due).isoformat() < issued:
        raise ValueError("Return date cannot be before issue date")
    item = find("equipment", "code", equipment_code)
    user = find("users", "user_code", user_code)
    con = db.connect()
    try:
        with con:  # both changes succeed, or neither does
            cur = con.execute("UPDATE equipment SET status='Issued'"
                              " WHERE id=? AND status='Available'", (item["id"],))
            if cur.rowcount == 0:
                raise ValueError("Equipment is not available")
            con.execute("INSERT INTO issue_records(equipment_id,user_id,issue_date,due_date)"
                        " VALUES(?,?,?,?)", (item["id"], user["id"], issued, due))
            db.log(con, f"Issued {item['code']} to {user['name']}")
    finally:
        con.close()


def return_item(equipment_code):
    item = find("equipment", "code", equipment_code)
    con = db.connect()
    try:
        with con:
            cur = con.execute("UPDATE issue_records SET return_date=?"
                              " WHERE equipment_id=? AND return_date IS NULL",
                              (date.today().isoformat(), item["id"]))
            if cur.rowcount == 0:
                raise ValueError("This equipment is not issued")
            con.execute("UPDATE equipment SET status='Available' WHERE id=?", (item["id"],))
            db.log(con, f"Returned {item['code']}")
    finally:
        con.close()


def report_damage(equipment_code, description):
    required({"d": description})
    item = find("equipment", "code", equipment_code)
    con = db.connect()
    try:
        with con:
            cur = con.execute("UPDATE equipment SET status='Damaged'"
                              " WHERE id=? AND status='Available'", (item["id"],))
            if cur.rowcount == 0:
                raise ValueError("Return it first, or it is already reported")
            con.execute("INSERT INTO maintenance(equipment_id,description,reported_on)"
                        " VALUES(?,?,?)", (item["id"], description, date.today().isoformat()))
            db.log(con, f"Damage reported for {item['code']}")
    finally:
        con.close()


def update_repair(id, status, cost):
    cost = float(cost or 0)
    done = date.today().isoformat() if status == "Repaired" else None
    con = db.connect()
    try:
        with con:
            cur = con.execute("UPDATE maintenance SET status=?,cost=?,repaired_on=?"
                              " WHERE id=? AND status!='Repaired'", (status, cost, done, id))
            if cur.rowcount == 0:
                raise ValueError("This repair is already closed")
            if done:
                con.execute("UPDATE equipment SET status='Available' WHERE id="
                            "(SELECT equipment_id FROM maintenance WHERE id=?)", (id,))
            db.log(con, f"Repair #{id}: {status}")
    finally:
        con.close()
