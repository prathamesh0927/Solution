"""CRUD operations using Repository pattern."""

from app.crud.user import user_crud
from app.crud.author import author_crud
from app.crud.book import book_crud
from app.crud.borrowing import borrowing_crud
from app.crud.review import review_crud

__all__ = [
    "user_crud",
    "author_crud",
    "book_crud",
    "borrowing_crud",
    "review_crud",
]
