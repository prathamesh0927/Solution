"""
Main FastAPI Application

This is the entry point for the Library Management System API.
Configures and initializes all application components.

Architecture:
1. FastAPI application instance
2. Middleware stack (CORS, rate limiting, error handling, logging)
3. API routers (v1 endpoints)
4. Database connection management
5. Startup/shutdown events
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import close_db, test_connection
from app.middleware.error_handler import setup_error_handlers
from app.middleware.rate_limit import setup_rate_limiting


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events:
    - Startup: Initialize logging, test database connection
    - Shutdown: Close database connections
    
    This replaces the deprecated @app.on_event decorators.
    
    Args:
        app: FastAPI application instance
    """
    # Startup
    print("🚀 Starting Library Management System...")
    
    # Setup logging
    setup_logging()
    
    # Test database connection
    print("📊 Testing database connection...")
    if await test_connection():
        print("✅ Database connection successful")
    else:
        print("❌ Database connection failed!")
        # In production, might want to exit here
    
    print(f"🌐 Server running at http://{settings.HOST}:{settings.PORT}")
    print(f"📖 API Documentation at http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🔧 Environment: {settings.ENVIRONMENT}")
    
    # Yield control to the application
    yield
    
    # Shutdown
    print("🛑 Shutting down Library Management System...")
    
    # Close database connections
    await close_db()
    
    print("✅ Shutdown complete")


# Create FastAPI application instance
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## 📚 Library Management System API
    
    A comprehensive, production-ready library management system built with FastAPI and SQLAlchemy.
    
    ### Features:
    
    * **User Management**: Registration, authentication, profile management
    * **Book Catalog**: Browse, search, and filter books
    * **Author Database**: Author information and book associations
    * **Borrowing System**: Borrow and return books with due date tracking
    * **Review System**: Rate and review books
    * **Admin Controls**: Manage users, books, and system settings
    
    ### Authentication:
    
    Most endpoints require authentication using JWT tokens.
    
    1. Register a new account at `/api/v1/auth/register`
    2. Login at `/api/v1/auth/login` to receive tokens
    3. Include access token in `Authorization: Bearer <token>` header
    
    ### Rate Limiting:
    
    API requests are rate limited to prevent abuse:
    - Default: 60 requests per minute per user/IP
    - Rate limit info included in response headers
    
    ### Support:
    
    For issues and questions, please refer to the README or contact support.
    """,
    # OpenAPI documentation URLs
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
    openapi_url="/openapi.json",  # OpenAPI schema
    # Lifespan events
    lifespan=lifespan,
    # Debug mode (only in development)
    debug=settings.DEBUG
)

# ============================================================================
# MIDDLEWARE CONFIGURATION
# ============================================================================

# 1. CORS (Cross-Origin Resource Sharing)
# Allows frontend applications from different origins to access the API
# Configure allowed origins in .env file
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,  # List of allowed origins
    allow_credentials=True,  # Allow cookies and authentication headers
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
    expose_headers=["X-Total-Count", "X-Rate-Limit-*"]  # Expose custom headers
)

# 2. Rate Limiting
# Protects API from abuse and ensures fair usage
# Uses Redis for distributed rate limiting
setup_rate_limiting(app)

# 3. Error Handling
# Provides consistent error responses
# Catches and formats all exceptions
setup_error_handlers(app)

# ============================================================================
# API ROUTERS
# ============================================================================

# Include API v1 router with prefix
# All v1 endpoints will be under /api/v1/*
app.include_router(
    api_router,
    prefix="/api/v1"
)

# ============================================================================
# ROOT ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint.
    
    Returns API information and links to documentation.
    """
    return {
        "message": "Library Management System API",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "docs": {
            "swagger": f"http://{settings.HOST}:{settings.PORT}/docs",
            "redoc": f"http://{settings.HOST}:{settings.PORT}/redoc"
        },
        "endpoints": {
            "auth": "/api/v1/auth",
            "users": "/api/v1/users",
            "books": "/api/v1/books",
            "authors": "/api/v1/authors",
            "borrowing": "/api/v1/borrowing",
            "reviews": "/api/v1/reviews"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Used by load balancers and monitoring tools to verify service is running.
    
    Returns:
        Service health status
    """
    # Test database connection
    db_status = "healthy" if await test_connection() else "unhealthy"
    
    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status
    }


# ============================================================================
# DEVELOPMENT ONLY
# ============================================================================

if __name__ == "__main__":
    """
    Run the application directly for development.
    
    In production, use: uvicorn app.main:app --host 0.0.0.0 --port 8000
    Or with uv: uv run uvicorn app.main:app --reload
    """
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,  # Auto-reload on code changes in debug mode
        log_level=settings.LOG_LEVEL.lower()
    )
