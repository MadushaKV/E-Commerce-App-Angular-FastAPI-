from pydantic import BaseModel
from typing import Optional
from app.models import UserRole
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    username: str
    password: str
    role: Optional[UserRole] = UserRole.GUEST

class UserResponse(BaseModel):
    id: int
    username: str
    role: UserRole
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    
class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None


# Product schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None

class ProductResponse(ProductBase):
    id: int
    image_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProductListResponse(BaseModel):
    total: int
    items: list[ProductResponse]

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None


class UserProfile(BaseModel):
    """For displaying user profile"""
    id: int
    username: str
    email: Optional[str] = None
    phone: Optional[str] = None
    birth_day: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    
    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    """For updating profile (all fields optional)"""
    email: Optional[str] = None
    phone: Optional[str] = None
    birth_day: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None

class PasswordChange(BaseModel):
    """For changing password"""
    current_password: str
    new_password: str