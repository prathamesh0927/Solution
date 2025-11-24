# FastAPI Interview Questions - Part 1 (Questions 1-25)
## Fundamentals, Routing, Request Handling, Response Models

---

## FUNDAMENTALS

### 1. What is FastAPI and why is it fast?

FastAPI is a modern, high-performance web framework for building APIs with Python 3.7+ based on standard Python type hints.

**Fast because:**
- Built on Starlette (ASGI framework)
- Uses Pydantic for validation
- Async/await support
- Performance comparable to NodeJS/Go

```python
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}
```

---

### 2. Difference between `def` and `async def`?

```python
import httpx
from fastapi import FastAPI
import time

app = FastAPI()

# Synchronous - blocks thread
@app.get("/sync")
def sync_endpoint():
    time.sleep(1)
    return {"type": "sync"}

# Asynchronous - non-blocking
@app.get("/async")
async def async_endpoint():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://api.github.com")
    return {"status": response.status_code}
```

**Use `async def` for:**
- External API calls
- Database operations (async drivers)
- File I/O

---

### 3. How does automatic documentation work?

FastAPI generates OpenAPI schema from:
- Type hints
- Pydantic models
- Docstrings

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="My API",
    description="API Documentation",
    version="1.0.0"
)

class User(BaseModel):
    username: str = Field(..., example="john_doe")
    email: str = Field(..., example="john@example.com")

@app.post("/users/", tags=["users"])
async def create_user(user: User):
    """Create a new user with username and email"""
    return user
```

Access at: `/docs` (Swagger UI) and `/redoc` (ReDoc)

---

### 4. Pydantic validation in FastAPI

```python
from pydantic import BaseModel, EmailStr, validator, Field
from typing import List
from datetime import datetime

class Employee(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    salary: float = Field(..., gt=0)
    skills: List[str]
    created_at: datetime = Field(default_factory=datetime.now)
    
    @validator('salary')
    def salary_validation(cls, v):
        if v > 1000000:
            raise ValueError('salary too high')
        return v
    
    @validator('skills')
    def skills_not_empty(cls, v):
        if not v:
            raise ValueError('at least one skill required')
        return v

@app.post("/employees/")
async def create_employee(emp: Employee):
    return emp
```

---

### 5. HTTP methods in FastAPI

```python
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()
fake_db = {}

class Item(BaseModel):
    name: str
    price: float

@app.get("/items/")
async def get_items():
    return fake_db

@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(item: Item):
    item_id = len(fake_db) + 1
    fake_db[item_id] = item.dict()
    return {"id": item_id, **item.dict()}

@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id not in fake_db:
        raise HTTPException(status_code=404)
    fake_db[item_id] = item.dict()
    return {"id": item_id, **item.dict()}

@app.patch("/items/{item_id}")
async def partial_update(item_id: int, updates: dict):
    if item_id not in fake_db:
        raise HTTPException(status_code=404)
    fake_db[item_id].update(updates)
    return fake_db[item_id]

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    if item_id not in fake_db:
        raise HTTPException(status_code=404)
    del fake_db[item_id]
```

---

## ROUTING

### 6. Path vs Query Parameters

```python
from fastapi import FastAPI, Query, Path
from typing import Optional

app = FastAPI()

# Path parameters (required)
@app.get("/users/{user_id}/posts/{post_id}")
async def get_post(
    user_id: int = Path(..., ge=1),
    post_id: int = Path(..., ge=1)
):
    return {"user_id": user_id, "post_id": post_id}

# Query parameters (optional by default)
@app.get("/items/")
async def search_items(
    q: Optional[str] = Query(None, min_length=3),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    sort: Optional[str] = Query(None, regex="^(asc|desc)$")
):
    return {"q": q, "skip": skip, "limit": limit, "sort": sort}
```

---

### 7. APIRouter for code organization

```python
# users_router.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}}
)

class User(BaseModel):
    username: str
    email: str

users_db = {}

@router.get("/")
async def get_users():
    return users_db

@router.post("/")
async def create_user(user: User):
    users_db[user.username] = user
    return user

# main.py
from fastapi import FastAPI
from users_router import router as users_router

