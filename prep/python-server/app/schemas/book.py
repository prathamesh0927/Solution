"""
Book Pydantic Schemas

Schemas for book data validation and serialization.
"""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


class BookBase(BaseModel):
    """Base book schema with common fields."""
    title: str = Field(..., min_length=1, max_length=255, description="Book title")
    isbn: Optional[str] = Field(None, max_length=13, description="ISBN")
    description: Optional[str] = Field(None, description="Book description")
    published_date: Optional[date] = Field(None, description="Publication date")
    publisher: Optional[str] = Field(None, max_length=255, description="Publisher name")
    page_count: Optional[int] = Field(None, gt=0, description="Number of pages")
    language: str = Field(default="en", max_length=10, description="Language code")
    category: Optional[str] = Field(None, max_length=100, description="Book category/genre")
    total_copies: int = Field(default=1, gt=0, description="Total number of copies")
    available_copies: int = Field(default=1, ge=0, description="Available copies")


class BookCreate(BaseModel):
    """
    Schema for creating a new book.
    
    Includes author IDs to establish book-author relationships.
    """
    title: str = Field(..., min_length=1, max_length=255, description="Book title")
    isbn: Optional[str] = Field(None, max_length=13, description="ISBN")
    description: Optional[str] = Field(None, description="Book description")
    published_date: Optional[date] = Field(None, description="Publication date")
    publisher: Optional[str] = Field(None, max_length=255, description="Publisher name")
    page_count: Optional[int] = Field(None, gt=0, description="Number of pages")
    language: str = Field(default="en", max_length=10, description="Language code")
    category: Optional[str] = Field(None, max_length=100, description="Book category/genre")
    total_copies: int = Field(default=1, gt=0, description="Total number of copies")
    available_copies: int = Field(default=1, ge=0, description="Available copies")
    author_ids: List[int] = Field(default=[], description="List of author IDs")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Harry Potter and the Philosopher's Stone",
                "isbn": "9780747532699",
                "description": "The first novel in the Harry Potter series.",
                "published_date": "1997-06-26",
                "publisher": "Bloomsbury",
                "page_count": 223,
                "language": "en",
                "category": "Fantasy",
                "total_copies": 5,
                "available_copies": 5,
                "author_ids": [1]
            }
        }
    )


class BookUpdate(BaseModel):
    """
    Schema for updating book information.
    
    All fields are optional.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Book title")
    isbn: Optional[str] = Field(None, max_length=13, description="ISBN")
    description: Optional[str] = Field(None, description="Book description")
    published_date: Optional[date] = Field(None, description="Publication date")
    publisher: Optional[str] = Field(None, max_length=255, description="Publisher name")
    page_count: Optional[int] = Field(None, gt=0, description="Number of pages")
    language: Optional[str] = Field(None, max_length=10, description="Language code")
    category: Optional[str] = Field(None, max_length=100, description="Book category/genre")
    total_copies: Optional[int] = Field(None, gt=0, description="Total number of copies")
    available_copies: Optional[int] = Field(None, ge=0, description="Available copies")
    author_ids: Optional[List[int]] = Field(None, description="List of author IDs")


class Book(BookBase):
    """
    Schema for book responses.
    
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
                "title": "Harry Potter and the Philosopher's Stone",
                "isbn": "9780747532699",
                "description": "The first novel in the Harry Potter series.",
                "published_date": "1997-06-26",
                "publisher": "Bloomsbury",
                "page_count": 223,
                "language": "en",
                "category": "Fantasy",
                "total_copies": 5,
                "available_copies": 3,
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class BookWithAuthors(Book):
    """
    Book schema with associated authors.
    
    Used when fetching book details with author information.
    """
    authors: List["AuthorSummary"] = []
    
    model_config = ConfigDict(from_attributes=True)


class AuthorSummary(BaseModel):
    """
    Minimal author information for book responses.
    
    Prevents deeply nested responses.
    """
    id: int
    name: str
    
    model_config = ConfigDict(from_attributes=True)


class BookSummary(BaseModel):
    """
    Minimal book information for compact responses.
    
    Used in borrowing and review responses.
    """
    id: int
    title: str
    isbn: Optional[str]
    category: Optional[str]
    
    model_config = ConfigDict(from_attributes=True)


# Forward reference resolution for circular imports
BookWithAuthors.model_rebuild()
