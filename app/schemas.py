from __future__ import annotations
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from datetime import datetime

class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)

class PostCreate(PostBase):
    is_published: Optional[bool] = Field(
        default=False,
        description="Publier directement le post (défaut: false)"
    )

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    is_published: Optional[bool] = None
    user_id: Optional[int] = Field(
        None, ge=1, description="Nouveau propriétaire du post (user_id)"
    )

class PostOut(PostBase):
    id: int
    user_id: int
    title: str
    content: str
    is_published: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class PostListOut(BaseModel):
    total: int
    limit: int
    offset: int
    items: List[PostOut]

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    posts: List[PostOut] = []
    model_config = ConfigDict(from_attributes=True)
