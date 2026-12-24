from functools import reduce

class Line:
    """One invoice line. Lines can be added together."""
    def __init__(self, label, qty, price):
        self.label, self.qty, self.price = label, qty, price
        self.amount = qty * price

    def __add__(self, other):
        return Line("Subtotal", 1, self.amount + other.amount)

def subtotal(lines):
    return reduce(lambda a, b: a + b, lines).amount
