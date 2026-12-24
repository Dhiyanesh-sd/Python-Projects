# Dashboard (ui)
from database.connection import get_db


def display_dashboard():

    with get_db() as conn:

        employees = conn.execute(
            "SELECT COUNT(*) FROM employees"
        ).fetchone()[0]

        customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        products = conn.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        sales = conn.execute(
            """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales_orders
            WHERE status != 'Cancelled'
            """
        ).fetchone()[0]

        purchases = conn.execute(
            """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchase_orders
            WHERE status='Received'
            """
        ).fetchone()[0]

        stock_value = conn.execute(
            """
            SELECT COALESCE(
                SUM(stock_quantity * purchase_price), 0
            )
            FROM products
            """
        ).fetchone()[0]

    print("\n" + "=" * 55)
    print("             NEXUS ERP DASHBOARD")
    print("=" * 55)

    print(f"Total Employees     : {employees}")
    print(f"Total Customers     : {customers}")
    print(f"Total Products      : {products}")
    print(f"Total Sales         : ₹{sales:,.2f}")
    print(f"Total Purchases     : ₹{purchases:,.2f}")
    print(f"Inventory Value     : ₹{stock_value:,.2f}")

    print("=" * 55)