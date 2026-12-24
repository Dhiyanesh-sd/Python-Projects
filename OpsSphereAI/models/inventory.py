class Product:
    def __init__(self, name, price, qty, minimum=5):
        self.name, self.price = name.strip(), float(price)
        self.qty, self.minimum = int(qty), int(minimum)

    def is_valid(self):
        return bool(self.name) and self.price >= 0 and self.qty > 0
