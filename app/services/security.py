
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerificationError,
    InvalidHashError,
)
from cryptography.fernet import Fernet
from flask import current_app


password_hasher = PasswordHasher()


def hash_password(password):
    """Generate a salted Argon2id password hash."""
    return password_hasher.hash(password)


def verify_password(password_hash, password):
    """Verify a password against its stored hash."""
    try:
        return password_hasher.verify(
            password_hash, password
        )
    except (VerificationError, InvalidHashError):
        return False


def encrypt_text(plaintext):
    """Encrypt sensitive information before storage."""
    key = current_app.config["ENCRYPTION_KEY"]
    cipher = Fernet(key)

    return cipher.encrypt(
        plaintext.encode("utf-8")
    ).decode("utf-8")


def decrypt_text(ciphertext):
    """Decrypt information after authorisation."""
    key = current_app.config["ENCRYPTION_KEY"]
    cipher = Fernet(key)

    return cipher.decrypt(
        ciphertext.encode("utf-8")
    ).decode("utf-8")
