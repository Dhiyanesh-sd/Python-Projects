# Decorators (utils)
from functools import wraps

from utils.exceptions import AuthorizationError


def require_role(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(self, *args, **kwargs):

            if not self.current_user:
                raise AuthorizationError("Login required.")

            if self.current_user["role"] not in allowed_roles:
                raise AuthorizationError(
                    "You do not have permission."
                )

            return function(self, *args, **kwargs)

        return wrapper

    return decorator