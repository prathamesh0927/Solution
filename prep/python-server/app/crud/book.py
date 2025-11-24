"""
Book CRUD Operations

CRUD operations for Book model with advanced search and filtering.
"""

from typing import List, Optional

from sqlalchemy import select, or_, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.book import Book, BookAuthor
from app.models.author import Author
from app.schemas.book import BookCreate, BookUpdate


class CRUDBook(CRUDBase[Book, BookCreate, BookUpdate]):
    """
    CRUD operations for Book model.
    
    Extends base CRUD with:
    - Advanced search (title, ISBN, author)
    - Category filtering
    - Availability checks
    - Author relationship management
    """
    
    async def get_with_authors(
        self,
        db: AsyncSession,
        *,
        id: int
    ) -> Optional[Book]:
        """
        Get book with authors eagerly loaded.
        
        Prevents N+1 query problem by loading authors in single query.
        
        Args:
            db: Database session
            id: Book ID
            
        Returns:
            Book instance with authors or None
        """
        result = await db.execute(
            select(Book)
            .options(selectinload(Book.book_authors).selectinload(BookAuthor.author))
            .where(Book.id == id)
        )
        return result.scalar_one_or_none()
    
    async def search(
        self,
        db: AsyncSession,
        *,
        query: str,
        category: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Book]:
        """
        Search books by title, ISBN, or description.
        
        Optional category filter for refined results.
        
        Args:
            db: Database session
            query: Search query string
            category: Optional category filter
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of matching Book instances
        """
        search_pattern = f"%{query}%"
        
        # Build query conditions
        conditions = [
            or_(
                Book.title.ilike(search_pattern),
                Book.isbn.ilike(search_pattern),
                Book.description.ilike(search_pattern)
            )
        ]
        
        # Add category filter if provided
        if category:
            conditions.append(Book.category == category)
        
        result = await db.execute(
            select(Book)
            .where(and_(*conditions))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_by_isbn(
        self,
        db: AsyncSession,
        *,
        isbn: str
    ) -> Optional[Book]:
        """
        Get book by ISBN.
        
        Args:
            db: Database session
            isbn: ISBN string
            
        Returns:
            Book instance or None
        """
        result = await db.execute(
            select(Book).where(Book.isbn == isbn)
        )
        return result.scalar_one_or_none()
    
    async def get_by_category(
        self,
        db: AsyncSession,
        *,
        category: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Book]:
        """
        Get books by category.
        
        Args:
            db: Database session
            category: Category/genre
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Book instances
        """
        result = await db.execute(
            select(Book)
            .where(Book.category == category)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_available(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Book]:
        """
        Get books with available copies.
        
        Only returns books that can be borrowed.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of available Book instances
        """
        result = await db.execute(
            select(Book)
            .where(Book.available_copies > 0)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def create_with_authors(
        self,
        db: AsyncSession,
        *,
        obj_in: BookCreate
    ) -> Book:
        """
        Create book with author relationships.
        
        Creates book and establishes many-to-many relationships with authors.
        
        Args:
            db: Database session
            obj_in: BookCreate schema with author_ids
            
        Returns:
            Created Book instance
        """
        # Extract author IDs
        author_ids = obj_in.author_ids
        obj_data = obj_in.model_dump(exclude={'author_ids'})
        
        # Create book
        db_obj = Book(**obj_data)
        db.add(db_obj)
        await db.flush()
        
        # Create book-author associations
        for order, author_id in enumerate(author_ids, start=1):
            book_author = BookAuthor(
                book_id=db_obj.id,
                author_id=author_id,
                author_order=order
            )
            db.add(book_author)
        
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def update_with_authors(
        self,
        db: AsyncSession,
        *,
        db_obj: Book,
        obj_in: BookUpdate
    ) -> Book:
        """
        Update book including author relationships.
        
        If author_ids provided, replaces existing author relationships.
        
        Args:
            db: Database session
            db_obj: Existing Book instance
            obj_in: BookUpdate schema
            
        Returns:
            Updated Book instance
        """
        # Extract author IDs if provided
        update_data = obj_in.model_dump(exclude_unset=True)
        author_ids = update_data.pop('author_ids', None)
        
        # Update book fields
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        # Update author relationships if provided
        if author_ids is not None:
            # Delete existing associations
            await db.execute(
                select(BookAuthor).where(BookAuthor.book_id == db_obj.id)
            )
            existing = await db.execute(
                select(BookAuthor).where(BookAuthor.book_id == db_obj.id)
            )
            for book_author in existing.scalars():
                await db.delete(book_author)
            
            # Create new associations
            for order, author_id in enumerate(author_ids, start=1):
                book_author = BookAuthor(
                    book_id=db_obj.id,
                    author_id=author_id,
                    author_order=order
                )
                db.add(book_author)
        
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def borrow_book(
        self,
        db: AsyncSession,
        *,
        book_id: int
    ) -> bool:
        """
        Decrease available copies when book is borrowed.
        
        Args:
            db: Database session
            book_id: Book ID
            
        Returns:
            True if successful, False if no copies available
        """
        book = await self.get(db, id=book_id)
        if not book or book.available_copies <= 0:
            return False
        
        book.available_copies -= 1
        db.add(book)
        await db.flush()
        return True
    
    async def return_book(
        self,
        db: AsyncSession,
        *,
        book_id: int
    ) -> bool:
        """
        Increase available copies when book is returned.
        
        Args:
            db: Database session
            book_id: Book ID
            
        Returns:
            True if successful, False if error
        """
        book = await self.get(db, id=book_id)
        if not book or book.available_copies >= book.total_copies:
            return False
        
        book.available_copies += 1
        db.add(book)
        await db.flush()
        return True
    
    async def get_all_categories(self, db: AsyncSession) -> List[str]:
        """
        Get list of all unique categories.
        
        Useful for filters and dropdowns.
        
        Args:
            db: Database session
            
        Returns:
            List of unique category strings
        """
        result = await db.execute(
            select(Book.category)
            .distinct()
            .where(Book.category.isnot(None))
        )
        return [cat for cat in result.scalars().all()]


# Global instance
book_crud = CRUDBook(Book)
