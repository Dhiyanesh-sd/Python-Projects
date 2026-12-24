# Product (models)
class Product:

    def __init__(
        self,
        product_id,
        name,
        price,
        quantity=0
    ):

        self.product_id = product_id
        self.name = name
        self.price = float(price)
        self.quantity = int(quantity)

    def calculate_value(self):
        return self.price * self.quantity

    def __str__(self):
        return (
            f"{self.name} | Price: {self.price} | "
            f"Stock: {self.quantity}"
        )