import sqlite3
from tkinter import messagebox
from database.db_setup import init
from ui.app import App

if __name__ == "__main__":
    try:
        init()
        App()
    except sqlite3.Error as e:
        messagebox.showerror("Database error", str(e))
