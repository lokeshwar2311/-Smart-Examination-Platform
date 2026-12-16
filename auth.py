
import hashlib
import os
import hmac

from database import fetch_all, execute_query


# Password hashing
def hash_password(password):
    salt = os.urandom(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return salt.hex() + "$" + hashed.hex()


# Verify password
def verify_password(password, stored_password):
    try:
        salt_hex, hash_hex = stored_password.split("$")

        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            200000
        )

        return hmac.compare_digest(
            new_hash.hex(),
            hash_hex
        )

    except (ValueError, TypeError):
        return False


# Register user
def register_user(name, email, password, role):

    if role not in ("Admin", "Faculty", "Student"):
        return False, "Invalid role."

    if not name.strip() or not email.strip() or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    existing_user = fetch_all(
        "SELECT id FROM users WHERE email = %s",
        (email.strip(),)
    )

    if existing_user:
        return False, "Email already registered."

    hashed_password = hash_password(password)

    execute_query(
        """
        INSERT INTO users (name, email, password, role)
        VALUES (%s, %s, %s, %s)
        """,
        (name.strip(), email.strip().lower(), hashed_password, role)
    )

    return True, "Registration successful!"


# Login user
def login_user(email, password):

    users = fetch_all(
        "SELECT * FROM users WHERE email = %s",
        (email.strip().lower(),)
    )

    if not users:
        return None

    user = users[0]

    if verify_password(password, user["password"]):
        return user

    return None
