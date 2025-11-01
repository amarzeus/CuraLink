from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ForumCreate(BaseModel):
    title: str
    description: str
    category: str

class ForumResponse(BaseModel):
    id: str
    title: str
    description: str
    category: str
    created_by: str
    created_at: datetime
    post_count: int

class PostCreate(BaseModel):
    title: str
    content: str
    post_type: str  # 'question' or 'answer'
    parent_post_id: Optional[str] = None

class PostResponse(BaseModel):
    id: str
    forum_id: str
    user_id: str
    title: str
    content: str
    post_type: str
    parent_post_id: Optional[str] = None
    upvotes: int
    created_at: datetime
    updated_at: datetime
    reply_count: int
