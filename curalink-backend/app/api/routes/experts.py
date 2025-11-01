from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.user import User

router = APIRouter()

@router.get("/")
async def get_health_experts(current_user: User = Depends(get_current_active_user)):
    return {"message": "Health experts endpoint", "experts": []}

@router.get("/search")
async def search_experts(query: str, current_user: User = Depends(get_current_active_user)):
    return {"message": "Search experts", "query": query, "results": []}
