"""
User Model

Represents users in the library system.
Users can be:
- Regular users: Can borrow books, write reviews
- Admins: Full access to manage the library

Security features:
- Passwords are hashed (never stored in plain text)
- Email uniqueness enforced
- Account activation status
"""

from typing import List, TYPE_CHECKING

from sqlalchemy import Boolean, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

# TYPE_CHECKING prevents circular imports at runtime
# Only imports during type checking (mypy, IDE)
if TYPE_CHECKING:
    from app.models.borrowing import Borrowing
    from app.models.review import Review


class User(Base, TimestampMixin):
    """
    User model representing library users.
    
    Attributes:
        id: Primary key
        email: Unique email address (used for login)
        username: Display name
        hashed_password: Bcrypt hashed password
        full_name: User's full name
        is_active: Account active status (for soft disable)
        is_admin: Admin privileges flag
        created_at: Account creation timestamp (from TimestampMixin)
        updated_at: Last update timestamp (from TimestampMixin)
        
    Relationships:
        borrowings: Books borrowed by this user
        reviews: Reviews written by this user
    """
    
    # Primary key
    # autoincrement=True creates a sequence in PostgreSQL
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="User ID"
    )
    
    # Email - unique, indexed for fast lookups during login
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="User's email address (login credential)"
    )
    
    # Username - unique display name
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique username"
    )
    
    # Hashed password - NEVER store plain passwords!
    # bcrypt produces 60-character hash
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt hashed password"
    )
    
    # Full name for display purposes
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="User's full name"
    )
    
    # Account status flag
    # Allows temporarily disabling accounts without deletion
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Account active status"
    )
    
    # Admin role flag
    # Simple role-based access control
    # For complex permissions, consider a separate roles/permissions table
    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Admin privileges flag"
    )
    
    # Relationships
    # One-to-many: User -> Borrowings
    # back_populates creates bidirectional relationship
    # cascade="all, delete-orphan" means deleting user deletes their borrowings
    borrowings: Mapped[List["Borrowing"]] = relationship(
        "Borrowing",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin"  # Eager loading to prevent N+1 queries
    )
    
    # One-to-many: User -> Reviews
    reviews: Mapped[List["Review"]] = relationship(
        "Review",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
    
    def __str__(self) -> str:
        """Human-readable string."""
        return self.username