app = FastAPI()
app.include_router(users_router)
app.include_router(users_router, prefix="/api/v1")  # versioning
```

---

### 8. API Versioning strategies

```python
from fastapi import FastAPI, APIRouter, Header

app = FastAPI()

# Strategy 1: URL Path
v1 = APIRouter(prefix="/api/v1", tags=["v1"])
v2 = APIRouter(prefix="/api/v2", tags=["v2"])

@v1.get("/users")
async def users_v1():
    return {"version": 1, "users": []}

@v2.get("/users")
async def users_v2():
    return {"version": 2, "users": [], "meta": {}}

app.include_router(v1)
app.include_router(v2)

# Strategy 2: Header-based
@app.get("/products")
async def get_products(api_version: str = Header("v1", alias="X-API-Version")):
    if api_version == "v1":
        return {"version": 1}
    return {"version": 2}
```

---

### 9. File Upload handling

```python
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from typing import List
import shutil
from pathlib import Path

app = FastAPI()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Single file
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filename": file.filename, "size": file_path.stat().st_size}

# Multiple files
@app.post("/upload-multiple/")
async def upload_multiple(files: List[UploadFile] = File(...)):
    uploaded = []
    for file in files:
        file_path = UPLOAD_DIR / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        uploaded.append(file.filename)
    return {"files": uploaded}

# With metadata
@app.post("/upload-with-data/")
async def upload_with_data(
    file: UploadFile = File(...),
    description: str = Form(...),
    category: str = Form(...)
):
    file_path = UPLOAD_DIR / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filename": file.filename, "description": description}

# Size validation
@app.post("/upload-limited/")
async def upload_limited(file: UploadFile = File(...)):
    MAX_SIZE = 5 * 1024 * 1024  # 5MB
    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=413, detail="File too large")
    
    file_path = UPLOAD_DIR / file.filename
    with file_path.open("wb") as f:
        f.write(contents)
    return {"size": len(contents)}
```

---

### 10. Request data types

```python
from fastapi import FastAPI, Body, Cookie, Header, Form
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

# 1. Path parameters
@app.get("/items/{item_id}")
async def path_param(item_id: int):
    return {"item_id": item_id}

# 2. Query parameters
@app.get("/search/")
async def query_param(q: str, limit: int = 10):
    return {"query": q, "limit": limit}

# 3. Request body
@app.post("/items/")
async def request_body(item: Item):
    return item

# 4. Form data
@app.post("/login/")
async def form_data(username: str = Form(...), password: str = Form(...)):
    return {"username": username}

# 5. Headers
@app.get("/headers/")
async def read_headers(
    user_agent: Optional[str] = Header(None),
    x_token: Optional[str] = Header(None)
):
    return {"user_agent": user_agent, "x_token": x_token}

# 6. Cookies
@app.get("/cookies/")
async def read_cookies(session_id: Optional[str] = Cookie(None)):
    return {"session_id": session_id}

# 7. Multiple body parameters
@app.post("/complex/")
async def complex_request(
    item: Item,
    user_id: int = Body(...),
    importance: int = Body(...)
):
    return {"item": item, "user_id": user_id, "importance": importance}
```

---

## RESPONSE MODELS & VALIDATION

### 11. Response Models

```python
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr
from typing import Optional, List

app = FastAPI()

class UserIn(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserOut(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    # password excluded

class UserInDB(UserOut):
    hashed_password: str

@app.post("/users/", response_model=UserOut)
async def create_user(user: UserIn):
    hashed_password = user.password + "hashed"
    user_in_db = UserInDB(**user.dict(), hashed_password=hashed_password)
    return user_in_db  # password automatically excluded

# Multiple response models
@app.get("/items/", response_model=List[UserOut])
async def get_users():
    return [
        {"username": "user1", "email": "user1@example.com"},
        {"username": "user2", "email": "user2@example.com"}
    ]
```

---

### 12. Response status codes

```python
from fastapi import FastAPI, Response, status
from fastapi.responses import JSONResponse

app = FastAPI()

@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(name: str):
    return {"name": name}

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int):
    return None

@app.get("/items/{item_id}")
async def get_item(item_id: int, response: Response):
    if item_id == 404:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"error": "Item not found"}
    return {"item_id": item_id}

