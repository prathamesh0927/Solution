# FastAPI Interview Preparation Guide

## Overview
This comprehensive guide covers **50 most frequently asked FastAPI interview questions** with detailed explanations and production-ready code examples.

## Document Structure

### 📘 [Part 1: Questions 1-25](./fastapi_interview_guide_part1.md)
**Topics Covered:**
- ✅ **Fundamentals** (Q1-5): FastAPI basics, async/await, Pydantic, documentation
- ✅ **Routing & Path Operations** (Q6-10): Path/query params, routers, versioning, file uploads
- ✅ **Request Handling** (Q11-15): Data types, validation, exceptions, response types
- ✅ **Dependency Injection** (Q16-20): Dependencies, classes, sub-dependencies, global deps
- ✅ **Authentication & Security** (Q21-25): OAuth2, JWT, API keys, RBAC, CORS

### 📗 [Part 2: Questions 26-50](./fastapi_interview_guide_part2.md)
**Topics Covered:**
- ✅ **Database Integration** (Q26-30): SQLAlchemy, async DB, MongoDB, pooling, transactions
- ✅ **WebSockets** (Q31-33): Real-time communication, connection management, auth
- ✅ **Background Tasks** (Q34-36): BackgroundTasks, Celery, APScheduler
- ✅ **Testing** (Q37-40): TestClient, pytest, async tests, mocking
- ✅ **Middleware** (Q41-45): Custom middleware, logging, rate limiting, CORS, compression
- ✅ **Performance & Production** (Q46-50): Caching, optimization, pagination, deployment

---

## Quick Reference

### Installation
```bash
pip install fastapi uvicorn[standard]
pip install sqlalchemy pydantic python-multipart
pip install python-jose[cryptography] passlib[bcrypt]
pip install redis celery motor  # Optional
```

### Basic App Structure
```
my_fastapi_app/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app initialization
│   ├── database.py       # Database configuration
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # Database operations
│   ├── dependencies.py   # Dependency injection
│   ├── routers/          # API routers
│   │   ├── __init__.py
│   │   ├── users.py
│   │   └── items.py
│   └── core/
│       ├── config.py     # Settings
│       └── security.py   # Auth utilities
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── alembic/              # Database migrations
├── .env                  # Environment variables
├── requirements.txt
└── Dockerfile
```

### Running FastAPI
```bash
# Development
uvicorn main:app --reload

# Production
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# With Docker
docker build -t myapp .
docker run -p 8000:8000 myapp
```

---

## Core Concepts Cheat Sheet

### 1. Request Parameters
```python
@app.get("/items/{item_id}")  # Path parameter
async def get_item(
    item_id: int,              # Path
    q: str = Query(None),      # Query parameter
    x_token: str = Header(...), # Header
    session: str = Cookie(None) # Cookie
):
    pass
```

### 2. Request Body
```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create(item: Item):
    return item
```

### 3. Response Model
```python
@app.get("/items/", response_model=List[Item])
async def list_items():
    return [{"name": "Item1", "price": 10.0}]
```

### 4. Dependency Injection
```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/")
async def read_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

### 5. Authentication
```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.get("/protected/")
async def protected(token: str = Depends(oauth2_scheme)):
    return {"token": token}
```

### 6. Background Tasks
```python
from fastapi import BackgroundTasks

@app.post("/send-email/")
async def send_email(email: str, bg: BackgroundTasks):
    bg.add_task(send_email_task, email)
    return {"message": "sent"}
```

### 7. WebSockets
```python
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    data = await websocket.receive_text()
    await websocket.send_text(f"Message: {data}")
```

### 8. Middleware
```python
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.time())
    return response
