# 📚 FastAPI & SQLAlchemy Learning Guide

This document explains the key concepts, design patterns, and best practices used in this Library Management System.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Design Patterns](#design-patterns)
3. [FastAPI Core Concepts](#fastapi-core-concepts)
4. [SQLAlchemy 2.0](#sqlalchemy-20)
5. [Security Best Practices](#security-best-practices)
6. [API Design](#api-design)
7. [Testing Strategy](#testing-strategy)

---

## Architecture Overview

### Layered Architecture

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │  ← HTTP Endpoints, Request/Response
├─────────────────────────────────────┤
│      Schema Layer (Pydantic)        │  ← Validation & Serialization
├─────────────────────────────────────┤
│    Business Logic (CRUD/Service)    │  ← Repository Pattern
├─────────────────────────────────────┤
│     Data Layer (SQLAlchemy ORM)     │  ← Database Models
├─────────────────────────────────────┤
│         Database (PostgreSQL)        │  ← Data Storage
└─────────────────────────────────────┘
```

**Benefits:**
- **Separation of Concerns**: Each layer has a specific responsibility
- **Testability**: Easy to mock layers for unit testing
- **Maintainability**: Changes in one layer don't affect others
- **Scalability**: Can replace layers independently

### Project Structure

```
app/
├── api/                 # API endpoints
│   └── v1/
│       ├── endpoints/   # Route handlers
│       └── api.py       # Router aggregator
├── core/                # Core functionality
│   ├── config.py        # Configuration
│   ├── security.py      # JWT, hashing
│   └── deps.py          # Dependency injection
├── crud/                # CRUD operations (Repository pattern)
├── db/                  # Database configuration
├── models/              # SQLAlchemy ORM models
├── schemas/             # Pydantic schemas
├── middleware/          # Custom middleware
└── main.py             # Application entry point
```

---

## Design Patterns

### 1. Repository Pattern

**Location**: `app/crud/`

**Purpose**: Abstract database operations behind a clean interface

**Example**:
```python
# app/crud/base.py
class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model
    
    async def get(self, db: AsyncSession, id: Any) -> Optional[ModelType]:
        # Get by ID
        
    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100):
        # List with pagination
        
    async def create(self, db: AsyncSession, obj_in: CreateSchemaType):
        # Create new record
```

**Benefits**:
- **Abstraction**: Hide database complexity
- **Reusability**: Common operations defined once
- **Testability**: Easy to mock for tests
- **Consistency**: Standardized CRUD interface

### 2. Dependency Injection

**Location**: `app/core/deps.py`, FastAPI's `Depends()`

**Purpose**: Inject dependencies into endpoints automatically

**Example**:
```python
# Dependency definition
async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    # Verify token and return user
    pass

# Usage in endpoint
@app.get("/items")
async def get_items(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # current_user and db are automatically injected
    pass
```

**Benefits**:
- **Testability**: Easy to inject mocks
- **Reusability**: DRY principle
- **Clear Dependencies**: Explicit in function signature

### 3. Factory Pattern (Implicit)

**Location**: `app/db/session.py`

**Purpose**: Create database sessions consistently

**Example**:
```python
# Session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Usage
async with async_session() as session:
    # Use session
    pass
```

### 4. Strategy Pattern (Implicit)

**Location**: Middleware, authentication strategies

**Purpose**: Different algorithms for same operation

**Example**: Different authentication methods (JWT, OAuth, API Key) could use strategy pattern

### 5. Singleton Pattern

**Location**: `app/core/config.py`

**Purpose**: Single instance of configuration

**Example**:
```python
# Created once at module import
settings = Settings()

# Used everywhere
from app.core.config import settings
```

---

## FastAPI Core Concepts

### 1. Path Operations (Routes)

```python
@app.get("/books/{book_id}")  # Path parameter
async def get_book(
    book_id: int,                          # Path param (required)
    include_reviews: bool = False,         # Query param (optional)
    current_user: User = Depends(get_current_user)  # Dependency
) -> BookSchema:
    # FastAPI automatically:
    # 1. Validates book_id is an integer
    # 2. Parses include_reviews from query string
    # 3. Injects current_user
    # 4. Validates response matches BookSchema
    pass
```

### 2. Request Body Validation

```python
@app.post("/books")
async def create_book(
    book_in: BookCreate  # Pydantic model
) -> BookSchema:
    # FastAPI automatically:
    # 1. Parses JSON body
    # 2. Validates against BookCreate schema
    # 3. Returns 422 if validation fails
    pass
```

### 3. Response Models

```python
@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int) -> Any:
    # Response is automatically:
    # 1. Validated against User schema
    # 2. Serialized to JSON
    # 3. Documented in OpenAPI
    return user_from_db
```

### 4. Automatic API Documentation

FastAPI generates interactive documentation automatically:
- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI Schema**: `/openapi.json`

### 5. Async/Await

```python
# Async endpoint
@app.get("/books")
async def list_books():
    # Can use await for I/O operations
    books = await book_crud.get_multi(db)
    return books

# Async is beneficial for:
# - Database queries
# - External API calls
# - File I/O
```

---

## SQLAlchemy 2.0

### 1. Declarative Models

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "user"
    
    # Type-safe column definitions
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
```

**Key Features**:
- **Type Annotations**: `Mapped[type]` for IDE support
- **Automatic Table Naming**: Generated from class name
- **Declarative Style**: Clean, readable code

### 2. Relationships

```python
class User(Base):
    # One-to-many
    borrowings: Mapped[List["Borrowing"]] = relationship(
        "Borrowing",
        back_populates="user",
        cascade="all, delete-orphan"  # Delete borrowings when user deleted
    )

class Borrowing(Base):
    # Many-to-one
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    user: Mapped["User"] = relationship("User", back_populates="borrowings")
```

**Relationship Types**:
- **One-to-Many**: User → Borrowings
- **Many-to-One**: Borrowing → User
- **Many-to-Many**: Book ↔ Author (through BookAuthor)

### 3. Async Queries

```python
# Select
result = await db.execute(select(User).where(User.email == email))
user = result.scalar_one_or_none()

# Insert
user = User(email="test@example.com")
db.add(user)
await db.flush()  # Get ID without committing

# Update
user.email = "new@example.com"
await db.flush()

# Delete
await db.delete(user)
await db.commit()
```

### 4. Query Building

```python
# Simple query
stmt = select(Book).where(Book.category == "Fantasy")

# Multiple conditions
stmt = select(Book).where(
    and_(
        Book.available_copies > 0,
        Book.category == "Fantasy"
    )
)

# Join
stmt = (
    select(Book)
    .join(BookAuthor)
    .join(Author)
    .where(Author.name == "J.K. Rowling")
)

# Pagination
stmt = stmt.offset(skip).limit(limit)

# Execute
result = await db.execute(stmt)
books = result.scalars().all()
```

---

## Security Best Practices

### 1. Password Hashing

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hashing (on registration)
hashed = pwd_context.hash(plain_password)

# Verification (on login)
is_valid = pwd_context.verify(plain_password, hashed_password)
```

**Why Bcrypt?**
- Slow by design (prevents brute force)
- Automatic salt generation
- Configurable work factor

### 2. JWT Tokens

```python
from jose import jwt

# Create token
payload = {
    "sub": str(user_id),
    "exp": datetime.utcnow() + timedelta(minutes=30)
}
token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

# Verify token
payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
user_id = payload["sub"]
```

**Token Types**:
- **Access Token**: Short-lived (30 mins), used for API requests
- **Refresh Token**: Long-lived (7 days), used to get new access tokens

### 3. Role-Based Access Control (RBAC)

```python
# Dependencies
async def get_current_user(...) -> User:
    # Verify token, return user
    pass

async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    if not current_user.is_admin:
        raise HTTPException(403, "Not enough permissions")
    return current_user

# Usage
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(get_current_admin_user)  # Only admins
):
    pass
```

### 4. Rate Limiting

```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.get("/endpoint")
@limiter.limit("10/minute")  # Max 10 requests per minute
async def endpoint():
    pass
```

### 5. Input Validation

```python
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8)  # Min 8 chars
    age: int = Field(..., gt=0, lt=150)  # Between 0 and 150
```

---

## API Design

### 1. RESTful Principles

```
GET    /books          # List books
GET    /books/{id}     # Get specific book
POST   /books          # Create book
PUT    /books/{id}     # Update book
DELETE /books/{id}     # Delete book
```

### 2. Pagination

```python
class PaginationParams:
    def __init__(self, page: int = 1, size: int = 20):
        self.page = max(1, page)
        self.size = min(max(1, size), 100)
    
    @property
    def skip(self) -> int:
        return (self.page - 1) * self.size
```

### 3. Search & Filtering

```
GET /books?search=harry&category=fantasy&available_only=true
```

### 4. Error Handling

```python
# Consistent error format
{
    "error": {
        "code": 404,
        "message": "Book not found",
        "type": "not_found"
    }
}
```

### 5. Versioning

```
/api/v1/books  # Version 1
/api/v2/books  # Version 2 (when breaking changes needed)
```

---

## Testing Strategy

### 1. Test Fixtures

```python
@pytest.fixture
async def db_session():
    # Provide test database session
    pass

@pytest.fixture
async def admin_token(client):
    # Create admin and return token
    pass
```

### 2. Test Organization

```
tests/
├── test_auth.py       # Authentication tests
├── test_books.py      # Book endpoint tests
├── test_users.py      # User endpoint tests
└── conftest.py        # Shared fixtures
```

### 3. Example Test

```python
@pytest.mark.asyncio
async def test_create_book(client, admin_token):
    response = await client.post(
        "/api/v1/books",
        json={
            "title": "Test Book",
            "isbn": "1234567890",
            "total_copies": 5
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    
    assert response.status_code == 201
    assert response.json()["title"] == "Test Book"
```

---

## Key Takeaways

1. **FastAPI** provides automatic validation, documentation, and async support
2. **SQLAlchemy 2.0** offers type-safe, modern ORM with async support
3. **Repository Pattern** abstracts database operations
4. **Dependency Injection** promotes clean, testable code
5. **Pydantic** handles validation and serialization
6. **JWT** provides stateless authentication
7. **Alembic** manages database migrations
8. **Docker** enables easy deployment

## Further Learning

- **FastAPI Tutorial**: https://fastapi.tiangolo.com/tutorial/
- **SQLAlchemy 2.0**: https://docs.sqlalchemy.org/en/20/
- **Pydantic V2**: https://docs.pydantic.dev/latest/
- **Async Python**: https://realpython.com/async-io-python/
- **REST API Design**: https://restfulapi.net/
- **Database Design**: https://www.postgresql.org/docs/

## Practice Exercises

1. Add a "wishlist" feature for users
2. Implement book reservations
3. Add email notifications for due dates
4. Create analytics endpoints
5. Add file upload for book covers
6. Implement full-text search
7. Add GraphQL endpoint
8. Create WebSocket notifications
