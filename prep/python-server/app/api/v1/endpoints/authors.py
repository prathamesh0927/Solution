"""
Author Management Endpoints

Public endpoints for browsing authors.
Admin endpoints for managing authors.
"""

from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_admin_user, PaginationParams
from app.crud.author import author_crud
from app.models.user import User
from app.schemas.author import Author as AuthorSchema, AuthorCreate, AuthorUpdate

router = APIRouter()


@router.get("/", response_model=List[AuthorSchema])
async def list_authors(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    search: Optional[str] = Query(None, description="Search by name or nationality"),
    nationality: Optional[str] = Query(None, description="Filter by nationality")
) -> Any:
    """
    List authors with optional search and filters.
    
    Public endpoint - no authentication required.
    
    Returns:
        List of authors
    """
    if search:
        authors = await author_crud.search(
            db,
            query=search,
            skip=pagination.skip,
            limit=pagination.limit
        )
    elif nationality:
        authors = await author_crud.get_by_nationality(
            db,
            nationality=nationality,
            skip=pagination.skip,
            limit=pagination.limit
        )
    else:
        authors = await author_crud.get_multi(
            db,
            skip=pagination.skip,
            limit=pagination.limit
        )
    
    return authors


@router.get("/{author_id}", response_model=AuthorSchema)
async def get_author(
    *,
    db: AsyncSession = Depends(get_db),
    author_id: int
) -> Any:
    """
    Get author details.
    
    Public endpoint with author information.
    
    Returns:
        Author object
    """
    author = await author_crud.get(db, id=author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    
    return author


@router.post("/", response_model=AuthorSchema, status_code=status.HTTP_201_CREATED)
async def create_author(
    *,
    db: AsyncSession = Depends(get_db),
    author_in: AuthorCreate,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Create a new author (admin only).
    
    Returns:
        Created author
    """
    author = await author_crud.create(db, obj_in=author_in)
    await db.commit()
    
    return author


@router.put("/{author_id}", response_model=AuthorSchema)
async def update_author(
    *,
    db: AsyncSession = Depends(get_db),
    author_id: int,
    author_in: AuthorUpdate,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Update author (admin only).
    
    Returns:
        Updated author
    """
    author = await author_crud.get(db, id=author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    
    author = await author_crud.update(db, db_obj=author, obj_in=author_in)
    await db.commit()
    
    return author


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_author(
    *,
    db: AsyncSession = Depends(get_db),
    author_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> None:
    """
    Delete author (admin only).
    
    Note: Cannot delete author with associated books.
    Remove book associations first.
    """
    author = await author_crud.get(db, id=author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Author not found"
        )
    
    # Check if author has books
    if author.book_authors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete author with associated books"
        )
    
    await author_crud.delete(db, id=author_id)
    await db.commit()
