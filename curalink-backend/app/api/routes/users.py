from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.models.interaction import Favorite
from app.schemas.user import FavoriteCreate, FavoriteResponse
from typing import List

router = APIRouter()

@router.get("/profile")
async def get_user_profile(current_user: User = Depends(get_current_active_user)):
    return {"message": "User profile endpoint", "user_type": current_user.user_type}

@router.get("/favorites", response_model=List[FavoriteResponse])
async def get_favorites(
    item_type: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user's favorite items"""
    try:
        query = db.query(Favorite).filter(Favorite.user_id == current_user.id)
        
        if item_type:
            query = query.filter(Favorite.item_type == item_type)
        
        favorites = query.order_by(Favorite.created_at.desc()).all()
        
        return [
            FavoriteResponse(
                id=str(fav.id),
                item_type=fav.item_type,
                item_id=str(fav.item_id),
                created_at=fav.created_at
            )
            for fav in favorites
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/favorites", response_model=FavoriteResponse)
async def add_favorite(
    favorite_data: FavoriteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add an item to favorites"""
    try:
        # Check if already favorited
        existing = db.query(Favorite).filter(
            Favorite.user_id == current_user.id,
            Favorite.item_type == favorite_data.item_type,
            Favorite.item_id == favorite_data.item_id
        ).first()
        
        if existing:
            raise HTTPException(status_code=400, detail="Item already in favorites")
        
        favorite = Favorite(
            user_id=current_user.id,
            item_type=favorite_data.item_type,
            item_id=favorite_data.item_id
        )
        
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        
        return FavoriteResponse(
            id=str(favorite.id),
            item_type=favorite.item_type,
            item_id=str(favorite.item_id),
            created_at=favorite.created_at
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/favorites/{favorite_id}")
async def remove_favorite(
    favorite_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Remove an item from favorites"""
    try:
        favorite = db.query(Favorite).filter(
            Favorite.id == favorite_id,
            Favorite.user_id == current_user.id
        ).first()
        
        if not favorite:
            raise HTTPException(status_code=404, detail="Favorite not found")
        
        db.delete(favorite)
        db.commit()
        
        return {"message": "Favorite removed successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
