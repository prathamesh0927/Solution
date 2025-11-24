"""
Author Model

Represents book authors in the library.
Authors can have multiple books (one-to-many relationship).
"""

from typing import List, TYPE_CHECKING

from sqlalchemy import String, Text, Integer, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.book import BookAuthor


class Author(Base, TimestampMixin):
    """
    Author model representing book authors.
    
    Attributes:
        id: Primary key
        name: Author's full name
        bio: Author biography
        birth_date: Author's birth date
        nationality: Author's nationality
        created_at: Record creation timestamp
        updated_at: Last update timestamp
        
    Relationships:
        book_authors: Link to books (many-to-many through BookAuthor)
    """
    
    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Author ID"
    )
    
    # Author name - indexed for search
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        comment="Author's full name"
    )
    
    # Biography - can be long text
    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Author biography"
    )
    
    # Birth date - optional
    birth_date: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True,
        comment="Author's date of birth"
    )
    
    # Nationality
    nationality: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="Author's nationality"
    )
    
    # Relationships
    # Many-to-many with Book through BookAuthor association table
    book_authors: Mapped[List["BookAuthor"]] = relationship(
        "BookAuthor",
        back_populates="author",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<Author(id={self.id}, name={self.name})>"
    
    def __str__(self) -> str:
        """Human-readable string."""
        return self.name
