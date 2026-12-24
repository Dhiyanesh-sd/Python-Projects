"""Run: python -m unittest"""
import unittest
import services as s
from database.db_setup import init
from database.connection import run

class WorkflowTest(unittest.TestCase):
    def setUp(self):
        init(":memory:")
        self.admin = s.login("admin", "admin123")
        s.add_employee(self.admin, "Ravi", "ravi", "secret1", "Employee", "Support", "20000")
        self.cid = s.add_customer(self.admin, "Acme", "9876543210", "Retail")
        self.tid = s.create_ticket(self.admin, self.cid, "Printer broken", "Critical")
        s.add_stock(self.admin, "Toner", "500", "2", "1")

    def test_full_workflow(self):
        ravi = s.login("ravi", "secret1")
        s.advance_ticket(ravi, self.tid, "Started")
        s.use_stock(ravi, self.tid, 1, "1")
        s.advance_ticket(ravi, self.tid, "Replaced toner")
        inv = s.make_invoice(self.admin, self.tid, "1000", "0", "18")
        s.pay(self.admin, inv, "700")
        self.assertEqual(run("SELECT total,due FROM balances").fetchone(), (1770.0, 1070.0))

    def test_insufficient_stock(self):
        s.advance_ticket(self.admin, self.tid, "Started")
        with self.assertRaises(s.BusinessError):
            s.use_stock(self.admin, self.tid, 1, "5")
        self.assertEqual(run("SELECT stock FROM products").fetchone()[0], 2)

    def test_security_and_duplicates(self):
        with self.assertRaises(s.BusinessError):
            s.login("admin", "wrong")
        with self.assertRaises(s.BusinessError):
            s.pay(s.login("ravi", "secret1"), 1, "10")
        with self.assertRaises(s.BusinessError):
            s.add_customer(self.admin, "Copy", "9876543210", "")
