# Validators (utils)
import re

from utils.exceptions import ValidationError


def validate_email(email):
    pattern = r"^[\w.-]+@[\w.-]+\.\w+$"

    if not re.match(pattern, email):
        raise ValidationError("Invalid email address.")

    return True


def validate_phone(phone):
    if not phone.isdigit() or len(phone) < 10:
        raise ValidationError("Invalid phone number.")

    return True


def validate_amount(amount):
    try:
        amount = float(amount)

        if amount < 0:
            raise ValidationError("Amount cannot be negative.")

        return amount

    except ValueError:
        raise ValidationError("Invalid amount.")


def validate_quantity(quantity):
    try:
        quantity = int(quantity)

        if quantity <= 0:
            raise ValidationError("Quantity must be positive.")

        return quantity

    except ValueError:
        raise ValidationError("Invalid quantity.")