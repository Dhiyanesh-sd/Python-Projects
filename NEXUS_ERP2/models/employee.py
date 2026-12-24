# Employee (models)
from abc import ABC, abstractmethod


class Person(ABC):

    company_name = "NEXUS Technologies"

    def __init__(self, name, email):
        self.name = name
        self.email = email

    @abstractmethod
    def get_details(self):
        pass


class Employee(Person):

    def __init__(
        self, employee_id, name, email, salary=0
    ):
        super().__init__(name, email)

        self.employee_id = employee_id
        self.__salary = float(salary)

    def get_salary(self):
        return self.__salary

    def set_salary(self, salary):

        if salary < 0:
            raise ValueError("Salary cannot be negative.")

        self.__salary = salary

    def get_details(self):

        return {
            "id": self.employee_id,
            "name": self.name,
            "email": self.email,
            "salary": self.__salary
        }

    def __add__(self, other):
        return self.__salary + other.__salary

    def __str__(self):
        return f"{self.employee_id} - {self.name}"


class Manager(Employee):

    def __init__(
        self, employee_id, name, email, salary, department
    ):
        super().__init__(employee_id, name, email, salary)
        self.department = department

    def get_details(self):

        details = super().get_details()
        details["department"] = self.department

        return details


class SalesEmployee(Employee):

    def __init__(
        self, employee_id, name, email, salary, commission=0
    ):
        super().__init__(employee_id, name, email, salary)
        self.commission = commission

    def calculate_salary(self, *args, **kwargs):
        bonus = kwargs.get("bonus", 0)
        return self.get_salary() + self.commission + bonus


class HRManager(Manager):

    def approve_leave(self, employee):
        return f"Leave approved for {employee.name}"