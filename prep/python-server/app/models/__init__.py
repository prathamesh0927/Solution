"""Database models package."""

# Import all models here for easy access
from app.models.user import User
from app.models.author import Author
from app.models.book import Book, BookAuthor
from app.models.borrowing import Borrowing
from app.models.review import Review

__all__ = [
    "User",
    "Author",
    "Book",
    "BookAuthor",
    "Borrowing",
    "Review",
]
