"""
Borrowing Pydantic Schemas

Schemas for borrowing transaction validation and serialization.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class BorrowingBase(BaseModel):
    """Base borrowing schema with common fields."""
    notes: Optional[str] = Field(None, max_length=500, description="Optional notes")


class BorrowingCreate(BaseModel):
    """
    Schema for creating a borrowing transaction.
    
    Only book_id is required - user is determined from JWT token.
    """
    book_id: int = Field(..., gt=0, description="ID of book to borrow")
    notes: Optional[str] = Field(None, max_length=500, description="Optional notes")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "book_id": 1,
                "notes": "First time reading this book"
            }
        }
    )


class BorrowingUpdate(BaseModel):
    """
    Schema for updating borrowing information.
    
    Typically used by admins to modify due dates or add notes.
    """
    due_date: Optional[date] = Field(None, description="Updated due date")
    notes: Optional[str] = Field(None, max_length=500, description="Updated notes")
    status: Optional[str] = Field(None, description="Updated status")


class Borrowing(BorrowingBase):
    """
    Schema for borrowing responses.
    
    Includes all database fields and relationships.
    """
    id: int
    user_id: int
    book_id: int
    borrowed_date: date
    due_date: date
    returned_date: Optional[date]
    status: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": 1,
                "book_id": 1,
                "borrowed_date": "2024-01-01",
                "due_date": "2024-01-15",
                "returned_date": None,
                "status": "borrowed",
                "notes": "First time reading this book",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class BorrowingWithDetails(Borrowing):
    """
    Borrowing schema with user and book details.
    
    Used for detailed borrowing information display.
    Includes nested user and book information.
    """
    # Import inside to avoid circular import
    from app.schemas.user import User
    from app.schemas.book import BookSummary
    
    user: Optional["User"] = None
    book: Optional["BookSummary"] = None
    
    model_config = ConfigDict(from_attributes=True)


class BorrowingReturn(BaseModel):
    """
    Schema for returning a borrowed book.
    
    Simple confirmation with optional notes.
    """
    notes: Optional[str] = Field(None, max_length=500, description="Return notes (e.g., condition)")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "notes": "Book returned in good condition"
            }
        }
    )


class BorrowingStats(BaseModel):
    """
    Schema for borrowing statistics.
    
    Used for dashboard and analytics.
    """
    total_borrowed: int
    currently_borrowed: int
    returned: int
    overdue: int
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total_borrowed": 100,
                "currently_borrowed": 20,
                "returned": 75,
                "overdue": 5
            }
        }
    )
