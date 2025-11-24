"""
Security Utilities Module

Handles all security-related operations:
1. Password hashing and verification (using bcrypt)
2. JWT token creation and validation
3. Token payload encoding/decoding

Security best practices implemented:
- Bcrypt for password hashing (slow by design to prevent brute force)
- JWT tokens for stateless authentication
- Token expiration for security
- Separate access and refresh tokens
"""

from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# Password Hashing Configuration
# Using bcrypt algorithm with default rounds (12) - secure and battle-tested
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(subject: str | Any, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        subject: User identifier (usually user ID or username)
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT token string
        
    Token Structure:
        {
            "sub": "user_identifier",  # Subject (user identification)
            "exp": 1234567890,         # Expiration timestamp
            "iat": 1234567000,         # Issued at timestamp
            "type": "access"           # Token type
        }
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # Use default expiration from settings
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Build token payload
    to_encode = {
        "exp": expire,  # Expiration time
        "iat": datetime.utcnow(),  # Issued at time
        "sub": str(subject),  # Subject (user identifier)
        "type": "access"  # Token type for validation
    }
    
    # Encode and sign the token
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(subject: str | Any, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT refresh token.
    
    Refresh tokens are long-lived tokens used to obtain new access tokens
    without requiring the user to re-authenticate.
    
    Args:
        subject: User identifier
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT refresh token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # Use default expiration from settings (typically days, not minutes)
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode = {
        "exp": expire,
        "iat": datetime.utcnow(),
        "sub": str(subject),
        "type": "refresh"  # Distinguish from access tokens
    }
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Optional[str]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token string to verify
        token_type: Expected token type ("access" or "refresh")
        
    Returns:
        User identifier from token subject, or None if invalid
        
    Validation steps:
    1. Verify signature using SECRET_KEY
    2. Check expiration time
    3. Verify token type matches expected type
    """
    try:
        # Decode and verify token signature and expiration
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        
        # Extract subject (user identifier)
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        
        # Verify token type matches expected type
        if payload.get("type") != token_type:
            return None
            
        return user_id
        
    except JWTError:
        # Invalid token (signature mismatch, expired, malformed, etc.)
        return None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    
    Uses bcrypt's built-in verification which:
    1. Extracts the salt from the hashed password
    2. Hashes the plain password with the same salt
    3. Compares the results in constant time (prevents timing attacks)
    
    Args:
        plain_password: User-provided password
        hashed_password: Stored hashed password from database
        
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Bcrypt automatically:
    1. Generates a random salt
    2. Incorporates the salt into the hash
    3. Stores both salt and hash in the returned string
    
    The result is safe to store in the database.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string (includes salt and hash)
        
    Example output format:
        $2b$12$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy
        ^^ ^^ ^^^^^^^^^^^^^^^^^^^^^^^^ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |  |  |                        |
        |  |  Salt (22 chars)          Hash (31 chars)
        |  Work factor (2^12 rounds)
        Algorithm (bcrypt)
    """
    return pwd_context.hash(password)


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode a JWT token without verification.
    
    Useful for inspecting token contents.
    WARNING: Does NOT verify signature or expiration!
    Only use for debugging or when verification is done separately.
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload dictionary, or None if malformed
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_signature": True, "verify_exp": True}
        )
        return payload
    except JWTError:
        return None
