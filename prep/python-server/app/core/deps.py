"""
Dependency Injection Module

Contains reusable dependencies for FastAPI endpoints using Dependency Injection pattern.
FastAPI's DI system allows us to:
1. Share database sessions across endpoints
2. Extract and validate authentication tokens
3. Check user permissions
4. Inject common parameters (pagination, filtering)

Benefits of DI:
- Code reusability (DRY principle)
- Easy testing (can inject mocks)
- Centralized logic (auth, db access)
- Clear dependencies (explicit in function signatures)
"""

from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_token
from app.db.session import async_session
from app.models.user import User
from app.crud.user import user_crud

# Security scheme for JWT Bearer tokens
# This tells FastAPI to look for "Authorization: Bearer <token>" header
security = HTTPBearer()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency that provides a database session.
    
    This is a generator function that:
    1. Creates a new database session
    2. Yields it to the endpoint
    3. Closes it when the endpoint completes (even if an error occurs)
    
    Usage in endpoint:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            # Use db here
            pass
    
    Benefits:
    - Automatic session management (no forgotten closes)
    - Transaction management
    - Connection pooling
    - Thread safety
    
    Yields:
        AsyncSession: SQLAlchemy async session
    """
    async with async_session() as session:
        try:
            yield session
            # If no exception, commit any pending changes
            await session.commit()
        except Exception:
            # If exception occurs, rollback to maintain data integrity
            await session.rollback()
            raise
        finally:
            # Always close the session
            await session.close()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency that extracts and validates the current authenticated user.
    
    Flow:
    1. Extract JWT token from Authorization header
    2. Verify token signature and expiration
    3. Extract user ID from token
    4. Load user from database
    5. Verify user is active
    
    Args:
        credentials: HTTP Bearer token from request header
        db: Database session
        
    Returns:
        User: Authenticated user object
        
    Raises:
        HTTPException: If token is invalid or user not found
        
    Usage:
        @app.get("/me")
        async def get_me(current_user: User = Depends(get_current_user)):
            return current_user
    """
    # Extract token from credentials
    token = credentials.credentials
    
    # Verify token and extract user ID
    user_id = verify_token(token, token_type="access")
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Load user from database
    user = await user_crud.get(db, id=int(user_id))
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that ensures user is active.
    
    This is an additional check on top of get_current_user.
    Useful for endpoints that require explicitly active users.
    
    Args:
        current_user: User from get_current_user dependency
        
    Returns:
        User: Active user
        
    Raises:
        HTTPException: If user is not active
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency that ensures user is an administrator.
    
    This implements role-based access control (RBAC).
    Use this dependency for admin-only endpoints.
    
    Args:
        current_user: User from get_current_user dependency
        
    Returns:
        User: Admin user
        
    Raises:
        HTTPException: If user is not an admin
        
    Usage:
        @app.delete("/users/{user_id}")
        async def delete_user(
            user_id: int,
            admin: User = Depends(get_current_admin_user)
        ):
            # Only admins can access this endpoint
            pass
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user doesn't have enough privileges"
        )
    return current_user


class CommonQueryParams:
    """
    Reusable query parameters for pagination and filtering.
    
    This class demonstrates the Dependency Injection pattern for common parameters.
    Instead of repeating these parameters in every endpoint, we define them once.
    
    Usage:
        @app.get("/items")
        async def get_items(commons: CommonQueryParams = Depends()):
            # Access commons.skip, commons.limit, commons.q
            pass
    """
    
    def __init__(
        self,
        skip: int = 0,
        limit: int = 20,
        q: Optional[str] = None
    ):
        """
        Initialize common query parameters.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            q: Optional search query string
        """
        self.skip = skip
        self.limit = min(limit, 100)  # Cap at 100 to prevent abuse
        self.q = q


class PaginationParams:
    """
    Pagination parameters using page-based approach.
    
    Instead of skip/limit, uses page/size which is more intuitive for users.
    
    Usage:
        @app.get("/items")
        async def get_items(pagination: PaginationParams = Depends()):
            skip = (pagination.page - 1) * pagination.size
            # Use skip and pagination.size for database query
    """
    
    def __init__(
        self,
        page: int = 1,
        size: int = 20
    ):
        """
        Initialize pagination parameters.
        
        Args:
            page: Page number (1-indexed)
            size: Number of items per page
        """
        # Ensure page is at least 1
        self.page = max(1, page)
        # Cap size to prevent abuse (max 100 items per page)
        self.size = min(max(1, size), 100)
    
    @property
    def skip(self) -> int:
        """Calculate number of records to skip."""
        return (self.page - 1) * self.size
    
    @property
    def limit(self) -> int:
        """Get the limit (same as size)."""
        return self.size


def check_token_type(token: str, expected_type: str) -> str:
    """
    Verify token is of expected type.
    
    Useful for endpoints that require specific token types
    (e.g., refresh token endpoint should only accept refresh tokens).
    
    Args:
        token: JWT token string
        expected_type: Expected token type ("access" or "refresh")
        
    Returns:
        User ID from token
        
    Raises:
        HTTPException: If token is invalid or wrong type
    """
    user_id = verify_token(token, token_type=expected_type)
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid {expected_type} token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user_id
