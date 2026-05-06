import json
import os
import bcrypt

USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")


def _load_users() -> dict:
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}


def _save_users(users: dict) -> None:
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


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

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users[username] = hashed
    _save_users(users)
    return True, f"Account created for '{username}'. You can now log in."


def authenticate(username: str, password: str) -> bool:
    """Return True if credentials are valid. Auto-upgrades legacy SHA-256 hashes to bcrypt."""
    users = _load_users()
    stored = users.get(username.strip())
    if not stored:
        return False

    # bcrypt hashes start with '$2'
    if stored.startswith('$2'):
        return bcrypt.checkpw(password.strip().encode(), stored.encode())

    # Legacy SHA-256 hash — verify and upgrade to bcrypt
    import hashlib
    if hashlib.sha256(password.strip().encode()).hexdigest() == stored:
        # Upgrade to bcrypt on successful login
        users[username.strip()] = bcrypt.hashpw(
            password.strip().encode(), bcrypt.gensalt()
        ).decode()
        _save_users(users)
        return True

    return False
