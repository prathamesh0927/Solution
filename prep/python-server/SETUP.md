# 🚀 Quick Setup Guide

This guide will help you get the Library Management System running quickly.

## Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- UV (Python package manager)

## Step-by-Step Setup

### 1. Install UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone and Navigate to Project

```bash
cd prep/python-server
```

### 3. Install Dependencies

```bash
uv sync
```

This will:
- Create a virtual environment
- Install all required packages
- Set up development tools

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Generate a secure secret key
uv run python scripts/generate_secret.py

# Edit .env and update:
# - SECRET_KEY (use the generated key)
# - DATABASE_URL (if different from default)
# - Other settings as needed
```

### 5. Setup Database

```bash
# Create PostgreSQL database
createdb library_db

# Or using psql
psql -U postgres -c "CREATE DATABASE library_db;"

# Run migrations to create tables
uv run alembic upgrade head
```

### 6. Initialize Sample Data

```bash
# Create admin user and sample data
uv run python scripts/init_db.py
```

This creates:
- Admin user (admin@library.com / admin123)
- Sample authors
- Sample books

### 7. Start Redis (if not running)

```bash
# macOS with Homebrew
brew services start redis

# Linux
sudo systemctl start redis

# Or run in Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### 8. Run the Application

```bash
# Development mode with auto-reload
uv run uvicorn app.main:app --reload

# Or
uv run python app/main.py
```

The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

## Docker Setup (Alternative)

If you prefer using Docker:

```bash
# Start all services (PostgreSQL, Redis, API)
docker-compose up -d

# View logs
docker-compose logs -f api

# Run migrations inside container
docker-compose exec api alembic upgrade head

# Initialize data
docker-compose exec api python scripts/init_db.py

# Stop services
docker-compose down
```

## Testing the API

### 1. Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

Save the `access_token` from the response.

### 3. List Books

```bash
curl http://localhost:8000/api/v1/books
```

### 4. Borrow a Book (requires authentication)

```bash
curl -X POST http://localhost:8000/api/v1/borrowing/borrow \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "book_id": 1,
    "notes": "First time reading!"
  }'
```

## Development Workflow

### Running Tests

```bash
# Install dev dependencies
uv sync --dev

# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html
```

### Code Formatting

```bash
# Format code with Black
uv run black app/

# Check with Ruff
uv run ruff check app/

# Type checking with mypy
uv run mypy app/
```

### Creating Migrations

```bash
# After modifying models, create a migration
uv run alembic revision --autogenerate -m "description of changes"

# Review the generated migration in alembic/versions/

# Apply migration
uv run alembic upgrade head

# Rollback if needed
uv run alembic downgrade -1
```

## Troubleshooting

### Database Connection Error

```bash
# Check PostgreSQL is running
psql -U library_user -d library_db

# Check DATABASE_URL in .env
# Format: postgresql://user:password@host:port/dbname
```

### Redis Connection Error

```bash
# Check Redis is running
redis-cli ping
# Should respond with "PONG"

# Check REDIS_URL in .env
# Format: redis://localhost:6379/0
```

### Import Errors

```bash
# Ensure you're using UV's virtual environment
uv sync

# Activate environment manually if needed
source .venv/bin/activate  # Unix
.venv\Scripts\activate     # Windows
```

### Port Already in Use

```bash
# Change PORT in .env
PORT=8001

# Or kill process on port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
```

## Next Steps

1. **Change Admin Password**: Login as admin and change the default password
2. **Configure Email**: Set up SMTP settings for notifications
3. **Production Setup**: Use environment-specific configurations
4. **Monitoring**: Set up logging and error tracking
5. **SSL/TLS**: Configure HTTPS for production

## Learn More

- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **Alembic**: https://alembic.sqlalchemy.org/
- **Pydantic**: https://docs.pydantic.dev/
- **UV**: https://github.com/astral-sh/uv

## Support

For issues or questions:
1. Check the README.md
2. Review API documentation at /docs
3. Check application logs in logs/app.log
