from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.services.pubmed_service import pubmed_service
from app.services.gemini_service import gemini_service

router = APIRouter()

@router.get("/")
async def get_publications(
    current_user: User = Depends(get_current_active_user),
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    days_back: int = Query(365, description="Number of days to look back")
):
    """Get recent publications from top medical journals"""
    try:
        publications = await pubmed_service.get_recent_publications(
            days_back=days_back, 
            max_results=limit
        )
        return {
            "publications": publications[offset:offset + limit],
            "total": len(publications),
            "offset": offset,
            "limit": limit
        }
    except Exception as e:
        return {"error": str(e), "publications": []}

@router.get("/search")
async def search_publications(
    query: str = Query(..., description="Search query for publications"),
    limit: int = Query(20, le=100),
    current_user: User = Depends(get_current_active_user)
):
    """Search publications with AI-powered summaries"""
    try:
        publications = await pubmed_service.search_publications(
            query=query,
            max_results=limit
        )
        
        # Generate AI summaries for each publication
        for pub in publications:
            if pub.get("abstract") and pub.get("title"):
                summary = await gemini_service.summarize_publication(
                    pub["title"], 
                    pub["abstract"]
                )
                pub["ai_summary"] = summary
        
        return {"publications": publications}
        
    except Exception as e:
        return {"error": str(e), "publications": []}

@router.get("/condition/{condition}")
async def get_publications_by_condition(
    condition: str,
    limit: int = Query(10, le=50),
    current_user: User = Depends(get_current_active_user)
):
    """Get publications related to a specific medical condition"""
    try:
        publications = await pubmed_service.search_by_condition(
            condition=condition,
            max_results=limit
        )
        
        # Generate AI summaries for patient-friendly content
        for pub in publications:
            if pub.get("abstract") and pub.get("title"):
                summary = await gemini_service.summarize_publication(
                    pub["title"], 
                    pub["abstract"]
                )
                pub["ai_summary"] = summary
        
        return {
            "publications": publications,
            "condition": condition
        }
        
    except Exception as e:
        return {"error": str(e), "publications": []}

@router.get("/{pubmed_id}")
async def get_publication_details(
    pubmed_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get detailed information for a specific publication"""
    try:
        publication = await pubmed_service.get_publication_by_id(pubmed_id)
        if not publication:
            return {"error": "Publication not found"}
        
        # Generate AI summary
        if publication.get("abstract") and publication.get("title"):
            summary = await gemini_service.summarize_publication(
                publication["title"], 
                publication["abstract"]
            )
            publication["ai_summary"] = summary
        
        # Get similar publications
        similar_pubs = await pubmed_service.get_similar_publications(publication)
        
        return {
            "publication": publication,
            "similar_publications": similar_pubs
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/{pubmed_id}/similar")
async def get_similar_publications(
    pubmed_id: str,
    limit: int = Query(5, le=20),
    current_user: User = Depends(get_current_active_user)
):
    """Get publications similar to a specific publication"""
    try:
        publication = await pubmed_service.get_publication_by_id(pubmed_id)
        if not publication:
            return {"error": "Publication not found"}
        
        similar_pubs = await pubmed_service.get_similar_publications(publication, max_results=limit)
        return {"similar_publications": similar_pubs}
    except Exception as e:
        return {"error": str(e), "similar_publications": []}
