"""Isolated automated tests: never write into the bundled demonstration database."""
import os
import tempfile
import unittest

import database.connection as db_connection
from database.setup import initialize_database
from services.auth_service import AuthService
from services.sales_service import SalesService
from services.finance_service import FinanceService
from services.inventory_service import InventoryService
from services.operations_service import OperationsService
from utils.exceptions import (
    AuthenticationError, InsufficientStockError, PaymentError, ValidationError
)


class TestNexusERP(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db_connection.DATABASE_PATH
        db_connection.DATABASE_PATH = os.path.join(self.temp_dir.name, "test_nexus.db")
        initialize_database()
        self.auth = AuthService()
        self.auth.login("admin", "Admin@123")
        self.sales = SalesService()
        self.finance = FinanceService()
        self.inventory = InventoryService(self.auth)
        self.operations = OperationsService()
        with db_connection.get_db() as conn:
            self.customer_id = conn.execute(
                "INSERT INTO customers(customer_name,email) VALUES(?,?)",
                ("Test Customer", "test@example.com")).lastrowid
        self.product_id = self.inventory.add_product(
            "Test Product", None, None, 10, 20, 3, 1)

    def tearDown(self):
        self.auth.logout()
        db_connection.DATABASE_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_invalid_login(self):
        with self.assertRaises(AuthenticationError):
            AuthService().login("wrong_user", "wrong_password")

    def test_invalid_payment(self):
        with self.assertRaises(PaymentError):
            self.sales.record_payment(999999, -100)

    def test_insufficient_stock(self):
        with self.assertRaises(InsufficientStockError):
            self.sales.create_order(self.customer_id, [(self.product_id, 999999)])

    def test_sales_reduces_stock_and_creates_invoice(self):
        result = self.sales.create_order(self.customer_id, [(self.product_id, 2)], payment=10)
        self.assertIn("invoice_number", result)
        with db_connection.get_db() as conn:
            stock = conn.execute("SELECT stock_quantity FROM products WHERE product_id=?", (self.product_id,)).fetchone()[0]
            invoice_count = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
        self.assertEqual(stock, 1)
        self.assertEqual(invoice_count, 1)

    def test_failed_sale_does_not_change_stock_or_create_order(self):
        with self.assertRaises(InsufficientStockError):
            self.sales.create_order(self.customer_id, [(self.product_id, 99)])
        with db_connection.get_db() as conn:
            stock = conn.execute("SELECT stock_quantity FROM products WHERE product_id=?", (self.product_id,)).fetchone()[0]
            count = conn.execute("SELECT COUNT(*) FROM sales_orders").fetchone()[0]
        self.assertEqual(stock, 3)
        self.assertEqual(count, 0)

    def test_finance_report_shape(self):
        report = self.finance.get_profit_loss()
        self.assertTrue({"revenue", "expenses", "profit"}.issubset(report))

    def test_attendance_and_project_workflow(self):
        with db_connection.get_db() as conn:
            dept = conn.execute("SELECT department_id FROM departments LIMIT 1").fetchone()[0]
            conn.execute("INSERT INTO employees(employee_code,first_name,last_name,email,department_id,salary) VALUES('T001','Test','User','emp@example.com',?,1000)", (dept,))
            employee_id = conn.execute("SELECT employee_id FROM employees WHERE employee_code='T001'").fetchone()[0]
        self.operations.record_attendance(employee_id, "2026-01-05", "Present")
        project_id = self.operations.create_project("Test Project", 5000)
        task_id = self.operations.add_task(project_id, "Test task", employee_id)
        self.operations.update_task_status(task_id, "Completed")
        self.operations.add_expense("Test expense", 250, project_id)
        report = self.operations.project_report()[0]
        self.assertEqual(report["expenses"], 250)
        self.assertEqual(report["completed_tasks"], 1)

    def test_purchase_order_receipt_updates_stock(self):
        from services.purchase_service import PurchaseService
        supplier_id = self.operations.add_supplier("Test Supplier", "supplier@example.com")
        purchase = PurchaseService()
        order_number = purchase.create_purchase_order(supplier_id, [(self.product_id, 4)])
        self.assertTrue(order_number.startswith("PO-"))
        with db_connection.get_db() as conn:
            purchase_id = conn.execute("SELECT purchase_id FROM purchase_orders WHERE order_number=?", (order_number,)).fetchone()[0]
        purchase.receive_purchase(purchase_id)
        with db_connection.get_db() as conn:
            stock = conn.execute("SELECT stock_quantity FROM products WHERE product_id=?", (self.product_id,)).fetchone()[0]
        self.assertEqual(stock, 7)

    def test_leave_request_approval(self):
        with db_connection.get_db() as conn:
            dept = conn.execute("SELECT department_id FROM departments LIMIT 1").fetchone()[0]
            conn.execute("INSERT INTO employees(employee_code,first_name,last_name,email,department_id,salary) VALUES('L001','Leave','User','leave@example.com',?,1000)", (dept,))
            employee_id = conn.execute("SELECT employee_id FROM employees WHERE employee_code='L001'").fetchone()[0]
        leave_id = self.operations.apply_leave(employee_id, "2026-02-01", "2026-02-03", "Personal")
        self.operations.review_leave(leave_id, "Approved")
        with db_connection.get_db() as conn:
            status = conn.execute("SELECT status FROM leave_requests WHERE leave_id=?", (leave_id,)).fetchone()[0]
        self.assertEqual(status, "Approved")

    def test_invalid_project_budget(self):
        with self.assertRaises(ValidationError):
            self.operations.create_project("Bad Project", -1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
