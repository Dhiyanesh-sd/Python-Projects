import tkinter as tk
from tkinter import ttk, filedialog
import services as s
from database.connection import run
from ui.dashboard import show_dashboard
from ui.customers import CUSTOMERS
from ui.employees import STAFF
from ui.tickets import TICKETS
from ui.inventory import INVENTORY
from ui.billing import BILLING
from ui.reports import ALERTS, LOGS
from utils.helpers import safe, ask

TABS = {"Customers": CUSTOMERS, "Staff": STAFF, "Tickets": TICKETS, "Inventory": INVENTORY,
        "Billing": BILLING, "Alerts": ALERTS, "Logs": LOGS}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("OpsSphere AI")
        self.geometry("1000x550")
        self.withdraw()
        while True:
            values = ask(["Username", "Password"])
            if values is None:
                self.destroy()
                return
            if safe(lambda: setattr(self, "user", s.login(*values))):
                break
        self.deiconify()
        self.build()
        self.mainloop()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Logout", command=self.logout).pack(side="right")
        ttk.Button(top, text="Change password", command=self.password).pack(side="right")
        if self.user.tabs()[0] == "Customers":  # Admin and Manager
            ttk.Button(top, text="Dashboard", command=show_dashboard).pack(side="left")
            ttk.Button(top, text="Import customers", command=self.import_csv).pack(side="left")
            ttk.Button(top, text="Backup", command=self.backup).pack(side="left")
        book = ttk.Notebook(self)
        book.pack(fill="both", expand=True)
        self.tables = []
        for name in self.user.tabs():
            sql, buttons = TABS[name]
            args = (self.user.id,) if "?" in sql else ()
            frame = ttk.Frame(book)
            book.add(frame, text=name)
            bar = ttk.Frame(frame)
            bar.pack(fill="x")
            for text, func, fields in buttons:
                ttk.Button(bar, text=text, command=lambda f=func, x=fields: self.do(f, x)).pack(side="left")
            ttk.Button(bar, text="Export CSV", command=lambda q=sql, a=args: self.export(q, a)).pack(side="right")
            search = tk.StringVar()
            ttk.Entry(bar, textvariable=search).pack(side="right")
            ttk.Label(bar, text="Search").pack(side="right")
            tree = ttk.Treeview(frame, show="headings")
            tree.pack(fill="both", expand=True)
            self.tables.append((tree, sql, args, search))
            search.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def refresh(self):
        for tree, sql, args, search in self.tables:
            cursor = run(sql, *args)
            columns = [c[0] for c in cursor.description]
            tree.config(columns=columns)
            for c in columns:
                tree.heading(c, text=c)
                tree.column(c, width=100)
            tree.delete(*tree.get_children())
            word = search.get().lower()
            for row in filter(lambda r: word in " ".join(map(str, r)).lower(), cursor):
                tree.insert("", "end", values=row)

    def do(self, func, fields):
        values = ask(fields)
        if values is not None and safe(lambda: func(self.user, *values)):
            self.refresh()

    def export(self, sql, args):
        path = filedialog.asksaveasfilename(defaultextension=".csv")
        if path:
            safe(lambda: s.export_csv(sql, args, path))

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if path and safe(lambda: s.import_customers(self.user, path)):
            self.refresh()

    def backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".db")
        if path:
            safe(lambda: s.backup(path))

    def password(self):
        values = ask(["Old password", "New password"])
        if values:
            safe(lambda: s.change_password(self.user, *values))

    def logout(self):
        self.destroy()
        App()
