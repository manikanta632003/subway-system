import json
import os
import hashlib

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")


def _load_users() -> dict:
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}


def _save_users(users: dict) -> None:
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def register(username: str, password: str) -> tuple[bool, str]:
    """Register a new user. Returns (success, message)."""
    username = username.strip()
    if not username or not password:
        return False, "Username and password cannot be empty."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."

    users = _load_users()
    if username in users:
        return False, f"Username '{username}' is already taken."

    users[username] = _hash(password)
    _save_users(users)
    return True, f"Account created for '{username}'. You can now log in."


def authenticate(username: str, password: str) -> bool:
    """Return True if credentials are valid."""
    users = _load_users()
    hashed = _hash(password.strip())
    return users.get(username.strip()) == hashed
