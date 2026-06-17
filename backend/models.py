from pydantic import BaseModel
from typing import Optional

# --- Category Models ---
class CategoryOut(BaseModel):
    id: int
    name: str

# --- Product Models ---
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: int
    status: str = "available"

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[int] = None
    status: Optional[str] = None

class ProductOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: Optional[float]
    category_id: int
    category_name: Optional[str]
    status: str
    image_path: Optional[str]
    created_at: str

# --- Admin Auth Models ---
class AdminLogin(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
