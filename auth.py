
import json
import hashlib
import hmac
import secrets
from pathlib import Path

# User database stored separately from the backend
USER_FILE = Path(__file__).parent / "auth_users.json"

ITERATIONS = 310000


def load_users():
    """Load registered users from the authentication file."""
    if not USER_FILE.exists():
        return {}

    with open(USER_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def hash_password(password):
    """Create a salted PBKDF2 password hash."""
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        ITERATIONS
    ).hex()

    return f"pbkdf2_sha256${ITERATIONS}${salt}${password_hash}"


def verify_password(password, stored_hash):
    """Verify a password against its stored hash."""
    try:
        algorithm, iterations, salt, expected_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations)
        ).hex()

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


def authenticate(username, password):
    """Authenticate a registered user."""
    users = load_users()

    user = users.get(username.strip().lower())

    if not user:
        return None

    if not verify_password(password, user["password_hash"]):
        return None

    return {
        "username": username.strip().lower(),
        "role": user["role"]
    }


def create_user(username, password, role):
    """Create a new user with a securely hashed password."""
    username = username.strip().lower()

    if not username:
        raise ValueError("Username cannot be empty.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    if role not in ["Admin", "Security Analyst"]:
        raise ValueError("Invalid user role.")

    users = load_users()

    if username in users:
        raise ValueError("This username already exists.")

    users[username] = {
        "password_hash": hash_password(password),
        "role": role
    }

    with open(USER_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)

    return True
