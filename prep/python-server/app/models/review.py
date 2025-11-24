"""
Review Model

Represents user reviews and ratings for books.
Allows users to share their opinions and rate books.
"""

from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Integer, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.book import Book


class Review(Base, TimestampMixin):
    """
    Review model representing book reviews.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User (who wrote the review)
        book_id: Foreign key to Book (being reviewed)
        rating: Numeric rating (1-5 stars)
        title: Review title/headline
        content: Review text content
        helpful_count: Number of users who found review helpful
        created_at: When review was created
        updated_at: When review was last edited
        
    Relationships:
        user: User who wrote the review
        book: Book being reviewed
        
    Business Rules:
        - Rating must be between 1 and 5
        - User can only review a book once
        - Users can edit their own reviews
        - Reviews can be marked as helpful by other users
    """
    
    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Review ID"
    )
    
    # Foreign key to User
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="User who wrote the review"
    )
    
    # Foreign key to Book
    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("book.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Book being reviewed"
    )
    
    # Rating (1-5 stars)
    # Integer for simplicity, could use Decimal for half-stars
    rating: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Rating (1-5 stars)"
    )
    
    # Review title - short headline
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Review title"
    )
    
    # Review content - detailed text
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Review content"
    )
    
    # Helpful count - community feedback
    # Tracks how many users found this review helpful
    helpful_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Number of helpful votes"
    )
    
    # Relationships
    # Many-to-one: Review -> User
    user: Mapped["User"] = relationship(
        "User",
        back_populates="reviews"
    )
    
    # Many-to-one: Review -> Book
    book: Mapped["Book"] = relationship(
        "Book",
        back_populates="reviews"
    )
    
    # Table-level constraints
    __table_args__ = (
        # Ensure rating is between 1 and 5
        CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="check_rating_range"
        ),
        # Ensure helpful_count is not negative
        CheckConstraint(
            "helpful_count >= 0",
            name="check_helpful_count_positive"
        ),
        # Unique constraint: one review per user per book
        # A user can only review a book once
        Index(
            "idx_unique_user_book_review",
            "user_id",
            "book_id",
            unique=True
        ),
        # Index for sorting by helpful count
        Index("idx_review_helpful", "book_id", "helpful_count"),
    )
    
    @property
    def rating_stars(self) -> str:
        """
        Get star representation of rating.
        
        Returns:
            String with star emoji (e.g., "★★★★☆")
        """
        filled = "★" * self.rating
        empty = "☆" * (5 - self.rating)
        return filled + empty
    
    def increment_helpful(self) -> None:
        """Increment helpful count."""
        self.helpful_count += 1
    
    def decrement_helpful(self) -> None:
        """Decrement helpful count (with floor at 0)."""
        if self.helpful_count > 0:
            self.helpful_count -= 1
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"<Review(id={self.id}, user_id={self.user_id}, "
            f"book_id={self.book_id}, rating={self.rating})>"
        )
    
    def __str__(self) -> str:
        """Human-readable string."""
        return f"{self.title} ({self.rating_stars})"
