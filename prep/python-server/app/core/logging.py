"""
Logging Configuration Module

Sets up structured logging for the application with:
1. Console output (for development)
2. File output with rotation (for production)
3. JSON formatting (for log aggregation systems)
4. Request ID tracking (for distributed tracing)

Logging best practices:
- Different log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Structured logging for easy parsing
- Log rotation to prevent disk fill-up
- Context propagation (request IDs, user IDs)
"""

import logging
import sys
from pathlib import Path
from typing import Any

from app.core.config import settings

# Create logs directory if it doesn't exist
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


class StructuredFormatter(logging.Formatter):
    """
    Custom formatter that adds structure to log messages.
    
    Adds context like timestamp, level, module, and can include
    request IDs and user IDs when available.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record with structured information.
        
        Args:
            record: Log record to format
            
        Returns:
            Formatted log string
        """
        # Add custom fields if available
        if not hasattr(record, 'request_id'):
            record.request_id = 'N/A'
        if not hasattr(record, 'user_id'):
            record.user_id = 'N/A'
            
        return super().format(record)


def setup_logging() -> None:
    """
    Configure application-wide logging.
    
    Sets up:
    1. Root logger with appropriate level
    2. Console handler for development
    3. File handler with rotation for production
    4. Custom formatting with context
    
    Call this function once at application startup.
    """
    
    # Get log level from settings
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Create formatters
    # Detailed format for files
    detailed_formatter = StructuredFormatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(request_id)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Simpler format for console
    console_formatter = StructuredFormatter(
        fmt='%(levelname)-8s | %(name)s | %(message)s'
    )
    
    # Console Handler (for development and debugging)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # File Handler (for production logging)
    try:
        # Use RotatingFileHandler to prevent log files from growing too large
        from logging.handlers import RotatingFileHandler
        
        file_handler = RotatingFileHandler(
            settings.LOG_FILE,
            maxBytes=10485760,  # 10MB per file
            backupCount=5,  # Keep 5 backup files
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(file_handler)
    except Exception as e:
        # If file logging fails, log to console only
        root_logger.error(f"Failed to setup file logging: {e}")
    
    # Reduce noise from external libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    root_logger.info(
        f"Logging configured: level={settings.LOG_LEVEL}, "
        f"environment={settings.ENVIRONMENT}"
    )


# Logger instance for this module
logger = logging.getLogger(__name__)


class LoggerAdapter(logging.LoggerAdapter):
    """
    Logger adapter that adds context to log messages.
    
    Useful for adding request-specific information like:
    - Request ID (for tracing requests across services)
    - User ID (for user-specific debugging)
    - Session ID (for session tracking)
    
    Usage:
        logger = LoggerAdapter(logging.getLogger(__name__), {'request_id': '123'})
        logger.info("Processing request")  # Will include request_id in log
    """
    
    def process(self, msg: str, kwargs: Any) -> tuple[str, Any]:
        """
        Process log message to include context.
        
        Args:
            msg: Log message
            kwargs: Keyword arguments
            
        Returns:
            Tuple of (message, kwargs) with added context
        """
        # Add extra context to the log record
        if 'extra' not in kwargs:
            kwargs['extra'] = {}
        kwargs['extra'].update(self.extra)
        return msg, kwargs


def get_logger(name: str, **context: Any) -> logging.Logger | LoggerAdapter:
    """
    Get a logger instance with optional context.
    
    Args:
        name: Logger name (typically __name__ of the module)
        **context: Additional context to include in logs
        
    Returns:
        Logger or LoggerAdapter instance
        
    Example:
        logger = get_logger(__name__, request_id="abc123")
        logger.info("Processing request")
    """
    base_logger = logging.getLogger(name)
    
    if context:
        return LoggerAdapter(base_logger, context)
    
    return base_logger
