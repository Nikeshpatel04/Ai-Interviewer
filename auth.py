import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path


AUTH_DB_PATH = Path(__file__).resolve().parent / "users.db"
PASSWORD_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(ValueError):
    pass


def normalize_email(email):
    return str(email).strip().lower()


def _connect():
    connection = sqlite3.connect(AUTH_DB_PATH)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )
    return connection


def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    ).hex()


def create_account(full_name, email, password):
    full_name = str(full_name).strip()
    email = normalize_email(email)
    password = str(password)

    if not full_name or len(full_name) > 80:
        raise AuthError("Enter your name (up to 80 characters).")
    if not EMAIL_PATTERN.fullmatch(email):
        raise AuthError("Enter a valid email address.")
    if len(password) < 8:
        raise AuthError("Your password must be at least 8 characters.")
    if len(password) > 128:
        raise AuthError("Your password must be 128 characters or fewer.")

    salt = secrets.token_bytes(16)
    password_hash = _hash_password(password, salt)
    try:
        with closing(_connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO users (email, full_name, password_salt, password_hash)
                    VALUES (?, ?, ?, ?)
                    """,
                    (email, full_name, salt.hex(), password_hash),
                )
    except sqlite3.IntegrityError as error:
        raise AuthError("An account with this email already exists. Please log in.") from error

    return {"email": email, "full_name": full_name}


def verify_credentials(email, password):
    email = normalize_email(email)
    password = str(password)
    if not EMAIL_PATTERN.fullmatch(email) or not password or len(password) > 128:
        return None

    with closing(_connect()) as connection:
        row = connection.execute(
            "SELECT email, full_name, password_salt, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if row is None:
        _hash_password(password, bytes(16))
        return None

    expected_hash = _hash_password(password, bytes.fromhex(row[2]))
    if not hmac.compare_digest(expected_hash, row[3]):
        return None
    return {"email": row[0], "full_name": row[1]}
