"""A reusable tab: input form + buttons + table."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import database as db


class Tab(ttk.Frame):
    def __init__(self, book, title, fields=()):
        super().__init__(book, padding=10)
        book.add(self, text=title)
        self.vars, self.rows, self.shown, self.reload = {}, {}, [], None
        form = ttk.Frame(self)
        form.pack(fill="x")
        for n, field in enumerate(fields):
            name, options = field if isinstance(field, tuple) else (field, None)
            var = tk.StringVar(value=options[0] if options else "")
            ttk.Label(form, text=name.replace("_", " ").title()).grid(row=n // 3, column=n % 3 * 2, padx=4, pady=3)
            box = (ttk.Combobox(form, textvariable=var, values=options, state="readonly")
                   if options else ttk.Entry(form, textvariable=var))
            box.grid(row=n // 3, column=n % 3 * 2 + 1)
            self.vars[name] = var
        self.bar = ttk.Frame(self)
        self.bar.pack(fill="x", pady=6)
        self.tree = ttk.Treeview(self, show="headings")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.fill_form)

    def data(self):
        return {k: v.get().strip() for k, v in self.vars.items()}

    def button(self, text, command, app=None):
        """Pass app when the action changes data, so all screens refresh."""
        def safe():
            try:
                command()
                if app:
                    app.refresh()
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("LabPulse", str(error))
        ttk.Button(self.bar, text=text, command=safe).pack(side="left", padx=3)

    def load(self, sql, params=()):
        self.shown = [dict(r) for r in db.query(sql, params)]
        self.tree.delete(*self.tree.get_children())
        self.rows = {}
        cols = list(self.shown[0]) if self.shown else ["no_records"]
        self.tree["columns"] = cols
        for c in cols:
            self.tree.heading(c, text=c.replace("_", " ").title())
            self.tree.column(c, width=110)
        for r in self.shown:
            values = ["" if v is None else v for v in r.values()]
            self.rows[self.tree.insert("", "end", values=values)] = r

    def selected(self):
        if not self.tree.selection():
            raise ValueError("Select a row in the table first")
        return self.rows[self.tree.selection()[0]]

    def fill_form(self, event=None):
        if self.tree.selection():
            for key, value in self.selected().items():
                if key in self.vars:
                    self.vars[key].set(value)
