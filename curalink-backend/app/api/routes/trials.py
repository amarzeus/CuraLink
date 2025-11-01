from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.services.clinical_trials_service import clinical_trials_service
from app.services.gemini_service import gemini_service

router = APIRouter()

@router.get("/")
async def get_clinical_trials(
    current_user: User = Depends(get_current_active_user),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0)
):
    """Get clinical trials with basic pagination"""
    try:
        trials = await clinical_trials_service.search_trials(max_results=limit)
        return {
            "trials": trials[offset:offset + limit],
            "total": len(trials),
            "offset": offset,
            "limit": limit
        }
    except Exception as e:
        return {"error": str(e), "trials": []}

@router.get("/search")
async def search_trials(
    query: str = Query("", description="Search query for trials"),
    condition: Optional[str] = Query(None, description="Medical condition to filter by"),
    phase: Optional[str] = Query(None, description="Trial phase (e.g., Phase 1, Phase 2)"),
    status: Optional[str] = Query(None, description="Recruitment status"),
    limit: int = Query(20, le=100),
    current_user: User = Depends(get_current_active_user)
):
    """Search clinical trials with advanced filters"""
    try:
        conditions = [condition] if condition else None
        trials = await clinical_trials_service.search_trials(
            query=query,
            conditions=conditions,
            phase=phase,
            status=status,
            max_results=limit
        )
        
        # If user is patient, get AI-powered recommendations
        if current_user.user_type == "patient" and condition:
            # TODO: Get patient conditions from profile
            patient_conditions = [condition] if condition else []
            recommended_trials = await gemini_service.generate_trial_recommendations(
                patient_conditions, trials
            )
            return {"trials": recommended_trials, "recommended": True}
        
        return {"trials": trials, "recommended": False}
        
    except Exception as e:
        return {"error": str(e), "trials": []}

@router.get("/{nct_id}")
async def get_trial_details(
    nct_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get detailed information for a specific clinical trial"""
    try:
        trial = await clinical_trials_service.get_trial_by_nct_id(nct_id)
        if not trial:
            return {"error": "Trial not found"}
        
        # Get similar trials
        similar_trials = await clinical_trials_service.get_similar_trials(trial)
        
        return {
            "trial": trial,
            "similar_trials": similar_trials
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/{nct_id}/similar")
async def get_similar_trials(
    nct_id: str,
    limit: int = Query(5, le=20),
    current_user: User = Depends(get_current_active_user)
):
    """Get trials similar to a specific trial"""
    try:
        trial = await clinical_trials_service.get_trial_by_nct_id(nct_id)
        if not trial:
            return {"error": "Trial not found"}
        
        similar_trials = await clinical_trials_service.get_similar_trials(trial, max_results=limit)
        return {"similar_trials": similar_trials}
    except Exception as e:
        return {"error": str(e), "similar_trials": []}
