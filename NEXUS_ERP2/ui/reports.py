# Reports (ui)
import matplotlib.pyplot as plt

from database.connection import get_db


def top_five_customers():

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                c.customer_name,
                SUM(s.total_amount) AS spending
            FROM customers c
            JOIN sales_orders s
            ON c.customer_id = s.customer_id
            GROUP BY c.customer_id
            ORDER BY spending DESC
            LIMIT 5
            """
        ).fetchall()

    for row in rows:
        print(row["customer_name"], row["spending"])


def department_performance():

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                d.department_name,
                COUNT(e.employee_id) AS employees,
                AVG(e.performance) AS average_performance
            FROM departments d
            LEFT JOIN employees e
            ON d.department_id = e.department_id
            GROUP BY d.department_id
            ORDER BY average_performance DESC
            """
        ).fetchall()

    for row in rows:
        print(dict(row))


def monthly_sales():

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                strftime('%Y-%m', order_date) AS month,
                SUM(total_amount) AS revenue
            FROM sales_orders
            WHERE status != 'Cancelled'
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

    months = [row["month"] for row in rows]
    revenue = [row["revenue"] for row in rows]

    plt.figure(figsize=(10, 5))

    plt.plot(
        months,
        revenue,
        marker="o",
        color="blue"
    )

    plt.title("Monthly Sales Revenue")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.grid(True)

    plt.tight_layout()
    plt.savefig("reports/monthly_sales.png")
    plt.show()


def product_stock_chart():

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT product_name, stock_quantity
            FROM products
            ORDER BY stock_quantity DESC
            LIMIT 10
            """
        ).fetchall()

    names = [row["product_name"] for row in rows]
    quantities = [row["stock_quantity"] for row in rows]

    plt.figure(figsize=(10, 5))

    plt.bar(names, quantities, color="orange")

    plt.title("Product Inventory")
    plt.xlabel("Products")
    plt.ylabel("Available Stock")

    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("reports/inventory_chart.png")
    plt.show()