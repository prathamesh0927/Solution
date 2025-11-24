"""
Book Management Endpoints

Public endpoints for browsing books.
Admin endpoints for managing book inventory.
"""

from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user, get_current_admin_user, PaginationParams
from app.crud.book import book_crud
from app.models.user import User
from app.schemas.book import Book as BookSchema, BookCreate, BookUpdate, BookWithAuthors

router = APIRouter()


@router.get("/", response_model=List[BookSchema])
async def list_books(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    search: Optional[str] = Query(None, description="Search in title, ISBN, description"),
    category: Optional[str] = Query(None, description="Filter by category"),
    available_only: bool = Query(False, description="Show only available books")
) -> Any:
    """
    List books with optional search and filters.
    
    Public endpoint - no authentication required.
    
    Query parameters:
    - search: Search in title, ISBN, description
    - category: Filter by book category
    - available_only: Only show books with available copies
    - page, size: Pagination
    
    Returns:
        List of books
    """
    # If search query provided, use search
    if search:
        books = await book_crud.search(
            db,
            query=search,
            category=category,
            skip=pagination.skip,
            limit=pagination.limit
        )
    # If available_only filter
    elif available_only:
        books = await book_crud.get_available(
            db,
            skip=pagination.skip,
            limit=pagination.limit
        )
    # If category filter
    elif category:
        books = await book_crud.get_by_category(
            db,
            category=category,
            skip=pagination.skip,
            limit=pagination.limit
        )
    # Default: all books
    else:
        books = await book_crud.get_multi(
            db,
            skip=pagination.skip,
            limit=pagination.limit
        )
    
    return books


@router.get("/categories", response_model=List[str])
async def list_categories(
    *,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Get list of all book categories.
    
    Useful for category filters and dropdowns.
    
    Returns:
        List of unique categories
    """
    categories = await book_crud.get_all_categories(db)
    return categories


@router.get("/{book_id}", response_model=BookWithAuthors)
async def get_book(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int
) -> Any:
    """
    Get book details including authors.
    
    Public endpoint with full book information.
    
    Returns:
        Book with authors
    """
    book = await book_crud.get_with_authors(db, id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    return book


@router.post("/", response_model=BookSchema, status_code=status.HTTP_201_CREATED)
async def create_book(
    *,
    db: AsyncSession = Depends(get_db),
    book_in: BookCreate,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Create a new book (admin only).
    
    Creates book and establishes author relationships.
    
    Returns:
        Created book
    """
    # Check ISBN uniqueness if provided
    if book_in.isbn:
        existing_book = await book_crud.get_by_isbn(db, isbn=book_in.isbn)
        if existing_book:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book with this ISBN already exists"
            )
    
    # Validate available_copies <= total_copies
    if book_in.available_copies > book_in.total_copies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Available copies cannot exceed total copies"
        )
    
    book = await book_crud.create_with_authors(db, obj_in=book_in)
    await db.commit()
    
    return book


@router.put("/{book_id}", response_model=BookSchema)
async def update_book(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int,
    book_in: BookUpdate,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Update book (admin only).
    
    Can update book fields and author relationships.
    
    Returns:
        Updated book
    """
    book = await book_crud.get(db, id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    # Check ISBN uniqueness if being updated
    if book_in.isbn and book_in.isbn != book.isbn:
        existing_book = await book_crud.get_by_isbn(db, isbn=book_in.isbn)
        if existing_book:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Book with this ISBN already exists"
            )
    
    # Validate available_copies <= total_copies
    new_total = book_in.total_copies if book_in.total_copies is not None else book.total_copies
    new_available = book_in.available_copies if book_in.available_copies is not None else book.available_copies
    if new_available > new_total:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Available copies cannot exceed total copies"
        )
    
    book = await book_crud.update_with_authors(db, db_obj=book, obj_in=book_in)
    await db.commit()
    
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    *,
    db: AsyncSession = Depends(get_db),
    book_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> None:
    """
    Delete book (admin only).
    
    Permanently removes book from system.
    Note: This will cascade delete associated borrowings and reviews.
    """
    book = await book_crud.get(db, id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    await book_crud.delete(db, id=book_id)
    await db.commit()
