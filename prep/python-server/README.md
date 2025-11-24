# 📚 Library Management System

A comprehensive, production-ready Library Management System built with **FastAPI** and **SQLAlchemy 2.0**, implementing modern best practices, security measures, and design patterns.

## 🌟 Features

### Core Functionality
- **User Management**: Registration, authentication, role-based access control (Admin/User)
- **Book Management**: Complete CRUD operations with search and filtering
- **Author Management**: Author profiles with associated books
- **Borrowing System**: Track book loans, due dates, and returns
- **Review System**: Users can rate and review books
- **Search & Filter**: Advanced search across books, authors, and genres

### Technical Features
- **Authentication**: JWT-based authentication with access and refresh tokens
- **Authorization**: Role-based access control (RBAC)
- **Rate Limiting**: Redis-backed rate limiting to prevent abuse
- **Pagination**: Efficient pagination for large datasets
- **Validation**: Comprehensive input validation with Pydantic
- **Database Migrations**: Alembic for database version control
- **Logging**: Structured logging with rotation
- **Error Handling**: Consistent error responses and exception handling
- **CORS**: Configurable CORS for frontend integration
- **Security**: Password hashing, SQL injection prevention, XSS protection

### Design Patterns Implemented
- **Repository Pattern**: CRUD operations abstraction
- **Dependency Injection**: FastAPI's dependency system
- **Factory Pattern**: For creating complex objects
- **Strategy Pattern**: For flexible authentication methods
- **Unit of Work**: Database transaction management

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- Redis 7+ (for rate limiting)
- UV package manager

### Installation

1. **Install UV** (modern Python package manager):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. **Clone and setup**:
```bash
cd prep/python-server
uv sync
```

3. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

4. **Setup database**:
```bash
# Create PostgreSQL database
createdb library_db

# Run migrations
uv run alembic upgrade head
```

5. **Run the server**:
```bash
uv run uvicorn app.main:app --reload
```

6. **Access the API**:
- API Documentation: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc
- API: http://localhost:8000/api/v1

## 🏗️ Project Structure

```
prep/python-server/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/      # API route handlers
│   │       │   ├── auth.py     # Authentication endpoints
│   │       │   ├── users.py    # User management
│   │       │   ├── books.py    # Book operations
│   │       │   ├── authors.py  # Author operations
│   │       │   ├── borrowing.py # Borrowing system
│   │       │   └── reviews.py  # Review system
│   │       └── api.py          # API router aggregator
│   ├── core/
│   │   ├── config.py           # Configuration management
│   │   ├── security.py         # Security utilities (JWT, hashing)
│   │   ├── deps.py             # Dependency injection
│   │   └── logging.py          # Logging configuration
│   ├── db/
│   │   ├── base.py             # SQLAlchemy base models
│   │   ├── session.py          # Database session management
│   │   └── init_db.py          # Database initialization
│   ├── models/                 # SQLAlchemy ORM models
│   ├── schemas/                # Pydantic schemas for validation
│   ├── crud/                   # CRUD operations (Repository pattern)
│   ├── middleware/             # Custom middleware
│   └── utils/                  # Utility functions
├── alembic/                    # Database migrations
├── tests/                      # Test suite
├── pyproject.toml             # Project dependencies and config
├── .env.example               # Environment variables template
└── README.md
```

## 📖 API Documentation

### Authentication
```bash
# Register new user
POST /api/v1/auth/register

# Login
POST /api/v1/auth/login

# Refresh token
POST /api/v1/auth/refresh
```

### Books
```bash
# List books (with pagination, search, filter)
GET /api/v1/books?page=1&size=20&search=python

# Get book details
GET /api/v1/books/{book_id}

# Create book (admin only)
POST /api/v1/books

# Update book (admin only)
PUT /api/v1/books/{book_id}

# Delete book (admin only)
DELETE /api/v1/books/{book_id}
```

### Borrowing
```bash
# Borrow a book
POST /api/v1/borrowing/borrow

# Return a book
POST /api/v1/borrowing/return/{borrowing_id}

# My borrowed books
GET /api/v1/borrowing/my-books
```

### Reviews
```bash
# Add review
POST /api/v1/reviews

# Get book reviews
GET /api/v1/reviews/book/{book_id}
```

## 🔒 Security Features

1. **Password Security**: Bcrypt hashing with salt
2. **JWT Tokens**: Secure token-based authentication
3. **Rate Limiting**: Prevent brute force and DDoS attacks
4. **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
5. **CORS**: Configurable cross-origin resource sharing
6. **Input Validation**: Pydantic schemas for all inputs
7. **Environment Variables**: Sensitive data in environment files

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html

# Run specific test file
uv run pytest tests/api/test_auth.py
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📚 Learning Resources

This project demonstrates:
- **FastAPI**: Modern async Python web framework
- **SQLAlchemy 2.0**: Latest ORM features with async support
- **Alembic**: Database migration management
- **Pydantic V2**: Data validation and settings management
- **JWT**: Token-based authentication
- **Design Patterns**: Repository, Dependency Injection, Factory
- **SOLID Principles**: Clean architecture principles
- **Security Best Practices**: OWASP recommendations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run linting: `uv run black . && uv run ruff check .`
5. Submit a pull request

## 📄 License

MIT License - feel free to use this project for learning and production.

## 🎯 Next Steps

- [ ] Implement email notifications
- [ ] Add file upload for book covers
- [ ] Integrate payment system for late fees
- [ ] Add recommendation system
- [ ] Implement GraphQL API
- [ ] Add WebSocket support for real-time notifications

---

Built with ❤️ using FastAPI and SQLAlchemy
