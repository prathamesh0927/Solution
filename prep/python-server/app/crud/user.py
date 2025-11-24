"""
User CRUD Operations

Specialized CRUD operations for User model.
Extends base CRUD with user-specific functionality.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    """
    CRUD operations for User model.
    
    Extends base CRUD with:
    - Email and username lookups
    - Password hashing on creation
    - Authentication verification
    """
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Used for login and uniqueness validation.
        
        Args:
            db: Database session
            email: User's email address
            
        Returns:
            User instance or None if not found
        """
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_by_username(self, db: AsyncSession, *, username: str) -> Optional[User]:
        """
        Get user by username.
        
        Args:
            db: Database session
            username: Username
            
        Returns:
            User instance or None if not found
        """
        result = await db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """
        Create a new user with hashed password.
        
        Overrides base create to hash the password before storing.
        
        Args:
            db: Database session
            obj_in: UserCreate schema
            
        Returns:
            Created User instance
        """
        # Create user object with hashed password
        db_obj = User(
            email=obj_in.email,
            username=obj_in.username,
            hashed_password=get_password_hash(obj_in.password),
            full_name=obj_in.full_name,
            is_active=True,
            is_admin=False  # Default to non-admin
        )
        
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def authenticate(
        self,
        db: AsyncSession,
        *,
        email: str,
        password: str
    ) -> Optional[User]:
        """
        Authenticate a user with email and password.
        
        Used during login to verify credentials.
        
        Args:
            db: Database session
            email: User's email
            password: Plain text password
            
        Returns:
            User instance if authentication successful, None otherwise
        """
        # Get user by email
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        
        # Verify password
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    async def update_password(
        self,
        db: AsyncSession,
        *,
        user: User,
        new_password: str
    ) -> User:
        """
        Update user's password.
        
        Hashes the new password before storing.
        
        Args:
            db: Database session
            user: User instance
            new_password: New plain text password
            
        Returns:
            Updated User instance
        """
        user.hashed_password = get_password_hash(new_password)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user
    
    async def is_active(self, user: User) -> bool:
        """
        Check if user account is active.
        
        Args:
            user: User instance
            
        Returns:
            True if active, False otherwise
        """
        return user.is_active
    
    async def is_admin(self, user: User) -> bool:
        """
        Check if user has admin privileges.
        
        Args:
            user: User instance
            
        Returns:
            True if admin, False otherwise
        """
        return user.is_admin
    
    async def make_admin(self, db: AsyncSession, *, user: User) -> User:
        """
        Grant admin privileges to user.
        
        Args:
            db: Database session
            user: User instance
            
        Returns:
            Updated User instance
        """
        user.is_admin = True
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user
    
    async def deactivate(self, db: AsyncSession, *, user: User) -> User:
        """
        Deactivate user account.
        
        Soft disable - user data is preserved but they cannot log in.
        
        Args:
            db: Database session
            user: User instance
            
        Returns:
            Updated User instance
        """
        user.is_active = False
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user
    
    async def activate(self, db: AsyncSession, *, user: User) -> User:
        """
        Activate user account.
        
        Args:
            db: Database session
            user: User instance
            
        Returns:
            Updated User instance
        """
        user.is_active = True
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user


# Global instance - singleton pattern
user_crud = CRUDUser(User)
