"""
Token Pydantic Schemas

Schemas for JWT token authentication.
"""

from typing import Optional

from pydantic import BaseModel, ConfigDict


class Token(BaseModel):
    """
    JWT token response schema.
    
    Returned after successful login or token refresh.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
    )


class TokenPayload(BaseModel):
    """
    JWT token payload schema.
    
    Decoded token contents.
    """
    sub: Optional[str] = None  # Subject (user ID)
    exp: Optional[int] = None  # Expiration timestamp
    iat: Optional[int] = None  # Issued at timestamp
    type: Optional[str] = None  # Token type ("access" or "refresh")
