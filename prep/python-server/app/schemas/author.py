"""
Author Pydantic Schemas

Schemas for author data validation and serialization.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class AuthorBase(BaseModel):
    """Base author schema with common fields."""
    name: str = Field(..., min_length=1, max_length=255, description="Author's full name")
    bio: Optional[str] = Field(None, description="Author biography")
    birth_date: Optional[date] = Field(None, description="Author's birth date")
    nationality: Optional[str] = Field(None, max_length=100, description="Author's nationality")


class AuthorCreate(AuthorBase):
    """
    Schema for creating a new author.
    
    Only name is required, other fields are optional.
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "J.K. Rowling",
                "bio": "British author, best known for the Harry Potter series.",
                "birth_date": "1965-07-31",
                "nationality": "British"
            }
        }
    )


class AuthorUpdate(BaseModel):
    """
    Schema for updating author information.
    
    All fields are optional.
    """
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Author's full name")
    bio: Optional[str] = Field(None, description="Author biography")
    birth_date: Optional[date] = Field(None, description="Author's birth date")
    nationality: Optional[str] = Field(None, max_length=100, description="Author's nationality")


class Author(AuthorBase):
    """
    Schema for author responses.
    
    Includes database fields like ID and timestamps.
    """
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "J.K. Rowling",
                "bio": "British author, best known for the Harry Potter series.",
                "birth_date": "1965-07-31",
                "nationality": "British",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class AuthorWithBooks(Author):
    """
    Author schema with associated books.
    
    Used when fetching author details with their books.
    Prevents circular import by using ForwardRef.
    """
    # books: List["Book"] = []  # Uncomment when Book schema is ready
    
    model_config = ConfigDict(from_attributes=True)
