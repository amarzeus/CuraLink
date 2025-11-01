from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Forum(Base):
    __tablename__ = "forums"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    title = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(100))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    creator = relationship("User")
    posts = relationship("ForumPost", back_populates="forum", cascade="all, delete-orphan")

class ForumPost(Base):
    __tablename__ = "forum_posts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    forum_id = Column(UUID(as_uuid=True), ForeignKey("forums.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    title = Column(String(300), nullable=False)
    content = Column(Text, nullable=False)
    post_type = Column(String(20), default='question')  # 'question' or 'answer'
    parent_post_id = Column(UUID(as_uuid=True), ForeignKey("forum_posts.id"))
    upvotes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    forum = relationship("Forum", back_populates="posts")
    author = relationship("User")
    parent_post = relationship("ForumPost", remote_side=[id])
    replies = relationship("ForumPost", cascade="all, delete-orphan")
