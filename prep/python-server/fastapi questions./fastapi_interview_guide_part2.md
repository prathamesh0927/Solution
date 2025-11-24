# FastAPI Interview Questions - Part 2 (Questions 26-50)

## DATABASE INTEGRATION

### 26. SQLAlchemy ORM with FastAPI

```python
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel

DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    email = Column(String)

Base.metadata.create_all(bind=engine)

class User(BaseModel):
    username: str
    email: str
    class Config:
        orm_mode = True

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/users/")
def create_user(user: User, db: Session = Depends(get_db)):
    db_user = UserDB(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

### 27. Async SQLAlchemy

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(DATABASE_URL)
async_session = async_sessionmaker(engine, class_=AsyncSession)

async def get_db():
    async with async_session() as session:
        yield session

@app.post("/users/")
async def create_user(user: User, db: AsyncSession = Depends(get_db)):
    db_user = UserDB(**user.dict())
    db.add(db_user)
    await db.commit()
    return db_user
```

### 28. MongoDB with Motor

```python
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

client = AsyncIOMotorClient("mongodb://localhost:27017")
db = client.mydatabase

@app.post("/users/")
async def create_user(user: dict):
    result = await db.users.insert_one(user)
    user["_id"] = str(result.inserted_id)
    return user
```

### 29. Connection Pooling

```python
engine = create_engine(
    "postgresql://user:pass@localhost/db",
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_pre_ping=True
)
```

### 30. Database Transactions

```python
@app.post("/transfer/")
async def transfer_money(from_id: int, to_id: int, amount: float, db: Session = Depends(get_db)):
    try:
        from_account = db.query(Account).filter(Account.id == from_id).first()
        to_account = db.query(Account).filter(Account.id == to_id).first()
        
        from_account.balance -= amount
        to_account.balance += amount
        
        db.commit()
        return {"status": "success"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
```

## WEBSOCKETS

### 31. Basic WebSocket

```python
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        print("Client disconnected")
```

### 32. WebSocket Connection Manager

```python
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def ws(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    await manager.broadcast(f"Client {client_id} joined")
```

### 33. WebSocket with Auth

```python
@app.websocket("/ws")
async def ws_auth(websocket: WebSocket, token: str = Query(...)):
    user = verify_token(token)
    if not user:
        await websocket.close(code=1008)
        return
    await websocket.accept()
```

## BACKGROUND TASKS

### 34. Background Tasks

```python
from fastapi import BackgroundTasks

def send_email(email: str):
    time.sleep(3)
    print(f"Email sent to {email}")

@app.post("/send/")
async def send(email: str, bg: BackgroundTasks):
    bg.add_task(send_email, email)
    return {"message": "scheduled"}
```

### 35. Celery Integration

```python
from celery import Celery

celery_app = Celery("tasks", broker="redis://localhost:6379/0")

@celery_app.task
def process_task(data):
    time.sleep(5)
    return {"result": data}

@app.post("/process/")
async def process(data: dict):
    task = process_task.delay(data)
    return {"task_id": task.id}
```

### 36. APScheduler

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

@app.on_event("startup")
async def startup():
    scheduler.add_job(my_job, "cron", hour=0)
    scheduler.start()
```

## TESTING

### 37. TestClient

```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "Hello"}
```

### 38. Pytest Fixtures

```python
import pytest

@pytest.fixture
def client():
    return TestClient(app)

def test_create_user(client):
    response = client.post("/users/", json={"username": "test"})
    assert response.status_code == 200
```

### 39. Async Testing

```python
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_root():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/")
    assert response.status_code == 200
```

### 40. Mocking Dependencies

```python
def mock_get_db():
    return MockDatabase()

app.dependency_overrides[get_db] = mock_get_db

def test_with_mock():
    response = client.get("/items/")
    assert response.status_code == 200
```

## MIDDLEWARE

### 41. Custom Middleware

```python
from starlette.middleware.base import BaseHTTPMiddleware

class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        response.headers["X-Time"] = str(time.time() - start)
        return response

app.add_middleware(TimingMiddleware)
```

### 42. Logging Middleware

```python
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"{request.method} {request.url}")
    response = await call_next(request)
    return response
```

### 43. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/limited")
@limiter.limit("5/minute")
async def limited(request: Request):
    return {"msg": "ok"}
```

### 44. CORS Middleware

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
```

### 45. Compression

```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

## CACHING & PERFORMANCE

### 46. Redis Caching

```python
import redis
import json

redis_client = redis.Redis()

@app.get("/cached/")
async def get_cached(key: str):
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    data = expensive_operation()
    redis_client.setex(key, 300, json.dumps(data))
    return data
```

### 47. Response Caching Decorator

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def expensive_function(param: str):
    return {"result": param}

@app.get("/compute/")
async def compute(value: str):
    return expensive_function(value)
```

### 48. Database Query Optimization

```python
from sqlalchemy.orm import joinedload

# Eager loading to avoid N+1
@app.get("/users/")
def get_users(db: Session = Depends(get_db)):
    return db.query(User).options(joinedload(User.posts)).all()
```

### 49. Pagination

```python
@app.get("/items/")
async def list_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    items = db.query(Item).offset(skip).limit(limit).all()
    total = db.query(Item).count()
    return {"items": items, "total": total, "skip": skip, "limit": limit}
```

### 50. Production Deployment

```python
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

# Run with Gunicorn + Uvicorn workers
# gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Environment configuration
import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    redis_url: str
    
    class Config:
        env_file = ".env"

settings = Settings()

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Monitoring
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

---

## KEY CONCEPTS SUMMARY

**Async vs Sync:**
- Use `async def` for I/O operations
- Use `def` for CPU-bound tasks

**Dependency Injection:**
- Reusable code with `Depends()`
- Can be nested and shared

**Security:**
- OAuth2, JWT, API Keys
- RBAC with dependencies

**Database:**
- SQLAlchemy ORM (sync/async)
- MongoDB with Motor
- Connection pooling

**WebSockets:**
- Real-time communication
- Connection management
- Broadcasting

**Background Tasks:**
- FastAPI BackgroundTasks
- Celery for heavy tasks
- APScheduler for cron

**Testing:**
- TestClient for sync
- httpx AsyncClient for async
- Pytest fixtures

**Performance:**
- Caching (Redis, LRU)
- Pagination
- Query optimization
- Compression

**Deployment:**
- Docker containers
- Uvicorn/Gunicorn
- Environment config
- Health checks
- Monitoring

