"""
API v1 Router Aggregator

Combines all v1 endpoint routers into a single router.
This allows versioning and easier organization.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, books, authors, borrowing, reviews

# Create main API router
api_router = APIRouter()

# Include all endpoint routers with their prefixes and tags
# Tags are used to group endpoints in OpenAPI documentation

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

api_router.include_router(
    books.router,
    prefix="/books",
    tags=["Books"]
)

api_router.include_router(
    authors.router,
    prefix="/authors",
    tags=["Authors"]
)

api_router.include_router(
    borrowing.router,
    prefix="/borrowing",
    tags=["Borrowing"]
)

api_router.include_router(
    reviews.router,
    prefix="/reviews",
    tags=["Reviews"]
)
