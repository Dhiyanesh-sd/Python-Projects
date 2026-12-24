# Auth service (services)
import hashlib

from database.connection import get_db
from utils.exceptions import AuthenticationError
from utils.logger import log_activity


class AuthService:

    def __init__(self):
        self.current_user = None

    @staticmethod
    def hash_password(password):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            b"nexus_erp_salt",
            200000
        ).hex()

    def login(self, username, password):

        with get_db() as conn:

            user = conn.execute(
                """
                SELECT u.user_id, u.username,
                       u.password_hash, r.role_name
                FROM users u
                JOIN roles r ON u.role_id = r.role_id
                WHERE u.username = ? AND u.is_active = 1
                """,
                (username,)
            ).fetchone()

            if not user:
                raise AuthenticationError("Invalid credentials.")

            if user["password_hash"] != self.hash_password(password):
                raise AuthenticationError("Invalid credentials.")

            self.current_user = {
                "user_id": user["user_id"],
                "username": user["username"],
                "role": user["role_name"]
            }

            conn.execute(
                """
                INSERT INTO activity_logs
                (user_id, action, details)
                VALUES (?, ?, ?)
                """,
                (
                    user["user_id"],
                    "LOGIN",
                    "Successful login"
                )
            )

        log_activity(f"User {username} logged in.")

        return self.current_user

    def logout(self):

        if self.current_user:
            log_activity(
                f"User {self.current_user['username']} logged out."
            )

        self.current_user = None

    def change_password(self, old_password, new_password):

        if not self.current_user:
            raise AuthenticationError("Login required.")

        if len(new_password) < 8:
            raise AuthenticationError(
                "Password must contain at least 8 characters."
            )

        with get_db() as conn:

            user = conn.execute(
                "SELECT password_hash FROM users WHERE user_id=?",
                (self.current_user["user_id"],)
            ).fetchone()

            if user["password_hash"] != self.hash_password(old_password):
                raise AuthenticationError("Incorrect old password.")

            conn.execute(
                "UPDATE users SET password_hash=? WHERE user_id=?",
                (
                    self.hash_password(new_password),
                    self.current_user["user_id"]
                )
            )

        return True