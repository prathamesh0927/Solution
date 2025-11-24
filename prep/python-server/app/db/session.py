"""
Database Session Management

Configures SQLAlchemy async engine and session factory.
This module is critical for database operations.

Key concepts:
1. Async Engine: Handles async database connections
2. Session Factory: Creates new database sessions
3. Connection Pooling: Reuses database connections for performance
4. Context Manager: Automatic session lifecycle management

Architecture:
    Application -> SessionLocal -> Engine -> Database
                      ^
                      |
                   Connection Pool
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import settings

# Create async engine
# The engine is the core interface to the database
# It manages:
# 1. Connection pool
# 2. Dialect (PostgreSQL-specific SQL)
# 3. Async operations
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    
    # Connection pool configuration
    # Pool allows reusing connections instead of creating new ones (expensive)
    poolclass=QueuePool if settings.ENVIRONMENT != "testing" else NullPool,
    pool_size=settings.DATABASE_POOL_SIZE,  # Number of connections to keep
    max_overflow=settings.DATABASE_MAX_OVERFLOW,  # Max additional connections
    pool_pre_ping=True,  # Test connections before using (detect stale connections)
    
    # Echo SQL statements (useful for debugging, disable in production)
    echo=settings.DEBUG,
    
    # Async-specific settings
    future=True,  # Use SQLAlchemy 2.0 style
)

# Session factory
# Creates new session instances for database operations
# Each session represents a "workspace" for database operations
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't expire objects after commit (useful for async)
    autocommit=False,  # Explicit commit required (safer, more control)
    autoflush=False,  # Manual flush control
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database session with automatic cleanup.
    
    This is a context manager that:
    1. Creates a new session
    2. Yields it for use
    3. Commits changes if successful
    4. Rolls back on error
    5. Always closes the session
    
    Usage:
        async with get_session() as session:
            user = await session.get(User, user_id)
            user.email = "new@email.com"
            # Automatically commits and closes
            
    Yields:
        AsyncSession: Database session
    """
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """
    Initialize database.
    
    Creates all tables defined in SQLAlchemy models.
    
    WARNING: In production, use Alembic migrations instead!
    This is useful for:
    - Development/testing
    - Initial setup
    - Quick prototyping
    
    For production:
    - Use: alembic upgrade head
    - Migrations provide version control
    - Safer for schema changes
    """
    from app.db.base import Base
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    Close database connections.
    
    Properly shuts down the engine and closes all connections.
    Call this on application shutdown.
    
    Important for:
    - Clean shutdown
    - Releasing resources
    - Preventing connection leaks
    """
    await engine.dispose()


# Connection testing
async def test_connection() -> bool:
    """
    Test database connection.
    
    Useful for:
    - Health checks
    - Startup validation
    - Monitoring
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        async with async_session() as session:
            # Execute simple query to test connection
            await session.execute("SELECT 1")
            return True
    except Exception as e:
        import logging
        logging.error(f"Database connection failed: {e}")
        return False
