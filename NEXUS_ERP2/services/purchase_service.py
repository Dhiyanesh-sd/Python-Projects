# Purchase service (services)
import uuid

from database.connection import get_db

from utils.exceptions import ValidationError


class PurchaseService:

    def create_purchase_order(self, supplier_id, items):

        if not items:
            raise ValidationError("Purchase order is empty.")

        with get_db() as conn:

            supplier = conn.execute(
                "SELECT supplier_id FROM suppliers WHERE supplier_id=?",
                (supplier_id,)
            ).fetchone()

            if not supplier:
                raise ValidationError("Supplier not found.")

            order_number = (
                "PO-" + uuid.uuid4().hex[:10].upper()
            )

            cursor = conn.execute(
                """
                INSERT INTO purchase_orders
                (supplier_id, order_number, status)
                VALUES (?, ?, 'Pending')
                """,
                (supplier_id, order_number)
            )

            purchase_id = cursor.lastrowid

            total = 0

            for product_id, quantity in items:

                if quantity <= 0:
                    raise ValidationError("Invalid quantity.")

                product = conn.execute(
                    """
                    SELECT purchase_price
                    FROM products
                    WHERE product_id=?
                    """,
                    (product_id,)
                ).fetchone()

                if not product:
                    raise ValidationError("Product not found.")

                price = product["purchase_price"]
                total += price * quantity

                conn.execute(
                    """
                    INSERT INTO purchase_items
                    (purchase_id, product_id, quantity, unit_price)
                    VALUES (?, ?, ?, ?)
                    """,
                    (purchase_id, product_id, quantity, price)
                )

            conn.execute(
                """
                UPDATE purchase_orders
                SET total_amount=?
                WHERE purchase_id=?
                """,
                (total, purchase_id)
            )

            return order_number

    def receive_purchase(self, purchase_id):

        with get_db() as conn:

            order = conn.execute(
                """
                SELECT status FROM purchase_orders
                WHERE purchase_id=?
                """,
                (purchase_id,)
            ).fetchone()

            if not order:
                raise ValidationError("Purchase order not found.")

            if order["status"] != "Pending":
                raise ValidationError(
                    "Only pending orders can be received."
                )

            items = conn.execute(
                """
                SELECT product_id, quantity
                FROM purchase_items
                WHERE purchase_id=?
                """,
                (purchase_id,)
            ).fetchall()

            for item in items:

                conn.execute(
                    """
                    UPDATE products
                    SET stock_quantity = stock_quantity + ?
                    WHERE product_id=?
                    """,
                    (item["quantity"], item["product_id"])
                )

                conn.execute(
                    """
                    INSERT INTO inventory_transactions
                    (product_id, transaction_type, quantity, reference)
                    VALUES (?, 'STOCK_IN', ?, ?)
                    """,
                    (
                        item["product_id"],
                        item["quantity"],
                        f"PURCHASE-{purchase_id}"
                    )
                )

            conn.execute(
                """
                UPDATE purchase_orders
                SET status='Received'
                WHERE purchase_id=?
                """,
                (purchase_id,)
            )