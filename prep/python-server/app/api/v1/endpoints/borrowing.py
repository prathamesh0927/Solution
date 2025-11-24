"""
Borrowing Endpoints

Handles book borrowing and return operations.
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user, get_current_admin_user, PaginationParams
from app.crud.borrowing import borrowing_crud
from app.crud.book import book_crud
from app.models.user import User
from app.schemas.borrowing import (
    Borrowing as BorrowingSchema,
    BorrowingCreate,
    BorrowingReturn,
    BorrowingStats
)

router = APIRouter()


@router.post("/borrow", response_model=BorrowingSchema, status_code=status.HTTP_201_CREATED)
async def borrow_book(
    *,
    db: AsyncSession = Depends(get_db),
    borrowing_in: BorrowingCreate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Borrow a book.
    
    Creates a borrowing transaction and decreases available copies.
    
    Business rules:
    - User must be authenticated
    - Book must exist and have available copies
    - User cannot borrow same book twice
    
    Returns:
        Created borrowing record
    """
    # Check if book exists
    book = await book_crud.get(db, id=borrowing_in.book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    # Check if book is available
    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book is not available for borrowing"
        )
    
    # Check if user already has this book borrowed
    has_active = await borrowing_crud.has_active_borrowing(
        db,
        user_id=current_user.id,
        book_id=borrowing_in.book_id
    )
    if has_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already borrowed this book"
        )
    
    # Create borrowing
    borrowing = await borrowing_crud.create_borrowing(
        db,
        user_id=current_user.id,
        book_id=borrowing_in.book_id,
        notes=borrowing_in.notes
    )
    
    # Decrease available copies
    await book_crud.borrow_book(db, book_id=borrowing_in.book_id)
    
    await db.commit()
    
    return borrowing


@router.post("/return/{borrowing_id}", response_model=BorrowingSchema)
async def return_book(
    *,
    db: AsyncSession = Depends(get_db),
    borrowing_id: int,
    return_data: BorrowingReturn,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Return a borrowed book.
    
    Updates borrowing record and increases available copies.
    
    Returns:
        Updated borrowing record
    """
    # Get borrowing
    borrowing = await borrowing_crud.get(db, id=borrowing_id)
    if not borrowing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Borrowing not found"
        )
    
    # Check permission: user can return own book, admin can return any
    if borrowing.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if already returned
    if borrowing.status == "returned":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book has already been returned"
        )
    
    # Return book
    borrowing = await borrowing_crud.return_borrowing(
        db,
        borrowing_id=borrowing_id,
        notes=return_data.notes
    )
    
    # Increase available copies
    await book_crud.return_book(db, book_id=borrowing.book_id)
    
    await db.commit()
    
    return borrowing


@router.get("/my-books", response_model=List[BorrowingSchema])
async def get_my_borrowings(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get current user's borrowing history.
    
    Returns all borrowings (active and returned) for authenticated user.
    
    Returns:
        List of user's borrowings
    """
    borrowings = await borrowing_crud.get_user_borrowings(
        db,
        user_id=current_user.id,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return borrowings


@router.get("/active", response_model=List[BorrowingSchema])
async def get_active_borrowings(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Get all active borrowings (admin only).
    
    Returns all currently borrowed books across all users.
    
    Returns:
        List of active borrowings
    """
    borrowings = await borrowing_crud.get_active_borrowings(
        db,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return borrowings


@router.get("/overdue", response_model=List[BorrowingSchema])
async def get_overdue_borrowings(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Get all overdue borrowings (admin only).
    
    Returns books that are past their due date.
    
    Returns:
        List of overdue borrowings
    """
    borrowings = await borrowing_crud.get_overdue_borrowings(
        db,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return borrowings


@router.get("/user/{user_id}", response_model=List[BorrowingSchema])
async def get_user_borrowings(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Get borrowing history for a specific user (admin only).
    
    Returns:
        List of user's borrowings
    """
    borrowings = await borrowing_crud.get_user_borrowings(
        db,
        user_id=user_id,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return borrowings


@router.get("/book/{book_id}", response_model=List[BorrowingSchema])
async def get_book_borrowings(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int,
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Get borrowing history for a specific book (admin only).
    
    Returns:
        List of book's borrowing history
    """
    borrowings = await borrowing_crud.get_book_borrowings(
        db,
        book_id=book_id,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return borrowings
