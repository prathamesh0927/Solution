"""
Borrowing Model

Represents book borrowing transactions.
Tracks which users have borrowed which books and for how long.
"""

from datetime import date, timedelta
from typing import TYPE_CHECKING

from sqlalchemy import String, Integer, Date, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.book import Book


class Borrowing(Base, TimestampMixin):
    """
    Borrowing model representing book loans.
    
    Lifecycle:
    1. Book borrowed: status = "borrowed", borrowed_date set, due_date calculated
    2. Book returned: status = "returned", returned_date set
    3. Overdue: due_date passed and status still "borrowed"
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User
        book_id: Foreign key to Book
        borrowed_date: Date when book was borrowed
        due_date: Date when book is due back (typically 14 days)
        returned_date: Date when book was returned (None if not returned)
        status: Current status ("borrowed", "returned", "overdue")
        notes: Optional notes (e.g., condition of book)
        created_at: Record creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        user: User who borrowed the book
        book: Book that was borrowed
        
    Business Rules:
        - A user can borrow multiple books
        - A book can be borrowed by multiple users (not simultaneously)
        - Loan period is typically 14 days
        - returned_date must be >= borrowed_date
    """
    
    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Borrowing ID"
    )
    
    # Foreign key to User
    # ondelete="CASCADE" means if user is deleted, their borrowings are deleted
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="User who borrowed the book"
    )
    
    # Foreign key to Book
    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("book.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Book that was borrowed"
    )
    
    # Borrowed date - when the book was checked out
    borrowed_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        default=date.today,
        comment="Date when book was borrowed"
    )
    
    # Due date - when the book should be returned
    # Typically 14 days from borrowed_date
    due_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Date when book is due"
    )
    
    # Returned date - when the book was actually returned
    # None if not yet returned
    returned_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        comment="Date when book was returned"
    )
    
    # Status tracking
    # - "borrowed": Currently checked out
    # - "returned": Returned to library
    # - "overdue": Past due date and not returned
    status: Mapped[str] = mapped_column(
        String(20),
        default="borrowed",
        nullable=False,
        index=True,
        comment="Borrowing status"
    )
    
    # Optional notes (e.g., book condition, special requests)
    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Optional notes"
    )
    
    # Relationships
    # Many-to-one: Borrowing -> User
    user: Mapped["User"] = relationship(
        "User",
        back_populates="borrowings"
    )
    
    # Many-to-one: Borrowing -> Book
    book: Mapped["Book"] = relationship(
        "Book",
        back_populates="borrowings"
    )
    
    # Table-level constraints
    __table_args__ = (
        # Ensure returned_date is after borrowed_date if set
        CheckConstraint(
            "returned_date IS NULL OR returned_date >= borrowed_date",
            name="check_return_after_borrow"
        ),
        # Ensure due_date is after borrowed_date
        CheckConstraint(
            "due_date >= borrowed_date",
            name="check_due_after_borrow"
        ),
        # Composite index for user's active borrowings
        Index("idx_user_status", "user_id", "status"),
        # Composite index for book's borrowing history
        Index("idx_book_borrowed_date", "book_id", "borrowed_date"),
    )
    
    @property
    def is_overdue(self) -> bool:
        """
        Check if borrowing is overdue.
        
        A borrowing is overdue if:
        - Status is "borrowed" (not returned yet)
        - Current date is past due_date
        """
        return (
            self.status == "borrowed" 
            and date.today() > self.due_date
        )
    
    @property
    def days_overdue(self) -> int:
        """
        Calculate number of days overdue.
        
        Returns:
            Number of days overdue (0 if not overdue)
        """
        if not self.is_overdue:
            return 0
        return (date.today() - self.due_date).days
    
    @property
    def days_remaining(self) -> int:
        """
        Calculate number of days until due date.
        
        Returns:
            Number of days remaining (negative if overdue)
        """
        if self.status != "borrowed":
            return 0
        return (self.due_date - date.today()).days
    
    def calculate_due_date(self, loan_period_days: int = 14) -> date:
        """
        Calculate due date based on borrowed date.
        
        Args:
            loan_period_days: Number of days for loan period (default 14)
            
        Returns:
            Due date
        """
        return self.borrowed_date + timedelta(days=loan_period_days)
    
    def mark_returned(self) -> None:
        """
        Mark the borrowing as returned.
        
        Sets:
        - status to "returned"
        - returned_date to today
        """
        self.status = "returned"
        self.returned_date = date.today()
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"<Borrowing(id={self.id}, user_id={self.user_id}, "
            f"book_id={self.book_id}, status={self.status})>"
        )
