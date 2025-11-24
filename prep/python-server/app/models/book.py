"""
Book Model

Represents books in the library.
Books can have multiple authors (many-to-many relationship).
"""

from datetime import date
from typing import List, TYPE_CHECKING

from sqlalchemy import (
    String, Text, Integer, Date, Numeric, 
    ForeignKey, Index, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.author import Author
    from app.models.borrowing import Borrowing
    from app.models.review import Review


class Book(Base, TimestampMixin):
    """
    Book model representing books in the library.
    
    Attributes:
        id: Primary key
        title: Book title
        isbn: International Standard Book Number (unique identifier)
        description: Book description/summary
        published_date: Publication date
        publisher: Publisher name
        page_count: Number of pages
        language: Book language (e.g., "en", "es")
        category: Book category/genre
        total_copies: Total number of copies owned by library
        available_copies: Number of copies currently available
        created_at: Record creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        book_authors: Link to authors (many-to-many through BookAuthor)
        borrowings: Borrowing records for this book
        reviews: Reviews for this book
        
    Constraints:
        - available_copies must be >= 0
        - available_copies must be <= total_copies
    """
    
    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Book ID"
    )
    
    # Title - indexed for search
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        comment="Book title"
    )
    
    # ISBN - unique identifier for books
    # Optional because some old books may not have ISBN
    isbn: Mapped[str | None] = mapped_column(
        String(13),
        unique=True,
        index=True,
        nullable=True,
        comment="ISBN (International Standard Book Number)"
    )
    
    # Description - long text
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Book description/summary"
    )
    
    # Publication date
    published_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        comment="Publication date"
    )
    
    # Publisher
    publisher: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Publisher name"
    )
    
    # Page count
    page_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
        comment="Number of pages"
    )
    
    # Language code (ISO 639-1, e.g., "en", "es", "fr")
    language: Mapped[str] = mapped_column(
        String(10),
        default="en",
        nullable=False,
        comment="Book language code"
    )
    
    # Category/Genre - indexed for filtering
    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
        comment="Book category/genre"
    )
    
    # Inventory management
    # Total copies owned by the library
    total_copies: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Total number of copies"
    )
    
    # Available copies (not currently borrowed)
    available_copies: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Number of available copies"
    )
    
    # Relationships
    # Many-to-many with Author through BookAuthor
    book_authors: Mapped[List["BookAuthor"]] = relationship(
        "BookAuthor",
        back_populates="book",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    # One-to-many: Book -> Borrowings
    borrowings: Mapped[List["Borrowing"]] = relationship(
        "Borrowing",
        back_populates="book",
        cascade="all, delete-orphan"
    )
    
    # One-to-many: Book -> Reviews
    reviews: Mapped[List["Review"]] = relationship(
        "Review",
        back_populates="book",
        cascade="all, delete-orphan"
    )
    
    # Table-level constraints
    __table_args__ = (
        # Ensure available_copies is not negative
        CheckConstraint(
            "available_copies >= 0",
            name="check_available_copies_positive"
        ),
        # Ensure available_copies doesn't exceed total_copies
        CheckConstraint(
            "available_copies <= total_copies",
            name="check_available_lte_total"
        ),
        # Composite index for searching by title and category
        Index("idx_book_title_category", "title", "category"),
    )
    
    @property
    def is_available(self) -> bool:
        """Check if book has available copies."""
        return self.available_copies > 0
    
    @property
    def borrowed_copies(self) -> int:
        """Calculate number of borrowed copies."""
        return self.total_copies - self.available_copies
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<Book(id={self.id}, title={self.title}, isbn={self.isbn})>"
    
    def __str__(self) -> str:
        """Human-readable string."""
        return self.title


class BookAuthor(Base):
    """
    Association table for Book-Author many-to-many relationship.
    
    This is an explicit association table (not just a mapping table)
    because we might want to add additional attributes in the future,
    such as:
    - author_order (for books with multiple authors)
    - contribution_type (author, co-author, editor, translator)
    
    Attributes:
        book_id: Foreign key to Book
        author_id: Foreign key to Author
        author_order: Order of authors (for multi-author books)
    """
    
    # Foreign key to Book
    book_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("book.id", ondelete="CASCADE"),
        primary_key=True,
        comment="Book ID"
    )
    
    # Foreign key to Author
    author_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("author.id", ondelete="CASCADE"),
        primary_key=True,
        comment="Author ID"
    )
    
    # Order of authors (1st author, 2nd author, etc.)
    # Useful for displaying authors in correct order
    author_order: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Author order for multi-author books"
    )
    
    # Relationships
    book: Mapped["Book"] = relationship(
        "Book",
        back_populates="book_authors"
    )
    
    author: Mapped["Author"] = relationship(
        "Author",
        back_populates="book_authors"
    )
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<BookAuthor(book_id={self.book_id}, author_id={self.author_id})>"
