"""
Borrowing CRUD Operations

CRUD operations for Borrowing model with business logic.
"""

from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.borrowing import Borrowing
from app.schemas.borrowing import BorrowingCreate, BorrowingUpdate


class CRUDBorrowing(CRUDBase[Borrowing, BorrowingCreate, BorrowingUpdate]):
    """
    CRUD operations for Borrowing model.
    
    Implements library business logic:
    - Borrowing books
    - Returning books
    - Overdue tracking
    - User borrowing history
    """
    
    async def create_borrowing(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        book_id: int,
        notes: Optional[str] = None,
        loan_period_days: int = 14
    ) -> Borrowing:
        """
        Create a borrowing transaction.
        
        Sets borrowed_date to today and calculates due_date.
        
        Args:
            db: Database session
            user_id: User ID
            book_id: Book ID
            notes: Optional notes
            loan_period_days: Loan period (default 14 days)
            
        Returns:
            Created Borrowing instance
        """
        borrowed_date = date.today()
        due_date = borrowed_date + timedelta(days=loan_period_days)
        
        db_obj = Borrowing(
            user_id=user_id,
            book_id=book_id,
            borrowed_date=borrowed_date,
            due_date=due_date,
            status="borrowed",
            notes=notes
        )
        
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def return_borrowing(
        self,
        db: AsyncSession,
        *,
        borrowing_id: int,
        notes: Optional[str] = None
    ) -> Optional[Borrowing]:
        """
        Mark a borrowing as returned.
        
        Updates status and sets returned_date.
        
        Args:
            db: Database session
            borrowing_id: Borrowing ID
            notes: Optional return notes
            
        Returns:
            Updated Borrowing instance or None
        """
        borrowing = await self.get(db, id=borrowing_id)
        if not borrowing:
            return None
        
        borrowing.status = "returned"
        borrowing.returned_date = date.today()
        if notes:
            borrowing.notes = notes
        
        db.add(borrowing)
        await db.flush()
        await db.refresh(borrowing)
        
        return borrowing
    
    async def get_user_borrowings(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Borrowing]:
        """
        Get borrowings for a specific user.
        
        Optional status filter (borrowed/returned/overdue).
        
        Args:
            db: Database session
            user_id: User ID
            status: Optional status filter
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Borrowing instances
        """
        query = select(Borrowing).where(Borrowing.user_id == user_id)
        
        if status:
            query = query.where(Borrowing.status == status)
        
        query = query.offset(skip).limit(limit).order_by(Borrowing.borrowed_date.desc())
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_book_borrowings(
        self,
        db: AsyncSession,
        *,
        book_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Borrowing]:
        """
        Get borrowing history for a specific book.
        
        Args:
            db: Database session
            book_id: Book ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Borrowing instances
        """
        result = await db.execute(
            select(Borrowing)
            .where(Borrowing.book_id == book_id)
            .offset(skip)
            .limit(limit)
            .order_by(Borrowing.borrowed_date.desc())
        )
        return list(result.scalars().all())
    
    async def get_active_borrowings(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Borrowing]:
        """
        Get all active (not returned) borrowings.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of active Borrowing instances
        """
        result = await db.execute(
            select(Borrowing)
            .where(Borrowing.status == "borrowed")
            .offset(skip)
            .limit(limit)
            .order_by(Borrowing.due_date)
        )
        return list(result.scalars().all())
    
    async def get_overdue_borrowings(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Borrowing]:
        """
        Get all overdue borrowings.
        
        Returns borrowings that are:
        - Status is "borrowed"
        - Due date has passed
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of overdue Borrowing instances
        """
        today = date.today()
        
        result = await db.execute(
            select(Borrowing)
            .where(
                and_(
                    Borrowing.status == "borrowed",
                    Borrowing.due_date < today
                )
            )
            .offset(skip)
            .limit(limit)
            .order_by(Borrowing.due_date)
        )
        return list(result.scalars().all())
    
    async def update_overdue_status(self, db: AsyncSession) -> int:
        """
        Update status for all overdue borrowings.
        
        Background task to mark overdue borrowings.
        
        Args:
            db: Database session
            
        Returns:
            Number of updated records
        """
        today = date.today()
        
        # Get all overdue borrowings
        result = await db.execute(
            select(Borrowing)
            .where(
                and_(
                    Borrowing.status == "borrowed",
                    Borrowing.due_date < today
                )
            )
        )
        borrowings = result.scalars().all()
        
        count = 0
        for borrowing in borrowings:
            borrowing.status = "overdue"
            db.add(borrowing)
            count += 1
        
        await db.flush()
        return count
    
    async def has_active_borrowing(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        book_id: int
    ) -> bool:
        """
        Check if user has an active borrowing for a book.
        
        Prevents duplicate borrowings.
        
        Args:
            db: Database session
            user_id: User ID
            book_id: Book ID
            
        Returns:
            True if user currently has book borrowed
        """
        result = await db.execute(
            select(Borrowing)
            .where(
                and_(
                    Borrowing.user_id == user_id,
                    Borrowing.book_id == book_id,
                    Borrowing.status == "borrowed"
                )
            )
        )
        return result.scalar_one_or_none() is not None


# Global instance
borrowing_crud = CRUDBorrowing(Borrowing)
