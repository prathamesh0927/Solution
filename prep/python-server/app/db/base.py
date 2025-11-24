"""
SQLAlchemy Base Models

This module defines the base class for all database models.
Using SQLAlchemy 2.0's declarative base with modern features.

Key concepts:
1. Declarative Base: Base class for all ORM models
2. Mapped: Type annotation for ORM columns
3. AsyncSession: Async database operations
"""

from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, Integer
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column


class Base(AsyncAttrs, DeclarativeBase):
    """
    Base class for all database models.
    
    AsyncAttrs mixin enables async relationship loading:
        user = await session.get(User, 1)
        books = await user.awaitable_attrs.books  # Async lazy loading
    
    All models inherit from this class and automatically get:
    1. Async attributes support
    2. Type annotations with Mapped
    3. Declarative configuration
    """
    
    # Class-level attribute that will be excluded from instances
    __name__: str
    
    @declared_attr.directive
    def __tablename__(cls) -> str:
        """
        Generate table name automatically from class name.
        
        Converts CamelCase to snake_case:
            User -> user
            BookReview -> book_review
            
        This follows Python/SQL naming conventions.
        """
        import re
        # Convert CamelCase to snake_case
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', cls.__name__)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()


class TimestampMixin:
    """
    Mixin that adds created_at and updated_at timestamps to models.
    
    Benefits:
    - Automatic timestamp tracking
    - Auditing capabilities
    - No manual timestamp management
    
    Usage:
        class User(Base, TimestampMixin):
            pass
    
    The model will automatically have:
    - created_at: Set once when record is created
    - updated_at: Updated every time record is modified
    """
    
    # created_at is set once when the record is inserted
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,  # Set to current time on insert
        nullable=False,
        comment="Timestamp when record was created"
    )
    
    # updated_at is updated every time the record is modified
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,  # Set to current time on insert
        onupdate=datetime.utcnow,  # Update to current time on update
        nullable=False,
        comment="Timestamp when record was last updated"
    )


class SoftDeleteMixin:
    """
    Mixin that adds soft delete functionality.
    
    Soft delete means records are not actually deleted from the database,
    but marked as deleted. This allows:
    - Data recovery
    - Audit trails
    - Referential integrity
    
    Usage:
        class User(Base, SoftDeleteMixin):
            pass
    
    When "deleting" a user:
        user.deleted_at = datetime.utcnow()
        
    To exclude deleted records in queries:
        stmt = select(User).where(User.deleted_at.is_(None))
    """
    
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        default=None,
        comment="Timestamp when record was soft deleted"
    )
    
    @property
    def is_deleted(self) -> bool:
        """Check if record is soft deleted."""
        return self.deleted_at is not None


# Import all models here for Alembic to detect them
# This ensures all models are registered with SQLAlchemy metadata
# Required for: alembic revision --autogenerate
from app.models.user import User
from app.models.book import Book, BookAuthor
from app.models.author import Author
from app.models.borrowing import Borrowing
from app.models.review import Review
