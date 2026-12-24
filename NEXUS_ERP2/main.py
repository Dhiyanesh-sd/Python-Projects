# Entry point: start the app and show login
from database.setup import initialize_database

from services.auth_service import AuthService
from services.employee_service import EmployeeService
from services.inventory_service import InventoryService
from services.sales_service import SalesService
from services.purchase_service import PurchaseService
from services.finance_service import FinanceService
from services.payroll_service import PayrollService
from services.operations_service import OperationsService

from ui.dashboard import display_dashboard

from database.connection import get_db

from utils.exceptions import ERPException
from utils.logger import log_error
import sqlite3


def register_customer():

    name = input("Customer name: ").strip()
    email = input("Email (optional): ").strip() or None
    phone = input("Phone: ").strip()
    category = input("Category [Regular]: ").strip() or "Regular"
    if not name:
        raise ERPException("Customer name is required.")
    if email and "@" not in email:
        raise ERPException("Enter a valid email address.")

    with get_db() as conn:

        cursor = conn.execute(
            """
            INSERT INTO customers
            (customer_name, email, phone, category)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, phone, category or "Regular")
        )

        print("Customer registered.")
        print("Customer ID:", cursor.lastrowid)


def list_products(inventory_service):
    products = inventory_service.list_products()
    print("\nPRODUCT LIST")
    if not products:
        print("No products found. Choose 'Add Product' to create your first product.")
        return
    for product in products:
        print(
            f"ID: {product['product_id']} | {product['product_name']} | "
            f"Category: {product['category_name'] or 'Uncategorized'} | "
            f"Selling price: ₹{product['selling_price']:.2f} | "
            f"Stock: {product['stock_quantity']} | "
            f"Minimum stock: {product['minimum_stock']} | "
            f"Supplier: {product['supplier_name'] or 'Not assigned'}"
        )


def add_product(inventory_service):
    with get_db() as conn:
        categories = conn.execute(
            "SELECT category_id, category_name FROM categories ORDER BY category_name"
        ).fetchall()
        suppliers = conn.execute(
            "SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name"
        ).fetchall()

    print("\nADD NEW PRODUCT")
    print("Available categories:")
    for row in categories:
        print(f"  {row['category_id']}. {row['category_name']}")
    print("Available suppliers:")
    if suppliers:
        for row in suppliers:
            print(f"  {row['supplier_id']}. {row['supplier_name']}")
    else:
        print("  No suppliers registered. Supplier can be left blank.")

    name = input("Product name: ").strip()
    category_raw = input("Category ID (optional, press Enter to skip): ").strip()
    supplier_raw = input("Supplier ID (optional, press Enter to skip): ").strip()
    purchase_price = input("Purchase price: ").strip()
    selling_price = input("Selling price: ").strip()
    quantity = input("Opening stock quantity: ").strip()
    minimum_stock = input("Minimum stock alert level [5]: ").strip() or "5"

    product_id = inventory_service.add_product(
        name=name,
        category_id=category_raw or None,
        supplier_id=supplier_raw or None,
        purchase_price=purchase_price,
        selling_price=selling_price,
        quantity=quantity,
        minimum_stock=minimum_stock
    )
    print(f"\nProduct added successfully. Product ID: {product_id}")


def create_sale(sales_service):

    customer_id = int(input("Customer ID: "))

    items = []

    while True:

        product_id = input("Product ID (Enter to finish): ")

        if not product_id:
            break

        quantity = int(input("Quantity: "))

        items.append(
            (int(product_id), quantity)
        )

    discount = float(input("Discount amount: "))
    payment = float(input("Initial payment: "))

    result = sales_service.create_order(
        customer_id,
        items,
        discount=discount,
        payment=payment
    )

    print("\nINVOICE GENERATED")

    for key, value in result.items():
        print(f"{key}: {value}")


def add_employee(employee_service):

    # Show valid department IDs before asking the user to choose one.
    with get_db() as conn:
        departments = conn.execute(
            "SELECT department_id, department_name FROM departments ORDER BY department_id"
        ).fetchall()

    print("\nAVAILABLE DEPARTMENTS")
    for department in departments:
        print(f"{department['department_id']}. {department['department_name']}")

    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    email = input("Email: ").strip()
    department_id = int(input("Department ID (choose from above): "))
    designation = input("Designation: ")
    salary = float(input("Salary: "))

    code = employee_service.add_employee(
        first_name,
        last_name,
        email,
        department_id,
        designation,
        salary
    )

    print("Employee registered:", code)


def main():

    try:
        initialize_database()
    except Exception as error:
        log_error(f"Startup/database initialization failed: {type(error).__name__}: {error}")
        print("NEXUS ERP could not start because the database could not be initialized.")
        print("Check database/database file permissions and reports/nexus_activity.log.")
        return

    auth = AuthService()

    print("\nWELCOME TO NEXUS ERP")

    while True:

        try:

            username = input("Username: ")
            password = input("Password: ")

            user = auth.login(username, password)

            print("\nLogin successful!")
            print("Welcome:", user["username"])
            print("Role:", user["role"])

            break

        except ERPException as error:
            print("Login failed:", error)
        except (EOFError, KeyboardInterrupt):
            print("\nLogin cancelled.")
            return
        except sqlite3.Error as error:
            log_error(f"Login database error: {error}")
            print("Login is temporarily unavailable because of a database error.")
            return
        except Exception as error:
            log_error(f"Unexpected login error: {type(error).__name__}: {error}")
            print("Unable to complete login. Check reports/nexus_activity.log.")
            return

    employee_service = EmployeeService(auth)
    inventory_service = InventoryService(auth)
    sales_service = SalesService()
    purchase_service = PurchaseService()
    finance_service = FinanceService()
    payroll_service = PayrollService()
    operations = OperationsService()

    while True:

        try:

            print("\n========== NEXUS ERP ==========")
            print("1. Dashboard")
            print("2. Register Employee")
            print("3. Register Customer")
            print("4. View Products")
            print("5. Add Product")
            print("6. Create Sales Order")
            print("7. View Low Stock")
            print("8. Finance Report")
            print("9. Generate Payroll")
            print("10. Register Supplier")
            print("11. Record Attendance")
            print("12. Apply / Review Leave")
            print("13. Project & Task Management")
            print("14. Project Budget Report")
            print("15. Record Business Expense")
            print("16. Logout")
            print("17. Create Purchase Order")
            print("18. Receive Purchase Order")
            print("19. Record Invoice Payment")
            print("0. Exit")

            choice = input("Enter choice: ")

            if choice == "1":

                display_dashboard()

            elif choice == "2":

                add_employee(employee_service)

            elif choice == "3":

                register_customer()

            elif choice == "4":
                list_products(inventory_service)

            elif choice == "5":
                add_product(inventory_service)

            elif choice == "6":
                create_sale(sales_service)

            elif choice == "7":
                products = inventory_service.get_low_stock()

                for product in products:
                    print(dict(product))

            elif choice == "8":
                report = finance_service.get_profit_loss()

                for key, value in report.items():
                    print(key, ":", round(value, 2))

            elif choice == "9":
                year = int(input("Year: "))
                month = int(input("Month: "))

                results = payroll_service.generate_payroll(
                    year, month
                )

                for item in results:
                    print(item)

            elif choice == "10":
                supplier_id = operations.add_supplier(
                    input("Supplier name: ").strip(),
                    input("Email (optional): ").strip(),
                    input("Phone: ").strip(),
                    input("Address: ").strip()
                )
                print("Supplier registered. ID:", supplier_id)

            elif choice == "11":
                operations.record_attendance(
                    int(input("Employee ID: ")),
                    input("Date (YYYY-MM-DD): ").strip(),
                    input("Status (Present/Absent/Late/Leave): ").strip().title()
                )
                print("Attendance saved.")

            elif choice == "12":
                action = input("1. Apply leave  2. Review pending leave: ").strip()
                if action == "1":
                    leave_id = operations.apply_leave(
                        int(input("Employee ID: ")),
                        input("Start date (YYYY-MM-DD): ").strip(),
                        input("End date (YYYY-MM-DD): ").strip(),
                        input("Reason: ").strip()
                    )
                    print("Leave request submitted. ID:", leave_id)
                elif action == "2":
                    operations.review_leave(
                        int(input("Leave request ID: ")),
                        input("Decision (Approved/Rejected): ").strip().title()
                    )
                    print("Leave request updated.")
                else:
                    print("Invalid selection.")

            elif choice == "13":
                action = input("1. Create project  2. Assign employee  3. Add task  4. Update task status: ").strip()
                if action == "1":
                    project_id = operations.create_project(
                        input("Project name: "), input("Budget: "),
                        input("Start date (YYYY-MM-DD, optional): "),
                        input("End date (YYYY-MM-DD, optional): ")
                    )
                    print("Project created. ID:", project_id)
                elif action == "2":
                    operations.assign_employee(int(input("Project ID: ")), int(input("Employee ID: ")))
                    print("Employee assigned.")
                elif action == "3":
                    task_id = operations.add_task(
                        int(input("Project ID: ")), input("Task name: "),
                        int(input("Employee ID (0 for unassigned): ")) or None,
                        input("Deadline (YYYY-MM-DD, optional): "),
                        input("Priority (Low/Medium/High/Critical): ").title() or "Medium"
                    )
                    print("Task created. ID:", task_id)
                elif action == "4":
                    operations.update_task_status(
                        int(input("Task ID: ")), input("Status (Pending/In Progress/Completed/Blocked): ").title()
                    )
                    print("Task status updated.")
                else:
                    print("Invalid selection.")

            elif choice == "14":
                for project in operations.project_report():
                    print(dict(project))

            elif choice == "15":
                expense_id = operations.add_expense(
                    input("Expense description: "), input("Amount: "),
                    int(input("Project ID (0 for general expense): ")) or None
                )
                print("Expense recorded. ID:", expense_id)

            elif choice == "16":
                auth.logout()
                print("Logged out.")
                return main()

            elif choice == "17":
                suppliers = operations.list_suppliers()
                if not suppliers:
                    print("No suppliers registered. Register a supplier first (option 10).")
                    continue
                print("SUPPLIERS")
                for supplier in suppliers:
                    print(f"{supplier['supplier_id']}. {supplier['supplier_name']}")
                supplier_id = int(input("Supplier ID: "))
                items = []
                while True:
                    product_raw = input("Product ID (Enter to finish): ").strip()
                    if not product_raw:
                        break
                    quantity = int(input("Quantity: "))
                    items.append((int(product_raw), quantity))
                order_number = purchase_service.create_purchase_order(supplier_id, items)
                print("Purchase order created:", order_number)

            elif choice == "18":
                purchase_id = int(input("Purchase order ID: "))
                purchase_service.receive_purchase(purchase_id)
                print("Purchase received and stock updated.")

            elif choice == "19":
                invoice_id = int(input("Invoice ID: "))
                amount = float(input("Payment amount: "))
                sales_service.record_payment(invoice_id, amount)
                print("Payment recorded successfully.")

            elif choice == "0":

                auth.logout()
                print("Thank you for using NEXUS ERP.")
                break

            else:

                print("Invalid choice.")

        except ERPException as error:

            print("Business Error:", error)

        except ValueError:
            print("Invalid input. Please enter a valid number where required and try again.")

        except sqlite3.IntegrityError as error:
            log_error(f"Database integrity error: {error}")
            print("Could not save this record because it conflicts with existing data or a required linked record is missing.")
            print("Check the selected IDs and required fields, then try again.")

        except sqlite3.OperationalError as error:
            log_error(f"Database operation error: {error}")
            print("The database could not complete this operation. Check that the database is available and not locked, then retry.")

        except (EOFError, KeyboardInterrupt):
            print("\nOperation cancelled. Returning to the menu.")

        except Exception as error:
            log_error(f"Unhandled application error: {type(error).__name__}: {error}")
            print("Something went wrong while processing this request. No partial database changes were saved. Please retry or check reports/nexus_activity.log.")


if __name__ == "__main__":
    main()