@app.post("/custom-response/")
async def custom_response():
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "Created"},
        headers={"X-Custom-Header": "Value"}
    )
```

---

### 13. Custom Exception Handling

```python
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

# Custom exception
class ItemNotFoundException(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

# Exception handler
@app.exception_handler(ItemNotFoundException)
async def item_not_found_handler(request: Request, exc: ItemNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"error": "Item not found", "item_id": exc.item_id}
    )

# Override validation error
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"errors": exc.errors(), "body": exc.body}
    )

# Global error handler
@app.exception_handler(Exception)
async def global_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

@app.get("/items/{item_id}")
async def get_item(item_id: int):
    if item_id == 404:
        raise ItemNotFoundException(item_id)
    return {"item_id": item_id}
```

---

### 14. Data Validation with Pydantic

```python
from pydantic import BaseModel, validator, root_validator, Field, EmailStr
from typing import Optional
from datetime import date
import re

class UserRegistration(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=8)
    confirm_password: str
    age: int = Field(..., ge=18, le=120)
    phone: str
    birthdate: date
    
    @validator('username')
    def username_alphanumeric(cls, v):
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('username must be alphanumeric')
        return v
    
    @validator('password')
    def password_strength(cls, v):
        if not re.search(r'[A-Z]', v):
            raise ValueError('must contain uppercase')
        if not re.search(r'\d', v):
            raise ValueError('must contain digit')
        return v
    
    @validator('phone')
    def phone_format(cls, v):
        if not re.match(r'^\+?1?\d{9,15}$', v):
            raise ValueError('invalid phone format')
        return v
    
    @root_validator
    def passwords_match(cls, values):
        pw = values.get('password')
        cpw = values.get('confirm_password')
        if pw != cpw:
            raise ValueError('passwords do not match')
        return values

@app.post("/register/")
async def register(user: UserRegistration):
    user_dict = user.dict(exclude={'password', 'confirm_password'})
    return user_dict
```

---

### 15. Response types

```python
from fastapi import FastAPI
from fastapi.responses import (
    JSONResponse, HTMLResponse, PlainTextResponse, 
    RedirectResponse, FileResponse, StreamingResponse
)
import io

app = FastAPI()

@app.get("/json")
async def json_response():
    return {"message": "JSON response"}

@app.get("/html", response_class=HTMLResponse)
async def html_response():
    return "<html><body><h1>Hello</h1></body></html>"

@app.get("/text", response_class=PlainTextResponse)
async def text_response():
    return "Plain text response"

@app.get("/redirect")
async def redirect():
    return RedirectResponse(url="/json")

@app.get("/file")
async def file_response():
    return FileResponse("path/to/file.pdf", filename="download.pdf")

@app.get("/stream")
async def stream_response():
    def generate():
        for i in range(10):
            yield f"Line {i}\n"
    return StreamingResponse(generate(), media_type="text/plain")
```

---

## DEPENDENCY INJECTION

### 16. What is Dependency Injection?

```python
from fastapi import FastAPI, Depends
from typing import Optional

app = FastAPI()

# Simple dependency
def common_parameters(q: Optional[str] = None, skip: int = 0, limit: int = 100):
    return {"q": q, "skip": skip, "limit": limit}

@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    return commons

@app.get("/users/")
async def read_users(commons: dict = Depends(common_parameters)):
    return commons
```

---

### 17. Class-based Dependencies

```python
from fastapi import FastAPI, Depends, HTTPException

app = FastAPI()

class Database:
    def __init__(self):
        self.connection = "database_connection"
    
    def get_user(self, user_id: int):
        return {"id": user_id, "name": "John"}

def get_db():
    db = Database()
    try:
        yield db
    finally:
        # Cleanup
        db.connection = None

@app.get("/users/{user_id}")
async def read_user(user_id: int, db: Database = Depends(get_db)):
    return db.get_user(user_id)
```

---

### 18. Sub-dependencies

```python
from fastapi import FastAPI, Depends, HTTPException, Header
from typing import Optional

app = FastAPI()

