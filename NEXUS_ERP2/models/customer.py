# Customer (models)
class Customer:

    customer_count = 0

    def __init__(
        self,
        name,
        email,
        phone,
        category="Regular"
    ):

        self.name = name.strip()
        self.email = email.strip().lower()
        self.phone = phone
        self.category = category

        Customer.customer_count += 1

    def get_details(self):

        return {
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "category": self.category
        }

    def __str__(self):
        return f"{self.name} ({self.category})"