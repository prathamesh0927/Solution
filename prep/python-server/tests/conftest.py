"""
Pytest Configuration and Fixtures

Provides shared test fixtures for the test suite.
"""

import pytest
from typing import AsyncGenerator

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.main import app
from app.core.config import settings
from app.core.deps import get_db
from app.db.base import Base


# Test database URL (use separate database for testing)
TEST_DATABASE_URL = settings.DATABASE_URL.replace("library_db", "library_test_db")

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False
)

# Create test session factory
TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


@pytest.fixture(scope="session")
async def setup_database():
    """
    Setup test database.
    
    Creates all tables before tests and drops them after.
    """
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session(setup_database) -> AsyncGenerator[AsyncSession, None]:
    """
    Provide a test database session.
    
    Each test gets a fresh session with transaction rollback.
    """
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Provide an async HTTP client for testing endpoints.
    
    Overrides the get_db dependency to use test database.
    """
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def admin_token(client: AsyncClient, db_session: AsyncSession) -> str:
    """
    Create admin user and return authentication token.
    """
    from app.crud.user import user_crud
    from app.schemas.user import UserCreate
    
    # Create admin user
    admin_in = UserCreate(
        email="admin@test.com",
        username="admin",
        password="admin123",
        full_name="Admin User"
    )
    admin = await user_crud.create(db_session, obj_in=admin_in)
    admin = await user_crud.make_admin(db_session, user=admin)
    await db_session.commit()
    
    # Login to get token
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.com", "password": "admin123"}
    )
    
    return response.json()["access_token"]


@pytest.fixture
async def user_token(client: AsyncClient, db_session: AsyncSession) -> str:
    """
    Create regular user and return authentication token.
    """
    from app.crud.user import user_crud
    from app.schemas.user import UserCreate
    
    # Create user
    user_in = UserCreate(
        email="user@test.com",
        username="testuser",
        password="user123",
        full_name="Test User"
    )
    await user_crud.create(db_session, obj_in=user_in)
    await db_session.commit()
    
    # Login to get token
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "user@test.com", "password": "user123"}
    )
    
    return response.json()["access_token"]
