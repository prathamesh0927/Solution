"""
Authentication Endpoints

Handles user registration, login, token refresh, and password management.

Security flow:
1. User registers with email/password
2. Password is hashed and stored
3. User logs in with credentials
4. Server returns JWT access + refresh tokens
5. Client uses access token for API requests
6. When access token expires, use refresh token to get new one
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db, get_current_user
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.crud.user import user_crud
from app.models.user import User
from app.schemas.token import Token
from app.schemas.user import User as UserSchema, UserCreate, UserLogin, PasswordChange

# Create router with prefix and tags for OpenAPI documentation
router = APIRouter()


@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: UserCreate
) -> Any:
    """
    Register a new user.
    
    Creates a new user account with hashed password.
    
    Validations:
    - Email must be unique
    - Username must be unique
    - Password minimum 8 characters
    
    Returns:
        Created user object (without password)
    """
    # Check if email already exists
    user = await user_crud.get_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    user = await user_crud.get_by_username(db, username=user_in.username)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create user
    user = await user_crud.create(db, obj_in=user_in)
    await db.commit()
    
    return user


@router.post("/login", response_model=Token)
async def login(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: UserLogin
) -> Any:
    """
    User login.
    
    Authenticates user with email and password.
    Returns JWT tokens for subsequent API requests.
    
    Flow:
    1. Verify email exists
    2. Verify password matches
    3. Check user is active
    4. Generate access + refresh tokens
    
    Returns:
        JWT access and refresh tokens
    """
    # Authenticate user
    user = await user_crud.authenticate(
        db,
        email=user_in.email,
        password=user_in.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )
    
    # Create tokens
    access_token = create_access_token(subject=str(user.id))
    refresh_token = create_refresh_token(subject=str(user.id))
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=Token)
async def refresh_token(
    *,
    db: AsyncSession = Depends(get_db),
    refresh_token: str
) -> Any:
    """
    Refresh access token.
    
    Uses refresh token to obtain new access token.
    Refresh tokens have longer expiry than access tokens.
    
    Args:
        refresh_token: Valid refresh token
    
    Returns:
        New JWT tokens
    """
    # Verify refresh token
    user_id = verify_token(refresh_token, token_type="refresh")
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Get user
    user = await user_crud.get(db, id=int(user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account"
        )
    
    # Create new tokens
    new_access_token = create_access_token(subject=str(user.id))
    new_refresh_token = create_refresh_token(subject=str(user.id))
    
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post("/change-password", response_model=UserSchema)
async def change_password(
    *,
    db: AsyncSession = Depends(get_db),
    password_change: PasswordChange,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Change user password.
    
    Requires authentication and current password verification.
    
    Security:
    - Must provide current password
    - New password must meet requirements
    - Old and new password must differ
    
    Returns:
        Updated user object
    """
    # Verify current password
    user = await user_crud.authenticate(
        db,
        email=current_user.email,
        password=password_change.current_password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password"
        )
    
    # Ensure new password is different
    if password_change.current_password == password_change.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )
    
    # Update password
    user = await user_crud.update_password(
        db,
        user=current_user,
        new_password=password_change.new_password
    )
    await db.commit()
    
    return user


@router.get("/me", response_model=UserSchema)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get current user information.
    
    Returns authenticated user's profile.
    Useful for client to verify token and get user data.
    
    Returns:
        Current user object
    """
    return current_user
