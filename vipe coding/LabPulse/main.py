import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import database as db
import services as s
from ui import Tab
from reports import REPORTS, ISSUES, OVERDUE

EQUIPMENT = "SELECT * FROM equipment"
USERS = "SELECT id,user_code,name,role,department,contact FROM users"


class LabPulse(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LabPulse")
        self.geometry("1050x600")
        self.login_screen()

    def login_screen(self):
        box = ttk.Frame(self, padding=30)
        box.pack(expand=True)
        code, pw = tk.StringVar(), tk.StringVar()
        for text, var, hide in [("User ID", code, ""), ("Password", pw, "*")]:
            ttk.Label(box, text=text).pack()
            ttk.Entry(box, textvariable=var, show=hide).pack(pady=4)

        def login():
            rows = db.query("SELECT * FROM users WHERE user_code=? AND password=?",
                            (code.get().upper(), db.hashed(pw.get())))
            if not rows:
                return messagebox.showerror("Login", "Wrong ID or password")
            db.current_user, self.role = rows[0]["id"], rows[0]["role"]
            box.destroy()
            self.build()

        ttk.Button(box, text="Login", command=login).pack(pady=8)

    def build(self):
        book = ttk.Notebook(self)
        book.pack(fill="both", expand=True)
        self.dashboard(book)
        self.equipment(book)
        self.people(book)
        self.issues(book)
        self.maintenance(book)
        self.reports(book)
        self.refresh()

    def dashboard(self, book):
        self.dash = Tab(book, "Dashboard")
        self.summary = ttk.Label(self.dash.bar, font=("Arial", 13, "bold"))
        self.summary.pack()
        self.dash.reload = lambda: self.dash.load(
            "SELECT created_at, action FROM activity_logs ORDER BY id DESC LIMIT 20")

    def equipment(self, book):
        t = self.eq = Tab(book, "Equipment", ["name", "category", "serial_no",
                                              "purchase_date", "cost", "search"])
        t.reload = lambda: t.load(EQUIPMENT)
        fields = lambda: {k: v for k, v in t.data().items() if k != "search"}
        t.button("Add", lambda: s.add_equipment(fields()), self)
        t.button("Update", lambda: s.update_equipment(t.selected()["id"], fields()), self)
        if self.role == "Admin":
            t.button("Delete", lambda: db.execute(
                "DELETE FROM equipment WHERE id=?", (t.selected()["id"],),
                "Deleted equipment"), self)
        t.button("Search", lambda: t.load(
            EQUIPMENT + " WHERE name LIKE ? OR category LIKE ? OR code LIKE ?",
            [f"%{t.data()['search']}%"] * 3))
        t.button("Show all", t.reload)

    def people(self, book):
        t = self.us = Tab(book, "Students & Staff",
                          ["name", ("role", ["Student", "Staff"]), "department", "contact"])
        t.reload = lambda: t.load(USERS)
        t.button("Add", lambda: s.add_user(t.data()), self)
        t.button("Update", lambda: s.update_user(t.selected()["id"], t.data()), self)
        if self.role == "Admin":
            t.button("Delete", lambda: db.execute(
                "DELETE FROM users WHERE id=? AND password IS NULL",
                (t.selected()["id"],), "Deleted user"), self)
        t.button("Issued to this user", lambda: t.load(
            ISSUES + " WHERE u.id=?", (t.selected()["id"],)))
        t.button("Show all", t.reload)

    def issues(self, book):
        t = self.iss = Tab(book, "Issue & Return", ["code", "user_code", "due_date"])
        t.reload = lambda: t.load(ISSUES + " ORDER BY i.id DESC")
        t.button("Issue", lambda: s.issue(t.data()["code"], t.data()["user_code"],
                                          t.data()["due_date"]), self)
        t.button("Return", lambda: s.return_item(t.data()["code"]), self)
        t.button("Overdue only", lambda: t.load(ISSUES + OVERDUE))
        t.button("Show all", t.reload)

    def maintenance(self, book):
        t = self.mt = Tab(book, "Maintenance", ["code", "description",
                          ("status", ["Reported", "In Repair", "Repaired"]), "cost"])
        # unfinished repairs come first: they need attention
        t.reload = lambda: t.load(
            "SELECT m.id,e.code,e.name,m.description,m.status,m.cost,m.reported_on,"
            "m.repaired_on FROM maintenance m JOIN equipment e ON e.id=m.equipment_id "
            "ORDER BY m.status='Repaired', m.reported_on")
        t.button("Report damage", lambda: s.report_damage(
            t.data()["code"], t.data()["description"]), self)
        t.button("Update repair", lambda: s.update_repair(
            t.selected()["id"], t.data()["status"], t.data()["cost"]), self)

    def reports(self, book):
        t = Tab(book, "Reports", [("report", list(REPORTS))])
        t.button("Show", lambda: t.load(REPORTS[t.data()["report"]]))
        t.button("Export CSV", lambda: self.export(t.shown))
        t.button("Availability chart", self.chart)

    def export(self, rows):
        if not rows:
            raise ValueError("Show a report that has records first")
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if path:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)

    def chart(self):
        rows = db.query("SELECT status, COUNT(*) AS n FROM equipment GROUP BY status")
        if not rows:
            raise ValueError("No equipment yet")
        figure = Figure(figsize=(5, 4))
        figure.add_subplot().pie([r["n"] for r in rows],
                                 labels=[r["status"] for r in rows], autopct="%1.0f%%")
        window = tk.Toplevel(self)
        window.title("Equipment availability")
        FigureCanvasTkAgg(figure, window).get_tk_widget().pack(fill="both", expand=True)

    def refresh(self):
        for tab in (self.dash, self.eq, self.us, self.iss, self.mt):
            tab.reload()
        c = db.query("""SELECT COUNT(*) AS total,
            COALESCE(SUM(status='Available'),0) AS available,
            COALESCE(SUM(status='Issued'),0) AS issued,
            COALESCE(SUM(status='Damaged'),0) AS damaged FROM equipment""")[0]
        overdue = len(db.query(ISSUES + OVERDUE))
        low = [r["category"] for r in db.query(REPORTS["Low availability (under 2)"])]
        self.summary["text"] = (
            f"Total: {c['total']}   Available: {c['available']}   "
            f"Issued / pending returns: {c['issued']}   Damaged: {c['damaged']}   "
            f"Overdue: {overdue}\nLow availability: {', '.join(low) or 'none'}")


if __name__ == "__main__":
    db.initialise()
    LabPulse().mainloop()
