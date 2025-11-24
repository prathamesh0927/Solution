"""
Review Endpoints

Handles book review creation and management.
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user, PaginationParams
from app.crud.review import review_crud
from app.crud.book import book_crud
from app.models.user import User
from app.schemas.review import (
    Review as ReviewSchema,
    ReviewCreate,
    ReviewUpdate,
    BookReviewStats
)

router = APIRouter()


@router.post("/", response_model=ReviewSchema, status_code=status.HTTP_201_CREATED)
async def create_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_in: ReviewCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Create a book review.
    
    Users can rate and review books they've read.
    
    Business rules:
    - User must be authenticated
    - Book must exist
    - User can only review a book once
    - Rating must be 1-5
    
    Returns:
        Created review
    """
    # Check if book exists
    book = await book_crud.get(db, id=review_in.book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    # Check if user already reviewed this book
    existing_review = await review_crud.get_user_review_for_book(
        db,
        user_id=current_user.id,
        book_id=review_in.book_id
    )
    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reviewed this book. Use PUT to update."
        )
    
    # Create review
    review = await review_crud.create_review(
        db,
        user_id=current_user.id,
        obj_in=review_in
    )
    await db.commit()
    
    return review


@router.get("/book/{book_id}", response_model=List[ReviewSchema])
async def get_book_reviews(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int,
    pagination: PaginationParams = Depends()
) -> Any:
    """
    Get all reviews for a book.
    
    Public endpoint - anyone can view reviews.
    Reviews are ordered by helpfulness.
    
    Returns:
        List of reviews
    """
    reviews = await review_crud.get_book_reviews(
        db,
        book_id=book_id,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return reviews


@router.get("/book/{book_id}/stats", response_model=BookReviewStats)
async def get_book_review_stats(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int
) -> Any:
    """
    Get rating statistics for a book.
    
    Returns aggregated review data:
    - Total reviews
    - Average rating
    - Rating distribution
    
    Returns:
        Review statistics
    """
    # Check if book exists
    book = await book_crud.get(db, id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    stats = await review_crud.get_book_rating_stats(db, book_id=book_id)
    
    return stats


@router.get("/my-reviews", response_model=List[ReviewSchema])
async def get_my_reviews(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get current user's reviews.
    
    Returns all reviews written by authenticated user.
    
    Returns:
        List of user's reviews
    """
    reviews = await review_crud.get_user_reviews(
        db,
        user_id=current_user.id,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return reviews


@router.get("/{review_id}", response_model=ReviewSchema)
async def get_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int
) -> Any:
    """
    Get a specific review.
    
    Returns:
        Review object
    """
    review = await review_crud.get(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    return review


@router.put("/{review_id}", response_model=ReviewSchema)
async def update_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    review_in: ReviewUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update a review.
    
    Users can only update their own reviews.
    
    Returns:
        Updated review
    """
    review = await review_crud.get(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    # Check permission
    if review.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own reviews"
        )
    
    review = await review_crud.update(db, db_obj=review, obj_in=review_in)
    await db.commit()
    
    return review


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    current_user: User = Depends(get_current_user)
) -> None:
    """
    Delete a review.
    
    Users can only delete their own reviews.
    Admins can delete any review.
    """
    review = await review_crud.get(db, id=review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    # Check permission
    if review.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    await review_crud.delete(db, id=review_id)
    await db.commit()


@router.post("/{review_id}/helpful", response_model=ReviewSchema)
async def mark_helpful(
    *,
    db: AsyncSession = Depends(get_db),
    review_id: int,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Mark a review as helpful.
    
    Increments the helpful counter for the review.
    
    Returns:
        Updated review
    """
    review = await review_crud.increment_helpful(db, review_id=review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    await db.commit()
    
    return review
