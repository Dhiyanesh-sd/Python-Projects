import hashlib, os
from functools import wraps
from database import connection as db
from database.connection import run
from models.employee import ROLES
from utils.exceptions import check
from utils.logger import log_activity

PERMISSIONS = {"Admin": ["*"], "Manager": ["customer", "ticket", "work", "billing", "stock", "staff"],
               "Employee": ["work"], "Inventory Manager": ["stock"]}

def require(action):
    """Decorator: permission check + transaction + audit log."""
    def decorate(func):
        @wraps(func)
        def wrapper(user, *args, **kwargs):
            allowed = run("""SELECT 1 FROM permissions p JOIN users u ON u.role_id=p.role_id
                             WHERE u.id=? AND p.action IN (?, '*')""", user.id, action).fetchone()
            check(allowed, "You do not have permission for this")
            with db.conn:  # COMMIT on success, ROLLBACK on any error
                result = func(user, *args, **kwargs)
                log_activity(user.id, func.__name__)
            return result
        return wrapper
    return decorate

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    return salt.hex() + ":" + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()

def new_user(username, password, role):
    check(username.strip() and len(password) >= 6, "Username needed; password needs 6+ characters")
    return run("INSERT INTO users(username,password,role_id) SELECT ?,?,id FROM roles WHERE name=?",
               username.strip(), hash_password(password), role).lastrowid

def login(username, password):
    row = run("""SELECT u.id,u.password,r.name FROM users u JOIN roles r ON r.id=u.role_id
                 WHERE username=?""", username).fetchone()
    ok = row and hash_password(password, bytes.fromhex(row[1].split(":")[0])) == row[1]
    with db.conn:
        log_activity(row[0] if row else None, "login" if ok else "failed login")
    check(ok, "Invalid username or password")
    return ROLES[row[2]](row[0], username)

def change_password(user, old, new):
    login(user.name, old)
    check(len(new) >= 6, "Password needs 6+ characters")
    with db.conn:
        run("UPDATE users SET password=? WHERE id=?", hash_password(new), user.id)
