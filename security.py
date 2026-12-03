"""security.py - salted password hashing and audit logging."""
import hashlib
import json
import os
import secrets
from datetime import datetime

ADMIN_FILE = "admin.json"
LOG_FILE = "audit.log"


def _hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()


def set_admin_password(password):
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("Admin password must be at least 8 characters long")
    salt = secrets.token_hex(8)
    record = {"salt": salt, "hash": _hash(password, salt)}
    with open(ADMIN_FILE, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)


def check_password(password):
    if not os.path.exists(ADMIN_FILE):
        return False
    try:
        with open(ADMIN_FILE, "r", encoding="utf-8") as f:
            record = json.load(f)
        computed = _hash(password, record["salt"])
        return secrets.compare_digest(computed, record["hash"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError):
        return False


def log_event(message, level="INFO"):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_msg = str(message).replace("\n", " ").replace("\r", " ")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{stamp} | {level} | {clean_msg}\n")
