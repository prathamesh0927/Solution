"""
FastAPI + SQLAlchemy Essential Patterns Reference
==================================================
All key patterns in one file for learning and memorization.
Study each section to understand the WHY and HOW.
"""

# ============================================================================
# 1. IMPORTS - Group by category
# ============================================================================
from datetime import datetime, timedelta
from typing import Any, List, Optional, AsyncGenerator, Generic, TypeVar

from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from pydantic_settings import BaseSettings

from sqlalchemy import String, Integer, Boolean, ForeignKey, select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from passlib.context import CryptContext  # Password hashing
from jose import jwt, JWTError  # JWT tokens


# ============================================================================
# 2. CONFIGURATION - Pydantic Settings
# ============================================================================
class Settings(BaseSettings):
    """Environment-based configuration. Auto-loads from .env"""
    APP_NAME: str = "Library Management System"
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/dbname"
    SECRET_KEY: str  # Required
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    model_config = ConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()


# ============================================================================
# 3. PASSWORD HASHING - Bcrypt
# ============================================================================
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ============================================================================
# 4. JWT TOKENS - Stateless Authentication
# ============================================================================
def create_access_token(user_id: int) -> str:
    """Create JWT with expiry"""
    payload = {
        "sub": str(user_id),  # Subject = user ID
        "exp": datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def verify_token(token: str) -> Optional[int]:
    """Verify JWT and return user ID"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return int(payload.get("sub"))
    except JWTError:
        return None


# ============================================================================
# 5. SQLALCHEMY MODELS - Type-safe ORM
# ============================================================================
class Base(DeclarativeBase):
    pass

class User(Base):
    """Example: Basic model with columns"""
    __tablename__ = "user"
    
    # KEY: Mapped[type] = mapped_column(...)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    username: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    
    # One-to-Many relationship
    borrowings: Mapped[List["Borrowing"]] = relationship(
        "Borrowing", back_populates="user", cascade="all, delete-orphan"
    )

class Book(Base):
    """Example: Model with relationships"""
    __tablename__ = "book"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(500))
    isbn: Mapped[Optional[str]] = mapped_column(String(13), unique=True, nullable=True)
    total_copies: Mapped[int] = mapped_column(Integer, default=1)
    available_copies: Mapped[int] = mapped_column(Integer, default=1)
    
    borrowings: Mapped[List["Borrowing"]] = relationship("Borrowing", back_populates="book")

class Borrowing(Base):
    """Example: Many-to-One with Foreign Keys"""
    __tablename__ = "borrowing"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    
    # Foreign keys - KEY: ForeignKey("table.column")
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    
    borrowed_date: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    due_date: Mapped[datetime]
    status: Mapped[str] = mapped_column(String(20), default="borrowed")
    
    # Many-to-One relationships
    user: Mapped["User"] = relationship("User", back_populates="borrowings")
    book: Mapped["Book"] = relationship("Book", back_populates="borrowings")


# ============================================================================
# 6. PYDANTIC SCHEMAS - Validation
# ============================================================================
class UserCreate(BaseModel):
    """Request schema - Input validation"""
    email: EmailStr  # Auto email validation
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = Field(None, max_length=255)
    
    model_config = ConfigDict(str_strip_whitespace=True)

class UserUpdate(BaseModel):
    """Update schema - All fields optional"""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    
    model_config = ConfigDict(exclude_unset=True)

class UserResponse(BaseModel):
    """Response schema - Output serialization"""
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_admin: bool
    created_at: datetime
    # NOTE: Never include hashed_password
    
    model_config = ConfigDict(from_attributes=True)  # Allow ORM conversion


# ============================================================================
# 7. DATABASE SESSION - Async (PRODUCTION-READY)
# ============================================================================
"""
Database session management with connection pooling and error handling.

KEY CONCEPTS:
1. Engine - Creates and manages database connections
2. Session Factory - Creates session instances
3. Session - Represents a database transaction
4. Context Manager - Automatic cleanup with 'async with'
"""

# Create async engine with connection pooling
engine = create_async_engine(
    settings.DATABASE_URL,
    
    # ECHO - Log all SQL statements (use in development)
    echo=False,  # Set to True to see SQL queries
    
    # CONNECTION POOL SETTINGS
    # Pool keeps connections alive for reuse (faster than creating new ones)
    pool_size=5,  # Minimum number of connections to keep in pool
    max_overflow=10,  # Additional connections allowed beyond pool_size
    pool_timeout=30,  # Seconds to wait for connection from pool
    pool_recycle=3600,  # Recycle connections after 1 hour (prevents stale connections)
    pool_pre_ping=True,  # Test connection before using (detect disconnected connections)
    
    # ASYNC SETTINGS
    connect_args={
        "server_settings": {
            "application_name": "library_api",  # Shows in PostgreSQL logs
        },
        "timeout": 10,  # Connection timeout in seconds
    }
)

# Create session factory
# REMEMBER: This is NOT a session, it's a factory that creates sessions
async_session_maker = async_sessionmaker(
    bind=engine,  # Associate with our engine
    class_=AsyncSession,  # Use async session
    expire_on_commit=False,  # Don't expire objects after commit (allows access after commit)
    autoflush=True,  # Automatically flush before queries (keeps session synced)
    autocommit=False,  # Manual transaction control (we call commit() explicitly)
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides database session.
    
    USAGE:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            # Use db here
            users = await db.execute(select(User))
            return users.scalars().all()
    
    WHAT IT DOES:
    1. Creates a new database session from the pool
    2. Yields it to the endpoint function
    3. Automatically commits if no errors
    4. Automatically rolls back on errors
    5. Always closes the session (returns connection to pool)
    
    BENEFITS:
    - Automatic cleanup (no leaked connections)
    - Transaction management
    - Connection pooling (reuses connections)
    - Error handling
    
    REMEMBER:
    - Use 'yield' not 'return' (generator pattern)
    - Code after yield runs AFTER endpoint finishes
    - Always paired with async context manager
    """
    
    # Create session from factory
    # async with ensures cleanup even if error occurs
    async with async_session_maker() as session:
        try:
            # Yield session to the endpoint
            # Everything before this runs BEFORE endpoint
            yield session
            # Everything after this runs AFTER endpoint
            
            # If we get here, endpoint succeeded - commit transaction
            await session.commit()
            
        except Exception as e:
            # If error occurs in endpoint, rollback changes
            await session.rollback()
            
            # Re-raise exception so FastAPI can handle it
            # (FastAPI will return 500 error with proper logging)
            raise
            
        finally:
            # ALWAYS close session (even if error)
            # Returns connection to pool for reuse
            await session.close()


# Alternative: Simple version (FastAPI handles commit/rollback automatically)
async def get_db_simple() -> AsyncGenerator[AsyncSession, None]:
    """
    Simpler version - lets FastAPI context manager handle everything.
    
    REMEMBER: 'async with' automatically:
    - Commits on success
    - Rolls back on error
    - Closes session
    """
    async with async_session_maker() as session:
        yield session


# Advanced: Manual transaction control
async def get_db_manual_transaction() -> AsyncGenerator[AsyncSession, None]:
    """
    Advanced: Explicit transaction control with BEGIN.
    
    Use when you need explicit transaction boundaries.
    """
    async with async_session_maker() as session:
        async with session.begin():  # Explicit BEGIN
            yield session
            # Automatic COMMIT on success, ROLLBACK on error


# Utility: Test database connection
async def test_db_connection() -> bool:
    """
    Test if database is reachable.
    
    USAGE: Call on application startup to verify database connectivity.
    """
    try:
        async with async_session_maker() as session:
            # Simple query to test connection
            await session.execute(select(1))
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


# Utility: Close all connections (call on shutdown)
async def close_db_connections():
    """
    Close all database connections.
    
    USAGE: Call in FastAPI shutdown event.
    
    @app.on_event("shutdown")
    async def shutdown():
        await close_db_connections()
    """
    await engine.dispose()
    print("Database connections closed")


# ============================================================================
# 8. CRUD REPOSITORY - Generic Base Class
# ============================================================================
ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Generic CRUD operations"""
    
    def __init__(self, model: type[ModelType]):
        self.model = model
    
    async def get(self, db: AsyncSession, id: int) -> Optional[ModelType]:
        """Get by ID"""
        result = await db.execute(select(self.model).where(self.model.id == id))
        return result.scalar_one_or_none()
    
    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """List with pagination"""
        result = await db.execute(select(self.model).offset(skip).limit(limit))
        return list(result.scalars().all())
    
    async def create(self, db: AsyncSession, obj_in: CreateSchemaType) -> ModelType:
        """Create new record"""
        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(self, db: AsyncSession, db_obj: ModelType, obj_in: UpdateSchemaType) -> ModelType:
        """Update existing record"""
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj
    
    async def delete(self, db: AsyncSession, id: int) -> bool:
        """Delete by ID"""
        obj = await self.get(db, id=id)
        if obj:
            await db.delete(obj)
            await db.flush()
            return True
        return False

# Instance
user_crud = CRUDBase[User, UserCreate, UserUpdate](User)


# ============================================================================
# 9. QUERY PATTERNS - Common Queries
# ============================================================================
async def query_patterns(db: AsyncSession):
    """Essential query patterns to memorize"""
    
    # Simple WHERE
    stmt = select(User).where(User.email == "test@test.com")
    
    # Multiple conditions (AND)
    stmt = select(User).where(and_(User.is_active == True, User.is_admin == False))
    
    # OR conditions
    stmt = select(User).where(or_(User.email == "a@a.com", User.username == "user"))
    
    # LIKE search (case-insensitive)
    stmt = select(User).where(User.username.ilike(f"%search%"))
    
    # IN clause
    stmt = select(User).where(User.id.in_([1, 2, 3]))
    
    # JOIN
    stmt = select(Borrowing).join(User).where(User.email == "test@test.com")
    
    # ORDER BY
    stmt = select(User).order_by(User.created_at.desc())
    
    # Execute and get results
    result = await db.execute(stmt)
    users = result.scalars().all()  # List of objects


# ============================================================================
# 10. AUTHENTICATION DEPENDENCIES
# ============================================================================
security = HTTPBearer()  # Expects "Authorization: Bearer <token>"

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get authenticated user from JWT token"""
    user_id = verify_token(credentials.credentials)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await user_crud.get(db, id=user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    
    return user

async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Verify admin role"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin required")
    return current_user


# ============================================================================
# 11. FASTAPI ROUTING - All HTTP Methods
# ============================================================================
router = APIRouter(prefix="/api/v1", tags=["Users"])

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_in: UserCreate, db: AsyncSession = Depends(get_db)) -> Any:
    """POST - Create resource"""
    user_data = user_in.model_dump()
    user_data["hashed_password"] = hash_password(user_data.pop("password"))
    db_user = User(**user_data)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,  # Path parameter
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """GET - Read single resource"""
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Not found")
    if user.id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    return user

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),  # Query parameter with validation
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
) -> Any:
    """GET - List resources with pagination"""
    return await user_crud.get_multi(db, skip=skip, limit=limit)

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """PUT - Update resource"""
    user = await user_crud.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Not found")
    if user.id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    updated = await user_crud.update(db, db_obj=user, obj_in=user_in)
    await db.commit()
    return updated

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
) -> None:
    """DELETE - Delete resource"""
    success = await user_crud.delete(db, id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Not found")
    await db.commit()


# ============================================================================
# 12. APPLICATION SETUP
# ============================================================================
app = FastAPI(title="Library API", version="1.0.0", docs_url="/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(router)

@app.get("/")
async def root():
    return {"message": "API running", "docs": "/docs"}


# ============================================================================
# KEY PATTERNS TO MEMORIZE
# ============================================================================
"""
1. DEPENDENCY INJECTION:
   endpoint(db: AsyncSession = Depends(get_db))

2. AUTHENTICATION:
   endpoint(user: User = Depends(get_current_user))

3. PATH PARAMETER:
   @app.get("/items/{item_id}")
   endpoint(item_id: int)

4. QUERY PARAMETER:
   endpoint(skip: int = Query(0, ge=0))

5. REQUEST BODY:
   endpoint(data: SchemaCreate)

6. RESPONSE MODEL:
   @app.get("/items", response_model=List[ItemSchema])

7. STATUS CODE:
   @app.post("/items", status_code=201)

8. ERROR HANDLING:
   raise HTTPException(status_code=404, detail="Not found")

9. SQLALCHEMY QUERY:
   result = await db.execute(select(Model).where(...))
   objects = result.scalars().all()

10. COMMIT TRANSACTION:
    await db.commit()
    await db.refresh(obj)
"""
