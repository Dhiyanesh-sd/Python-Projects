from abc import ABC, abstractmethod

class User(ABC):
    def __init__(self, uid, name):
        self.id, self.name = uid, name

    @abstractmethod
    def tabs(self):
        """Screens this role can see."""

class Admin(User):
    def tabs(self):
        return ["Customers", "Staff", "Tickets", "Inventory", "Billing", "Alerts", "Logs"]

class Manager(Admin):
    def tabs(self):
        return [t for t in super().tabs() if t != "Logs"]

class Employee(User):
    def tabs(self):
        return ["Tickets", "Alerts"]

class InventoryManager(User):
    def tabs(self):
        return ["Inventory", "Alerts"]

ROLES = {"Admin": Admin, "Manager": Manager, "Employee": Employee, "Inventory Manager": InventoryManager}
