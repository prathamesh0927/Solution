"""
Base CRUD Operations - Repository Pattern

This module implements the Repository pattern for database operations.
Benefits:
1. Abstraction: Hides database complexity from business logic
2. Reusability: Common operations defined once
3. Testability: Easy to mock for unit tests
4. Consistency: Standardized CRUD interface

Generic type parameters:
- ModelType: SQLAlchemy model class
- CreateSchemaType: Pydantic schema for creation
- UpdateSchemaType: Pydantic schema for updates
"""

from typing import Any, Dict, Generic, List, Optional, Type, TypeVar, Union

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

# Generic type variables for type safety
ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Base CRUD class with generic database operations.
    
    Implements common CRUD operations:
    - Create: Add new records
    - Read: Retrieve records (by ID, all, filtered)
    - Update: Modify existing records
    - Delete: Remove records
    
    Type-safe with generics for model and schema types.
    """
    
    def __init__(self, model: Type[ModelType]):
        """
        Initialize CRUD object.
        
        Args:
            model: SQLAlchemy model class
        """
        self.model = model
    
    async def get(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        """
        Get a single record by ID.
        
        Args:
            db: Database session
            id: Record ID
            
        Returns:
            Model instance or None if not found
            
        Example:
            user = await user_crud.get(db, id=1)
        """
        result = await db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """
        Get multiple records with pagination.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of model instances
            
        Example:
            users = await user_crud.get_multi(db, skip=0, limit=20)
        """
        result = await db.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_count(self, db: AsyncSession) -> int:
        """
        Get total count of records.
        
        Useful for pagination metadata.
        
        Args:
            db: Database session
            
        Returns:
            Total count of records
        """
        result = await db.execute(
            select(func.count()).select_from(self.model)
        )
        return result.scalar_one()
    
    async def create(
        self,
        db: AsyncSession,
        *,
        obj_in: CreateSchemaType
    ) -> ModelType:
        """
        Create a new record.
        
        Args:
            db: Database session
            obj_in: Pydantic schema with creation data
            
        Returns:
            Created model instance
            
        Example:
            user_in = UserCreate(email="user@example.com", ...)
            user = await user_crud.create(db, obj_in=user_in)
        """
        # Convert Pydantic model to dict
        obj_in_data = jsonable_encoder(obj_in)
        
        # Create SQLAlchemy model instance
        db_obj = self.model(**obj_in_data)
        
        # Add to session and flush to get ID
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: Union[UpdateSchemaType, Dict[str, Any]]
    ) -> ModelType:
        """
        Update an existing record.
        
        Only updates fields that are provided (partial update).
        
        Args:
            db: Database session
            db_obj: Existing model instance
            obj_in: Pydantic schema or dict with update data
            
        Returns:
            Updated model instance
            
        Example:
            user = await user_crud.get(db, id=1)
            user_in = UserUpdate(full_name="New Name")
            user = await user_crud.update(db, db_obj=user, obj_in=user_in)
        """
        # Get current object data
        obj_data = jsonable_encoder(db_obj)
        
        # Handle both Pydantic models and dicts
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            # exclude_unset=True means only update provided fields
            update_data = obj_in.model_dump(exclude_unset=True)
        
        # Update object attributes
        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        
        # Flush changes to database
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        
        return db_obj
    
    async def delete(self, db: AsyncSession, *, id: int) -> Optional[ModelType]:
        """
        Delete a record by ID.
        
        Args:
            db: Database session
            id: Record ID
            
        Returns:
            Deleted model instance or None if not found
            
        Example:
            deleted_user = await user_crud.delete(db, id=1)
        """
        # Get the object first
        obj = await self.get(db, id=id)
        if obj:
            await db.delete(obj)
            await db.flush()
        return obj
    
    async def exists(self, db: AsyncSession, id: int) -> bool:
        """
        Check if a record exists.
        
        More efficient than get() when you only need existence check.
        
        Args:
            db: Database session
            id: Record ID
            
        Returns:
            True if exists, False otherwise
        """
        result = await db.execute(
            select(func.count()).select_from(self.model).where(self.model.id == id)
        )
        count = result.scalar_one()
        return count > 0