```

---

## Common Interview Topics

### Must-Know Concepts
1. **Async vs Sync**: When to use `async def` vs `def`
2. **Pydantic Validation**: Models, validators, Field constraints
3. **Dependency Injection**: How it works, use cases, testing
4. **OAuth2/JWT**: Implementation, token refresh, security
5. **Database Integration**: ORM setup, async queries, migrations
6. **Error Handling**: Custom exceptions, status codes
7. **Testing**: TestClient, fixtures, async tests
8. **CORS**: Configuration, security implications
9. **Performance**: Caching, pagination, query optimization
10. **Deployment**: Uvicorn vs Gunicorn, Docker, environment config

### Coding Challenges Often Asked
1. **CRUD API with database**
2. **JWT authentication system**
3. **File upload with validation**
4. **WebSocket chat application**
5. **Rate limiting implementation**
6. **Caching layer with Redis**
7. **Microservice communication**
8. **Background task processing**
9. **Role-based access control**
10. **API versioning strategy**

---

## Database Patterns

### SQLAlchemy Setup
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
```

### Async SQLAlchemy
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_async_engine("postgresql+asyncpg://user:password@localhost/db")
async_session = async_sessionmaker(engine, class_=AsyncSession)
```

### MongoDB
```python
from motor.motor_asyncio import AsyncIOMotorClient

client = AsyncIOMotorClient("mongodb://localhost:27017")
database = client.mydb
```

---

## Security Best Practices

1. **Password Hashing**
```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
hashed = pwd_context.hash("password")
```

2. **JWT Tokens**
```python
from jose import jwt
token = jwt.encode({"sub": username}, SECRET_KEY, algorithm="HS256")
```

3. **API Key Security**
```python
from fastapi.security import APIKeyHeader
api_key_header = APIKeyHeader(name="X-API-Key")
```

4. **HTTPS Only**
```python
# Always use HTTPS in production
# Configure reverse proxy (nginx) for SSL
```

---

## Testing Patterns

### Basic Test
```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
```

### Database Test with Fixtures
```python
@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)
```

### Async Test
```python
@pytest.mark.asyncio
async def test_async():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
```

---

## Performance Tips

1. **Use async for I/O operations**
2. **Implement caching (Redis)**
3. **Use connection pooling**
4. **Enable compression**
5. **Optimize database queries**
6. **Use background tasks**
7. **Implement pagination**
8. **Profile with monitoring tools**

---

## Production Checklist

- [ ] Environment variables for secrets
- [ ] Database connection pooling
- [ ] Error logging and monitoring
- [ ] Rate limiting
- [ ] CORS properly configured
- [ ] HTTPS enabled
- [ ] Health check endpoint
- [ ] Database migrations (Alembic)
- [ ] API documentation accessible
- [ ] Backup strategy
- [ ] Load balancing
- [ ] Caching layer
- [ ] CI/CD pipeline
- [ ] Unit and integration tests

---

## Additional Resources

### Official Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Uvicorn Documentation](https://www.uvicorn.org/)

### Useful Libraries
- **fastapi-users**: User authentication and management
- **fastapi-pagination**: Pagination helpers
- **fastapi-cache**: Caching decorators
- **fastapi-limiter**: Rate limiting
- **slowapi**: Another rate limiting option
- **fastapi-mail**: Email sending
- **fastapi-jwt-auth**: JWT authentication

### Tools
- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **Alembic**: Database migrations
- **Pytest**: Testing framework
- **HTTPie**: API testing
- **Postman**: API development

---

## Interview Preparation Tips

1. **Practice coding**: Implement a full CRUD API from scratch
2. **Understand async**: Know when and why to use async/await
3. **Security focus**: Be ready to explain authentication flows
4. **Database knowledge**: Understand ORM patterns and query optimization
5. **Testing mindset**: Show you can write testable code
6. **Production awareness**: Discuss deployment, scaling, monitoring
7. **Error handling**: Demonstrate robust error handling
8. **Code quality**: Follow best practices, type hints, documentation

---

## Common Pitfalls to Avoid

1. ❌ Not using `async def` for I/O operations
2. ❌ Forgetting to close database connections
3. ❌ Not validating input data properly
4. ❌ Hardcoding secrets in code
5. ❌ Ignoring CORS security
6. ❌ Not implementing rate limiting
7. ❌ Poor error handling
8. ❌ N+1 query problems
9. ❌ Not using response models
10. ❌ Missing tests

---

**Good luck with your FastAPI interviews! 🚀**
