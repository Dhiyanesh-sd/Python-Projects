# Finance service (services)
from database.connection import get_db


class FinanceService:

    def get_revenue(self):

        with get_db() as conn:

            result = conn.execute(
                """
                SELECT COALESCE(SUM(total_amount), 0)
                FROM sales_orders
                WHERE status != 'Cancelled'
                """
            ).fetchone()

            return result[0]

    def get_customer_outstanding(self):

        with get_db() as conn:

            return conn.execute(
                """
                SELECT
                    i.invoice_number,
                    c.customer_name,
                    i.invoice_amount,
                    COALESCE(SUM(p.amount), 0) AS paid,
                    i.invoice_amount -
                    COALESCE(SUM(p.amount), 0) AS outstanding
                FROM invoices i
                JOIN sales_orders s ON i.order_id=s.order_id
                JOIN customers c ON s.customer_id=c.customer_id
                LEFT JOIN payments p ON i.invoice_id=p.invoice_id
                GROUP BY i.invoice_id
                HAVING outstanding > 0
                ORDER BY outstanding DESC
                """
            ).fetchall()

    def get_profit_loss(self):

        with get_db() as conn:

            revenue = conn.execute(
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

            expenses = conn.execute(
                """
                SELECT COALESCE(SUM(amount), 0)
                FROM expenses
                """
            ).fetchone()[0]

            profit = revenue - purchases - expenses

            return {
                "revenue": revenue,
                "purchases": purchases,
                "expenses": expenses,
                "profit": profit
            }