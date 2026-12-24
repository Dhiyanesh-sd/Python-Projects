import sqlite3
from tkinter import messagebox, simpledialog
from utils.exceptions import BusinessError

def safe(action):
    try:
        action()
        return True
    except (BusinessError, sqlite3.Error, ValueError, OSError) as e:
        messagebox.showerror("Error", str(e))

def ask(labels):
    """Ask each field in turn; None if the user cancels."""
    values = []
    for label in labels:
        v = simpledialog.askstring("Input", label, show="*" if "assword" in label else None)
        if v is None:
            return None
        values.append(v)
    return values