def verify_token(x_token: str = Header(...)):
    if x_token != "secret-token":
        raise HTTPException(status_code=401, detail="Invalid token")
    return x_token

def verify_key(x_key: str = Header(...)):
    if x_key != "secret-key":
        raise HTTPException(status_code=401, detail="Invalid key")
    return x_key

def verify_credentials(
    token: str = Depends(verify_token),
    key: str = Depends(verify_key)
):
    return {"token": token, "key": key}

@app.get("/protected/")
async def protected_route(credentials: dict = Depends(verify_credentials)):
    return {"message": "Access granted", "credentials": credentials}
```

---

### 19. Dependencies with yield

```python
from fastapi import FastAPI, Depends

app = FastAPI()

async def get_db_session():
    session = "database_session"
    print("Opening database connection")
    try:
        yield session
    finally:
        print("Closing database connection")

@app.get("/items/")
async def read_items(session: str = Depends(get_db_session)):
    return {"session": session}
```

---

### 20. Global Dependencies

```python
from fastapi import FastAPI, Depends, HTTPException, Header

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != "my-api-key":
        raise HTTPException(status_code=403, detail="Invalid API Key")

# Apply to all routes
app = FastAPI(dependencies=[Depends(verify_api_key)])

@app.get("/items/")
async def read_items():
    return {"items": []}

@app.get("/users/")
async def read_users():
    return {"users": []}
```

---

## AUTHENTICATION & SECURITY

### 21. OAuth2 with Password Flow

```python
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

app = FastAPI()

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

fake_users_db = {
    "john": {
        "username": "john",
        "hashed_password": pwd_context.hash("secret"),
        "email": "john@example.com"
    }
}

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class User(BaseModel):
    username: str
    email: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_user(username: str):
    if username in fake_users_db:
        user_dict = fake_users_db[username]
        return User(**user_dict)

def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, fake_users_db[username]["hashed_password"]):
        return False
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user(username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user
```

---

### 22. API Key Authentication

```python
from fastapi import FastAPI, Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader, APIKey

app = FastAPI()

API_KEY = "my-secret-api-key"
API_KEY_NAME = "X-API-Key"

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == API_KEY:
        return api_key
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid API Key"
    )

@app.get("/protected/")
async def protected_endpoint(api_key: APIKey = Depends(get_api_key)):
    return {"message": "Access granted"}
```

---

### 23. JWT Bearer Token

```python
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from datetime import datetime, timedelta

app = FastAPI()
security = HTTPBearer()

SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=1)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid token")

@app.post("/login/")
async def login(username: str, password: str):
    # Verify credentials
    token = create_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/protected/")
async def protected(payload: dict = Depends(verify_token)):
    return {"user": payload.get("sub")}
```

---

### 24. Role-Based Access Control (RBAC)

```python
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List
from enum import Enum

app = FastAPI()

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class User(BaseModel):
    username: str
    roles: List[Role]

def get_current_user() -> User:
    # Mock user - in production, get from token
    return User(username="john", roles=[Role.USER])

class RoleChecker:
    def __init__(self, allowed_roles: List[Role]):
        self.allowed_roles = allowed_roles
    
    def __call__(self, user: User = Depends(get_current_user)):
        if not any(role in user.roles for role in self.allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return user

allow_admin = RoleChecker([Role.ADMIN])
allow_user = RoleChecker([Role.USER, Role.ADMIN])

@app.get("/admin/", dependencies=[Depends(allow_admin)])
async def admin_only():
    return {"message": "Admin access"}

@app.get("/user/", dependencies=[Depends(allow_user)])
async def user_access():
    return {"message": "User access"}
```

---

### 25. CORS Configuration

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://myapp.com"],
    allow_credentials=True,
    allow_methods=["*"],  # or ["GET", "POST"]
    allow_headers=["*"],  # or ["X-Custom-Header"]
    expose_headers=["X-Total-Count"],
    max_age=3600,
)

@app.get("/items/")
async def get_items():
    return {"items": []}
```

---

**Continue to Part 2 for questions 26-50 covering:**
- Database Integration
- WebSockets
- Background Tasks
- Testing
- Caching
- Performance Optimization
- Deployment
- Advanced Topics
