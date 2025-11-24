"""
Review CRUD Operations

CRUD operations for Review model with rating analytics.
"""

from typing import Dict, List, Optional

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewUpdate


class CRUDReview(CRUDBase[Review, ReviewCreate, ReviewUpdate]):
    """
    CRUD operations for Review model.
    
    Includes:
    - Review management
    - Rating statistics
    - Helpful vote tracking
    """
    
    async def create_review(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        obj_in: ReviewCreate
    ) -> Review:
        """
        Create a review.
        
        Args:
            db: Database session
            user_id: User ID (from authentication)
            obj_in: ReviewCreate schema
            
        Returns:
            Created Review instance
        """
        db_obj = Review(
            user_id=user_id,
            book_id=obj_in.book_id,
            rating=obj_in.rating,
            title=obj_in.title,
            content=obj_in.content
        )
        
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def get_book_reviews(
        self,
        db: AsyncSession,
        *,
        book_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Review]:
        """
        Get all reviews for a book.
        
        Ordered by helpful_count (most helpful first).
        
        Args:
            db: Database session
            book_id: Book ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Review instances
        """
        result = await db.execute(
            select(Review)
            .where(Review.book_id == book_id)
            .order_by(Review.helpful_count.desc(), Review.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_user_reviews(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Review]:
        """
        Get all reviews by a user.
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Review instances
        """
        result = await db.execute(
            select(Review)
            .where(Review.user_id == user_id)
            .order_by(Review.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_user_review_for_book(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        book_id: int
    ) -> Optional[Review]:
        """
        Get a specific user's review for a book.
        
        Args:
            db: Database session
            user_id: User ID
            book_id: Book ID
            
        Returns:
            Review instance or None
        """
        result = await db.execute(
            select(Review)
            .where(
                and_(
                    Review.user_id == user_id,
                    Review.book_id == book_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def has_user_reviewed_book(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        book_id: int
    ) -> bool:
        """
        Check if user has already reviewed a book.
        
        Enforces one review per user per book constraint.
        
        Args:
            db: Database session
            user_id: User ID
            book_id: Book ID
            
        Returns:
            True if review exists
        """
        review = await self.get_user_review_for_book(
            db, user_id=user_id, book_id=book_id
        )
        return review is not None
    
    async def get_book_rating_stats(
        self,
        db: AsyncSession,
        *,
        book_id: int
    ) -> Dict[str, any]:
        """
        Get rating statistics for a book.
        
        Calculates:
        - Total number of reviews
        - Average rating
        - Rating distribution (count per rating 1-5)
        
        Args:
            db: Database session
            book_id: Book ID
            
        Returns:
            Dictionary with statistics
        """
        # Get total reviews and average rating
        result = await db.execute(
            select(
                func.count(Review.id).label('total'),
                func.avg(Review.rating).label('average')
            )
            .where(Review.book_id == book_id)
        )
        row = result.one()
        
        total_reviews = row.total or 0
        average_rating = float(row.average) if row.average else 0.0
        
        # Get rating distribution
        result = await db.execute(
            select(
                Review.rating,
                func.count(Review.id).label('count')
            )
            .where(Review.book_id == book_id)
            .group_by(Review.rating)
        )
        
        distribution = {str(i): 0 for i in range(1, 6)}
        for row in result:
            distribution[str(row.rating)] = row.count
        
        return {
            'book_id': book_id,
            'total_reviews': total_reviews,
            'average_rating': round(average_rating, 2),
            'rating_distribution': distribution
        }
    
    async def increment_helpful(
        self,
        db: AsyncSession,
        *,
        review_id: int
    ) -> Optional[Review]:
        """
        Increment helpful count for a review.
        
        Args:
            db: Database session
            review_id: Review ID
            
        Returns:
            Updated Review instance or None
        """
        review = await self.get(db, id=review_id)
        if not review:
            return None
        
        review.helpful_count += 1
        db.add(review)
        await db.flush()
        await db.refresh(review)
        
        return review


# Global instance
review_crud = CRUDReview(Review)
