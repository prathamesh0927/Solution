"""
Rate Limiting Middleware

Prevents API abuse by limiting request rate per client.
Uses Redis for distributed rate limiting.

Benefits:
- Prevents brute force attacks
- Protects against DDoS
- Ensures fair resource usage
- Maintains service quality
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import settings


def get_identifier(request):
    """
    Get unique identifier for rate limiting.
    
    Uses:
    1. User ID if authenticated
    2. IP address if not authenticated
    
    This prevents logged-in users from sharing rate limits.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Unique identifier string
    """
    # Try to get user from request state (set by auth middleware)
    if hasattr(request.state, "user"):
        return f"user:{request.state.user.id}"
    
    # Fall back to IP address
    return get_remote_address(request)


# Create limiter instance
# Storage backend is Redis (configured in settings)
limiter = Limiter(
    key_func=get_identifier,
    default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
    storage_uri=settings.REDIS_URL,
    # Headers to include in rate limit response
    headers_enabled=True
)


# Rate limit decorator for specific endpoints
# Usage:
#   @router.get("/endpoint")
#   @limiter.limit("10/minute")
#   async def endpoint():
#       pass

def setup_rate_limiting(app):
    """
    Setup rate limiting for FastAPI app.
    
    Adds:
    - Global rate limiter
    - Rate limit exceeded handler
    - Rate limit state to app
    
    Args:
        app: FastAPI application instance
    """
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
