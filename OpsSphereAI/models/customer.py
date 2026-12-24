from utils.validators import valid_phone

class Customer:
    def __init__(self, name, phone, kind="General"):
        self.name, self.phone, self.kind = name.strip(), phone, kind or "General"

    def is_valid(self):
        return bool(self.name) and valid_phone(self.phone)
