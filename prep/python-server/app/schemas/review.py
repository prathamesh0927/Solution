"""
Review Pydantic Schemas

Schemas for book review validation and serialization.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict, field_validator


class ReviewBase(BaseModel):
    """Base review schema with common fields."""
    rating: int = Field(..., ge=1, le=5, description="Rating (1-5 stars)")
    title: str = Field(..., min_length=1, max_length=200, description="Review title")
    content: str = Field(..., min_length=10, description="Review content")


class ReviewCreate(ReviewBase):
    """
    Schema for creating a review.
    
    User is determined from JWT token.
    """
    book_id: int = Field(..., gt=0, description="ID of book being reviewed")
    
    @field_validator('content')
    @classmethod
    def content_must_be_meaningful(cls, v: str) -> str:
        """Ensure review content is meaningful (not just whitespace)."""
        if not v.strip():
            raise ValueError('Review content cannot be empty')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "book_id": 1,
                "rating": 5,
                "title": "Absolutely magical!",
                "content": "This book transported me to a wonderful world of magic and adventure. "
                          "The characters are well-developed and the plot is engaging throughout."
            }
        }
    )


class ReviewUpdate(BaseModel):
    """
    Schema for updating a review.
    
    All fields are optional - user can update any part of their review.
    """
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating (1-5 stars)")
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Review title")
    content: Optional[str] = Field(None, min_length=10, description="Review content")


class Review(ReviewBase):
    """
    Schema for review responses.
    
    Includes database fields and metadata.
    """
    id: int
    user_id: int
    book_id: int
    helpful_count: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": 1,
                "book_id": 1,
                "rating": 5,
                "title": "Absolutely magical!",
                "content": "This book transported me to a wonderful world of magic and adventure.",
                "helpful_count": 42,
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }
    )


class ReviewWithDetails(Review):
    """
    Review schema with user and book details.
    
    Used for displaying reviews with context.
    """
    from app.schemas.user import User
    from app.schemas.book import BookSummary
    
    user: Optional["User"] = None
    book: Optional["BookSummary"] = None
    
    model_config = ConfigDict(from_attributes=True)


class ReviewSummary(BaseModel):
    """
    Minimal review information.
    
    Used for quick previews and listings.
    """
    id: int
    rating: int
    title: str
    user_id: int
    helpful_count: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class BookReviewStats(BaseModel):
    """
    Aggregated review statistics for a book.
    
    Used for displaying book ratings.
    """
    book_id: int
    total_reviews: int
    average_rating: float
    rating_distribution: dict = Field(
        default_factory=dict,
        description="Count of reviews per rating (1-5)"
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "book_id": 1,
                "total_reviews": 150,
                "average_rating": 4.5,
                "rating_distribution": {
                    "1": 2,
                    "2": 5,
                    "3": 15,
                    "4": 38,
                    "5": 90
                }
            }
        }
    )
