"""
Author CRUD Operations

CRUD operations for Author model.
"""

from typing import List, Optional

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.author import Author
from app.schemas.author import AuthorCreate, AuthorUpdate


class CRUDAuthor(CRUDBase[Author, AuthorCreate, AuthorUpdate]):
    """
    CRUD operations for Author model.
    
    Extends base CRUD with author-specific search functionality.
    """
    
    async def search(
        self,
        db: AsyncSession,
        *,
        query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Author]:
        """
        Search authors by name or nationality.
        
        Performs case-insensitive search on name and nationality fields.
        
        Args:
            db: Database session
            query: Search query string
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of matching Author instances
        """
        search_pattern = f"%{query}%"
        
        result = await db.execute(
            select(Author)
            .where(
                or_(
                    Author.name.ilike(search_pattern),
                    Author.nationality.ilike(search_pattern)
                )
            )
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_by_name(
        self,
        db: AsyncSession,
        *,
        name: str
    ) -> Optional[Author]:
        """
        Get author by exact name match.
        
        Args:
            db: Database session
            name: Author name
            
        Returns:
            Author instance or None if not found
        """
        result = await db.execute(
            select(Author).where(Author.name == name)
        )
        return result.scalar_one_or_none()
    
    async def get_by_nationality(
        self,
        db: AsyncSession,
        *,
        nationality: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Author]:
        """
        Get authors by nationality.
        
        Args:
            db: Database session
            nationality: Nationality to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Author instances
        """
        result = await db.execute(
            select(Author)
            .where(Author.nationality == nationality)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())


# Global instance
author_crud = CRUDAuthor(Author)
