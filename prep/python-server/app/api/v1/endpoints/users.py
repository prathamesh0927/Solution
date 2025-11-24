"""
User Management Endpoints

Admin endpoints for managing users.
Regular users can only view and update their own profile.
"""

from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user, get_current_admin_user, PaginationParams
from app.crud.user import user_crud
from app.models.user import User
from app.schemas.user import User as UserSchema, UserUpdate

router = APIRouter()


@router.get("/", response_model=List[UserSchema])
async def list_users(
    *,
    db: AsyncSession = Depends(get_db),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    List all users (admin only).
    
    Paginated list of all users in the system.
    
    Args:
        pagination: Page and size parameters
        
    Returns:
        List of users
    """
    users = await user_crud.get_multi(db, skip=pagination.skip, limit=pagination.limit)
    return users


@router.get("/{user_id}", response_model=UserSchema)
async def get_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get user by ID.
    
    Users can view their own profile.
    Admins can view any profile.
    
    Returns:
        User object
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permission: user can view self, admin can view anyone
    if user.id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return user


@router.put("/{user_id}", response_model=UserSchema)
async def update_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    user_in: UserUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update user.
    
    Users can update their own profile.
    Admins can update any profile.
    
    Returns:
        Updated user object
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permission
    if user.id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check email uniqueness if being updated
    if user_in.email and user_in.email != user.email:
        existing_user = await user_crud.get_by_email(db, email=user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Check username uniqueness if being updated
    if user_in.username and user_in.username != user.username:
        existing_user = await user_crud.get_by_username(db, username=user_in.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
    
    user = await user_crud.update(db, db_obj=user, obj_in=user_in)
    await db.commit()
    
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> None:
    """
    Delete user (admin only).
    
    Permanently removes user from system.
    Consider deactivation instead for data retention.
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent self-deletion
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    await user_crud.delete(db, id=user_id)
    await db.commit()


@router.post("/{user_id}/deactivate", response_model=UserSchema)
async def deactivate_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Deactivate user account (admin only).
    
    Soft disable - preserves data but prevents login.
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user = await user_crud.deactivate(db, user=user)
    await db.commit()
    
    return user


@router.post("/{user_id}/activate", response_model=UserSchema)
async def activate_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Activate user account (admin only).
    
    Re-enables previously deactivated account.
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user = await user_crud.activate(db, user=user)
    await db.commit()
    
    return user


@router.post("/{user_id}/make-admin", response_model=UserSchema)
async def make_admin(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    current_user: User = Depends(get_current_admin_user)
) -> Any:
    """
    Grant admin privileges (admin only).
    
    Elevates user to admin role.
    """
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already an admin"
        )
    
    user = await user_crud.make_admin(db, user=user)
    await db.commit()
    
    return user
