# Sales service (services)
import uuid

from database.connection import get_db

from utils.exceptions import (
    ValidationError,
    InsufficientStockError,
    PaymentError
)


class SalesService:

    def create_order(
        self,
        customer_id,
        items,
        discount=0,
        tax_rate=0.18,
        payment=0
    ):

        if not items:
            raise ValidationError("Order cannot be empty.")

        if discount < 0 or not 0 <= tax_rate <= 1:
            raise ValidationError("Invalid discount or tax.")

        if payment < 0:
            raise PaymentError("Invalid payment amount.")

        with get_db() as conn:

            subtotal = 0
            calculated_items = []

            # Verify customer
            customer = conn.execute(
                "SELECT customer_id FROM customers WHERE customer_id=?",
                (customer_id,)
            ).fetchone()

            if not customer:
                raise ValidationError("Customer does not exist.")

            # Verify products and stock
            for product_id, quantity in items:

                if quantity <= 0:
                    raise ValidationError("Invalid quantity.")

                product = conn.execute(
                    """
                    SELECT product_name, selling_price,
                           stock_quantity
                    FROM products
                    WHERE product_id=?
                    """,
                    (product_id,)
                ).fetchone()

                if not product:
                    raise ValidationError("Product not found.")

                if product["stock_quantity"] < quantity:
                    raise InsufficientStockError(
                        f"Insufficient stock for "
                        f"{product['product_name']}"
                    )

                line_total = product["selling_price"] * quantity

                subtotal += line_total

                calculated_items.append(
                    (
                        product_id,
                        quantity,
                        product["selling_price"],
                        line_total
                    )
                )

            if discount > subtotal:
                raise ValidationError(
                    "Discount cannot exceed subtotal."
                )

            taxable_amount = subtotal - discount
            tax = taxable_amount * tax_rate
            total = taxable_amount + tax

            if payment > total:
                raise PaymentError(
                    "Payment exceeds invoice amount."
                )

            order_number = "ORD-" + uuid.uuid4().hex[:10].upper()
            invoice_number = "INV-" + uuid.uuid4().hex[:10].upper()

            # Create sales order
            cursor = conn.execute(
                """
                INSERT INTO sales_orders (
                    customer_id,
                    order_number,
                    subtotal,
                    discount,
                    tax,
                    total_amount
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    order_number,
                    subtotal,
                    discount,
                    tax,
                    total
                )
            )

            order_id = cursor.lastrowid

            # Insert items and update inventory
            for product_id, quantity, price, line_total in calculated_items:

                conn.execute(
                    """
                    INSERT INTO sales_items (
                        order_id,
                        product_id,
                        quantity,
                        unit_price,
                        total
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        product_id,
                        quantity,
                        price,
                        line_total
                    )
                )

                conn.execute(
                    """
                    UPDATE products
                    SET stock_quantity = stock_quantity - ?
                    WHERE product_id = ?
                    """,
                    (quantity, product_id)
                )

                conn.execute(
                    """
                    INSERT INTO inventory_transactions (
                        product_id,
                        transaction_type,
                        quantity,
                        reference
                    )
                    VALUES (?, 'STOCK_OUT', ?, ?)
                    """,
                    (product_id, quantity, order_number)
                )

            # Generate invoice
            invoice_cursor = conn.execute(
                """
                INSERT INTO invoices (
                    invoice_number,
                    order_id,
                    invoice_amount
                )
                VALUES (?, ?, ?)
                """,
                (invoice_number, order_id, total)
            )

            invoice_id = invoice_cursor.lastrowid

            # Record optional payment
            if payment > 0:

                conn.execute(
                    """
                    INSERT INTO payments (
                        invoice_id,
                        payment_type,
                        amount
                    )
                    VALUES (?, 'CUSTOMER_PAYMENT', ?)
                    """,
                    (invoice_id, payment)
                )

            return {
                "order_id": order_id,
                "order_number": order_number,
                "invoice_number": invoice_number,
                "subtotal": round(subtotal, 2),
                "discount": round(discount, 2),
                "tax": round(tax, 2),
                "total": round(total, 2),
                "paid": round(payment, 2),
                "balance": round(total - payment, 2)
            }

    def record_payment(self, invoice_id, amount):

        if amount <= 0:
            raise PaymentError("Payment must be positive.")

        with get_db() as conn:

            invoice = conn.execute(
                """
                SELECT invoice_amount
                FROM invoices
                WHERE invoice_id=?
                """,
                (invoice_id,)
            ).fetchone()

            if not invoice:
                raise PaymentError("Invoice not found.")

            paid = conn.execute(
                """
                SELECT COALESCE(SUM(amount), 0)
                FROM payments
                WHERE invoice_id=?
                """,
                (invoice_id,)
            ).fetchone()[0]

            if paid + amount > invoice["invoice_amount"]:
                raise PaymentError("Payment exceeds outstanding balance.")

            conn.execute(
                """
                INSERT INTO payments
                (invoice_id, payment_type, amount)
                VALUES (?, 'CUSTOMER_PAYMENT', ?)
                """,
                (invoice_id, amount)
            )