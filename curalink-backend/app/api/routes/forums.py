from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.models.forum import Forum, ForumPost
from app.schemas.forum import ForumCreate, ForumResponse, PostCreate, PostResponse
from app.services.gemini_service import gemini_service
from sqlalchemy import desc, func
import uuid

router = APIRouter()

@router.get("/", response_model=List[ForumResponse])
async def get_forums(
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all forums with optional category filtering"""
    try:
        query = db.query(Forum)
        
        if category:
            query = query.filter(Forum.category == category)
        
        forums = query.order_by(desc(Forum.created_at)).offset(offset).limit(limit).all()
        
        # Get post counts for each forum
        forum_responses = []
        for forum in forums:
            post_count = db.query(func.count(ForumPost.id)).filter(
                ForumPost.forum_id == forum.id
            ).scalar()
            
            forum_response = ForumResponse(
                id=str(forum.id),
                title=forum.title,
                description=forum.description,
                category=forum.category,
                created_by=str(forum.created_by),
                created_at=forum.created_at,
                post_count=post_count
            )
            forum_responses.append(forum_response)
        
        return forum_responses
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=ForumResponse)
async def create_forum(
    forum_data: ForumCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new forum (researchers only)"""
    if current_user.user_type != "researcher":
        raise HTTPException(status_code=403, detail="Only researchers can create forums")
    
    try:
        forum = Forum(
            title=forum_data.title,
            description=forum_data.description,
            category=forum_data.category,
            created_by=current_user.id
        )
        
        db.add(forum)
        db.commit()
        db.refresh(forum)
        
        return ForumResponse(
            id=str(forum.id),
            title=forum.title,
            description=forum.description,
            category=forum.category,
            created_by=str(forum.created_by),
            created_at=forum.created_at,
            post_count=0
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{forum_id}/posts", response_model=List[PostResponse])
async def get_forum_posts(
    forum_id: str,
    post_type: Optional[str] = Query(None, description="Filter by post type: question/answer"),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_active_user)
):
    """Get all posts in a forum"""
    try:
        query = db.query(ForumPost).filter(ForumPost.forum_id == forum_id)
        
        if post_type:
            query = query.filter(ForumPost.post_type == post_type)
        
        # Get top-level posts (questions) first, ordered by upvotes
        posts = query.filter(ForumPost.parent_post_id.is_(None)).order_by(
            desc(ForumPost.upvotes), desc(ForumPost.created_at)
        ).offset(offset).limit(limit).all()
        
        post_responses = []
        for post in posts:
            # Get reply count for each post
            reply_count = db.query(func.count(ForumPost.id)).filter(
                ForumPost.parent_post_id == post.id
            ).scalar()
            
            post_response = PostResponse(
                id=str(post.id),
                forum_id=str(post.forum_id),
                user_id=str(post.user_id),
                title=post.title,
                content=post.content,
                post_type=post.post_type,
                parent_post_id=str(post.parent_post_id) if post.parent_post_id else None,
                upvotes=post.upvotes,
                created_at=post.created_at,
                updated_at=post.updated_at,
                reply_count=reply_count
            )
            post_responses.append(post_response)
        
        return post_responses
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{forum_id}/posts", response_model=PostResponse)
async def create_post(
    forum_id: str,
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new post in a forum"""
    try:
        # Verify forum exists
        forum = db.query(Forum).filter(Forum.id == forum_id).first()
        if not forum:
            raise HTTPException(status_code=404, detail="Forum not found")
        
        post = ForumPost(
            forum_id=forum_id,
            user_id=current_user.id,
            title=post_data.title,
            content=post_data.content,
            post_type=post_data.post_type,
            parent_post_id=post_data.parent_post_id
        )
        
        db.add(post)
        db.commit()
        db.refresh(post)
        
        # If this is a question, generate AI suggestions for researchers
        if post_data.post_type == "question" and current_user.user_type == "patient":
            try:
                ai_suggestion = await gemini_service.generate_forum_response_suggestion(
                    post_data.title, post_data.content
                )
                # Store AI suggestion for researchers to use
                post.ai_suggestion = ai_suggestion
                db.commit()
            except:
                pass  # AI suggestion is optional
        
        return PostResponse(
            id=str(post.id),
            forum_id=str(post.forum_id),
            user_id=str(post.user_id),
            title=post.title,
            content=post.content,
            post_type=post.post_type,
            parent_post_id=str(post.parent_post_id) if post.parent_post_id else None,
            upvotes=post.upvotes,
            created_at=post.created_at,
            updated_at=post.updated_at,
            reply_count=0
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/posts/{post_id}/replies", response_model=List[PostResponse])
async def get_post_replies(
    post_id: str,
    limit: int = Query(20, le=100),
    current_user: User = Depends(get_current_active_user)
):
    """Get replies to a specific post"""
    try:
        replies = db.query(ForumPost).filter(
            ForumPost.parent_post_id == post_id
        ).order_by(desc(ForumPost.upvotes), ForumPost.created_at).limit(limit).all()
        
        post_responses = []
        for reply in replies:
            post_response = PostResponse(
                id=str(reply.id),
                forum_id=str(reply.forum_id),
                user_id=str(reply.user_id),
                title=reply.title,
                content=reply.content,
                post_type=reply.post_type,
                parent_post_id=str(reply.parent_post_id) if reply.parent_post_id else None,
                upvotes=reply.upvotes,
                created_at=reply.created_at,
                updated_at=reply.updated_at,
                reply_count=0
            )
            post_responses.append(post_response)
        
        return post_responses
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/posts/{post_id}/upvote")
async def upvote_post(
    post_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Upvote a post"""
    try:
        post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        post.upvotes += 1
        db.commit()
        
        return {"message": "Post upvoted successfully", "upvotes": post.upvotes}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/categories")
async def get_forum_categories(current_user: User = Depends(get_current_active_user)):
    """Get all forum categories"""
    categories = [
        {"name": "Brain Cancer", "description": "Discussions about brain cancer treatments and research"},
        {"name": "Clinical Trials", "description": "Questions and experiences with clinical trials"},
        {"name": "Treatment Options", "description": "Information about various treatment approaches"},
        {"name": "Research Updates", "description": "Latest research findings and breakthroughs"},
        {"name": "Support & Community", "description": "Patient support and community discussions"},
        {"name": "Medical Questions", "description": "General medical questions and advice"}
    ]
    
    return {"categories": categories}

@router.get("/my-posts", response_model=List[PostResponse])
async def get_my_posts(
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_active_user)
):
    """Get posts created by the current user"""
    try:
        posts = db.query(ForumPost).filter(
            ForumPost.user_id == current_user.id
        ).order_by(desc(ForumPost.created_at)).offset(offset).limit(limit).all()
        
        post_responses = []
        for post in posts:
            reply_count = db.query(func.count(ForumPost.id)).filter(
                ForumPost.parent_post_id == post.id
            ).scalar()
            
            post_response = PostResponse(
                id=str(post.id),
                forum_id=str(post.forum_id),
                user_id=str(post.user_id),
                title=post.title,
                content=post.content,
                post_type=post.post_type,
                parent_post_id=str(post.parent_post_id) if post.parent_post_id else None,
                upvotes=post.upvotes,
                created_at=post.created_at,
                updated_at=post.updated_at,
                reply_count=reply_count
            )
            post_responses.append(post_response)
        
        return post_responses
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
