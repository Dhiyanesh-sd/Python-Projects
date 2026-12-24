# Inventory service (services)
import math

from database.connection import get_db

from utils.decorators import require_role
from utils.exceptions import (
    ValidationError,
    InsufficientStockError
)


class InventoryService:

    def __init__(self, auth_service):
        self.auth = auth_service
        self.current_user = auth_service.current_user

    @require_role("Admin", "Finance Manager", "Sales Manager")
    def add_product(
        self,
        name,
        category_id,
        supplier_id,
        purchase_price,
        selling_price,
        quantity,
        minimum_stock=5
    ):

        name = str(name or "").strip()
        if not name:
            raise ValidationError("Product name is required.")

        try:
            purchase_price = float(purchase_price)
            selling_price = float(selling_price)
            quantity = int(quantity)
            minimum_stock = int(minimum_stock)
            category_id = int(category_id) if category_id not in (None, "") else None
            supplier_id = int(supplier_id) if supplier_id not in (None, "") else None
        except (TypeError, ValueError):
            raise ValidationError("Enter valid numeric values for prices, stock and IDs.")

        if not all(math.isfinite(value) for value in (purchase_price, selling_price)):
            raise ValidationError("Product prices must be valid finite numbers.")
        if purchase_price < 0 or selling_price < 0:
            raise ValidationError("Product prices cannot be negative.")
        if quantity < 0 or minimum_stock < 0:
            raise ValidationError("Stock quantity and minimum stock cannot be negative.")

        with get_db() as conn:
            if category_id is not None and not conn.execute(
                "SELECT 1 FROM categories WHERE category_id=?", (category_id,)
            ).fetchone():
                raise ValidationError("Selected category does not exist. Choose a listed category.")
            if supplier_id is not None and not conn.execute(
                "SELECT 1 FROM suppliers WHERE supplier_id=?", (supplier_id,)
            ).fetchone():
                raise ValidationError("Selected supplier does not exist. Choose a listed supplier or leave it blank.")

            duplicate = conn.execute(
                "SELECT 1 FROM products WHERE lower(product_name)=lower(?)", (name,)
            ).fetchone()
            if duplicate:
                raise ValidationError("A product with this name already exists.")

            cursor = conn.execute(
                """
                INSERT INTO products (
                    product_name,
                    category_id,
                    supplier_id,
                    purchase_price,
                    selling_price,
                    stock_quantity,
                    minimum_stock
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    category_id,
                    supplier_id,
                    purchase_price,
                    selling_price,
                    quantity,
                    minimum_stock
                )
            )

            product_id = cursor.lastrowid

            if quantity > 0:
                conn.execute(
                    """
                    INSERT INTO inventory_transactions
                    (product_id, transaction_type, quantity, reference)
                    VALUES (?, 'STOCK_IN', ?, 'INITIAL STOCK')
                    """,
                    (product_id, quantity)
                )

        return product_id

    def list_products(self):
        with get_db() as conn:
            return conn.execute(
                """
                SELECT p.product_id, p.product_name, p.purchase_price,
                       p.selling_price, p.stock_quantity, p.minimum_stock,
                       c.category_name, s.supplier_name
                FROM products p
                LEFT JOIN categories c ON c.category_id = p.category_id
                LEFT JOIN suppliers s ON s.supplier_id = p.supplier_id
                ORDER BY p.product_name
                """
            ).fetchall()

    def stock_in(self, product_id, quantity):

        if quantity <= 0:
            raise ValidationError("Quantity must be positive.")

        with get_db() as conn:

            cursor = conn.execute(
                """
                UPDATE products
                SET stock_quantity = stock_quantity + ?
                WHERE product_id = ?
                """,
                (quantity, product_id)
            )

            if cursor.rowcount == 0:
                raise ValidationError("Product not found.")

            conn.execute(
                """
                INSERT INTO inventory_transactions
                (product_id, transaction_type, quantity)
                VALUES (?, 'STOCK_IN', ?)
                """,
                (product_id, quantity)
            )

    def get_low_stock(self):

        with get_db() as conn:

            return conn.execute(
                "SELECT * FROM low_stock_products"
            ).fetchall()

    def get_inventory_value(self):

        with get_db() as conn:

            result = conn.execute(
                """
                SELECT SUM(stock_quantity * purchase_price)
                AS inventory_value
                FROM products
                """
            ).fetchone()

            return result["inventory_value"] or 0