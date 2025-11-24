#!/usr/bin/env python3
"""
Generate a secure secret key for JWT tokens.

Usage:
    python scripts/generate_secret.py
"""

import secrets


def generate_secret_key(length: int = 32) -> str:
    """
    Generate a cryptographically secure secret key.
    
    Args:
        length: Length of the key in bytes (default 32)
        
    Returns:
        Hex-encoded secret key
    """
    return secrets.token_hex(length)


if __name__ == "__main__":
    secret = generate_secret_key()
    print("Generated secure secret key:")
    print(secret)
    print()
    print("Add this to your .env file:")
    print(f"SECRET_KEY={secret}")
