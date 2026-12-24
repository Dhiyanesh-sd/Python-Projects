# Exceptions (utils)
class ERPException(Exception):
    """Base exception for ERP application."""
    pass


class ValidationError(ERPException):
    pass


class AuthenticationError(ERPException):
    pass


class AuthorizationError(ERPException):
    pass


class InsufficientStockError(ERPException):
    pass


class DuplicateRecordError(ERPException):
    pass


class PaymentError(ERPException):
    pass


class BudgetExceededError(ERPException):
    pass