from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    user_type: str  # 'patient' or 'researcher'
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    email: str
    user_type: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class FavoriteCreate(BaseModel):
    item_type: str  # 'trial', 'publication', 'expert'
    item_id: str

class FavoriteResponse(BaseModel):
    id: str
    item_type: str
    item_id: str
    created_at: datetime
