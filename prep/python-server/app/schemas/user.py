"""
User Pydantic Schemas

Schemas for user data validation and serialization.
Pydantic V2 provides automatic validation, serialization, and documentation.

Pattern:
- Base: Shared fields
- Create: Fields required when creating
- Update: Fields that can be updated
- InDB: All fields from database (includes password hash)
- Public: Fields safe to return to clients (excludes password)
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    """
    Base user schema with common fields.
    
    Shared fields across create/update/response schemas.
    """
    email: EmailStr = Field(..., description="User's email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    full_name: str = Field(..., min_length=1, max_length=100, description="Full name")
    is_active: bool = Field(default=True, description="Account active status")


class UserCreate(BaseModel):
    """
    Schema for creating a new user.
    
    Requires email, username, password, and full name.
    Password will be hashed before storing.
    """
    email: EmailStr = Field(..., description="User's email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=8, max_length=100, description="Password (min 8 chars)")
    full_name: str = Field(..., min_length=1, max_length=100, description="Full name")
    
    model_config = ConfigDict(
        # Example for API documentation
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "username": "johndoe",
                "password": "SecurePassword123!",
                "full_name": "John Doe"
            }
        }
    )


class UserUpdate(BaseModel):
    """
    Schema for updating user information.
    
    All fields are optional - only provided fields will be updated.
    Password changes should use a separate endpoint for security.
    """
    email: Optional[EmailStr] = Field(None, description="User's email address")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="Username")
    full_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Full name")
    is_active: Optional[bool] = Field(None, description="Account active status")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "full_name": "John Smith"
            }
        }
    )


class User(BaseModel):
    """
    Schema for user responses.
    
    Public user information safe to return to clients.
    Does NOT include password hash.
    """
    id: int
    email: EmailStr
    username: str
    full_name: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime
    
    # Pydantic V2 configuration
    model_config = ConfigDict(
        # Enable ORM mode - allows creating from SQLAlchemy models
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "user@example.com",
                "username": "johndoe",
                "full_name": "John Doe",
                "is_active": True,
                "is_admin": False,
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class UserInDB(User):
    """
    Schema for user with password hash.
    
    Internal use only - never return to clients!
    Includes hashed_password for authentication.
    """
    hashed_password: str
    
    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """
    Schema for user login requests.
    
    Simple email/password authentication.
    """
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="Password")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "user@example.com",
                "password": "SecurePassword123!"
            }
        }
    )


class PasswordChange(BaseModel):
    """
    Schema for password change requests.
    
    Requires current password for security.
    """
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password (min 8 chars)")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "current_password": "OldPassword123!",
                "new_password": "NewPassword456!"
            }
        }
    )
