# FastAPI Quick Reference Cheat Sheet

## Minimal FastAPI App
```python
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# Run: uvicorn main:app --reload
```

## HTTP Methods
```python
@app.get("/items/")      # Read
@app.post("/items/")     # Create
@app.put("/items/{id}")  # Update (full)
@app.patch("/items/{id}") # Update (partial)
@app.delete("/items/{id}") # Delete
```

## Path & Query Parameters
```python
@app.get("/users/{user_id}/items/")
async def read_item(
    user_id: int,                    # Path parameter (required)
    q: Optional[str] = None,         # Query parameter (optional)
    skip: int = Query(0, ge=0),      # Query with validation
    limit: int = Query(10, le=100)
):
    return {"user_id": user_id, "q": q}
```

## Request Body with Pydantic
```python
from pydantic import BaseModel, Field, EmailStr

class User(BaseModel):
    username: str = Field(..., min_length=3)
    email: EmailStr
    age: Optional[int] = Field(None, ge=0, le=120)

@app.post("/users/")
async def create_user(user: User):
    return user
```

## Response Model
```python
class UserOut(BaseModel):
    username: str
    email: str
    # password excluded

@app.post("/users/", response_model=UserOut)
async def create_user(user: UserIn):
    return user  # password automatically filtered
```

## Dependency Injection
```python
from fastapi import Depends

def common_params(q: Optional[str] = None, skip: int = 0):
    return {"q": q, "skip": skip}

@app.get("/items/")
async def read_items(commons: dict = Depends(common_params)):
    return commons
```

## Database with SQLAlchemy
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

engine = create_engine("sqlite:///./test.db")
SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users/")
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()
```

## Authentication (JWT)
```python
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
SECRET_KEY = "your-secret-key"

def create_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm="HS256")

def verify_token(token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    return payload

@app.get("/protected/")
async def protected(user: dict = Depends(verify_token)):
    return user
```

## Exception Handling
```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    return items[item_id]
```

## Custom Exception Handler
```python
from fastapi import Request
from fastapi.responses import JSONResponse

class CustomException(Exception):
    def __init__(self, name: str):
        self.name = name

@app.exception_handler(CustomException)
async def custom_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oops! {exc.name}"}
    )
```

## File Upload
```python
from fastapi import File, UploadFile

@app.post("/upload/")
async def upload(file: UploadFile = File(...)):
    contents = await file.read()
    return {"filename": file.filename, "size": len(contents)}
```

## Background Tasks
```python
from fastapi import BackgroundTasks

def write_log(message: str):
    with open("log.txt", "a") as f:
        f.write(message)

@app.post("/send/")
async def send(email: str, bg: BackgroundTasks):
    bg.add_task(write_log, f"Email to {email}")
    return {"message": "scheduled"}
```

## WebSockets
```python
from fastapi import WebSocket

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Echo: {data}")
```

## Middleware
```python
from starlette.middleware.base import BaseHTTPMiddleware

class CustomMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        # Before request
        response = await call_next(request)
        # After request
        response.headers["X-Custom"] = "value"
        return response

app.add_middleware(CustomMiddleware)
```

## CORS
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

## Testing
```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello"}
```

## Environment Configuration
```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## APIRouter
```python
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
async def read_users():
    return []

# In main.py
app.include_router(router)
```

## Response Status Codes
```python
from fastapi import status

@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(item: Item):
    return item

@app.delete("/items/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    return None
```

## Headers & Cookies
```python
from fastapi import Header, Cookie, Response

@app.get("/items/")
async def read_items(
    user_agent: str = Header(None),
    session: str = Cookie(None)
):
    return {"user_agent": user_agent}

@app.post("/login/")
async def login(response: Response):
    response.set_cookie(key="session", value="abc123")
    return {"message": "logged in"}
```

## Form Data
```python
from fastapi import Form

@app.post("/login/")
async def login(
    username: str = Form(...),
    password: str = Form(...)
):
    return {"username": username}
```

## Static Files
```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

## Lifespan Events
```python
@app.on_event("startup")
async def startup_event():
    print("Starting up...")

@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down...")
```

## Validation with Pydantic
```python
from pydantic import validator, root_validator

class User(BaseModel):
    username: str
    password: str
    confirm_password: str
    
    @validator('username')
    def username_alphanumeric(cls, v):
        assert v.isalnum(), 'must be alphanumeric'
        return v
    
    @root_validator
    def passwords_match(cls, values):
        pw1, pw2 = values.get('password'), values.get('confirm_password')
        if pw1 != pw2:
            raise ValueError('passwords do not match')
        return values
```

## Async Database
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_async_engine("postgresql+asyncpg://user:pass@localhost/db")

async def get_db():
    async with AsyncSession(engine) as session:
        yield session

@app.get("/users/")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()
```

## Rate Limiting (with slowapi)
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/limited")
@limiter.limit("5/minute")
async def limited_route(request: Request):
    return {"message": "ok"}
```

## Caching with Redis
```python
import redis
import json

r = redis.Redis(host='localhost', port=6379)

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    cached = r.get(f"item:{item_id}")
    if cached:
        return json.loads(cached)
    
    # Fetch from DB
    item = fetch_from_db(item_id)
    r.setex(f"item:{item_id}", 300, json.dumps(item))
    return item
```

## Docker Deployment
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Production Run
```bash
# With Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# With Gunicorn + Uvicorn workers
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Key Concepts Summary

| Concept | Use Case |
|---------|----------|
| `async def` | I/O operations (DB, API calls) |
| `def` | CPU-bound tasks |
| `Depends()` | Dependency injection |
| `HTTPException` | Error responses |
| `BackgroundTasks` | Non-blocking tasks |
| `WebSocket` | Real-time communication |
| `Middleware` | Request/response processing |
| `response_model` | Response filtering |
| `status_code` | HTTP status codes |
| `APIRouter` | Code organization |

## Status Codes Quick Reference
- 200: OK
- 201: Created
- 204: No Content
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 422: Validation Error
- 500: Internal Server Error
