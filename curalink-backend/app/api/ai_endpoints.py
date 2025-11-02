"""
Enhanced AI API Endpoints for CuraLink
State-of-the-art AI features and medical intelligence
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import logging
from datetime import datetime

from app.services.ai_orchestrator import (
    AIOrchestratorService,
    OrchestratorRequest,
    OrchestratorTask,
    ai_orchestrator_service
)
from app.services.ai_pipeline import AIRequest, TaskType, AIModel
from app.services.medical_nlp import medical_nlp_service
from app.services.vector_db import VectorDocument, DocumentType, vector_db_service
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2/ai", tags=["AI"])

# Pydantic models for requests
class MedicalAnalysisRequest(BaseModel):
    text: str = Field(..., description="Medical text to analyze")
    patient_id: Optional[str] = Field(None, description="Patient ID for context")
    include_recommendations: bool = Field(True, description="Include medical recommendations")

class ClinicalTrialSearchRequest(BaseModel):
    condition: str = Field(..., description="Medical condition or disease")
    location: Optional[str] = Field(None, description="Geographic location")
    phase: Optional[str] = Field(None, description="Trial phase")
    recruiting_only: bool = Field(True, description="Only show recruiting trials")
    top_k: int = Field(10, description="Number of results to return")

class ExpertRecommendationRequest(BaseModel):
    condition: str = Field(..., description="Medical condition")
    specialty: Optional[str] = Field(None, description="Medical specialty needed")
    location: Optional[str] = Field(None, description="Preferred location")
    online_consultation: bool = Field(False, description="Include online consultation options")

class ResearchCollaborationRequest(BaseModel):
    interests: List[str] = Field(..., description="Research interests")
    institution: Optional[str] = Field(None, description="Current institution")
    collaboration_type: str = Field("research", description="Type of collaboration")
    experience_level: str = Field("intermediate", description="Experience level")

class PatientQueryRequest(BaseModel):
    query: str = Field(..., description="Patient's medical question")
    patient_id: Optional[str] = Field(None, description="Patient ID for context")
    urgency: str = Field("normal", description="Query urgency level")
    include_resources: bool = Field(True, description="Include related resources")

class PublicationSummarizationRequest(BaseModel):
    text: str = Field(..., description="Publication text to summarize")
    audience: str = Field("general", description="Target audience")
    include_insights: bool = Field(True, description="Include key insights")
    max_length: int = Field(500, description="Maximum summary length")

class SemanticSearchRequest(BaseModel):
    query: str = Field(..., description="Search query")
    document_type: str = Field("publication", description="Type of documents to search")
    filters: Optional[Dict[str, Any]] = Field(None, description="Search filters")
    top_k: int = Field(10, description="Number of results to return")

class MedicalQARequest(BaseModel):
    question: str = Field(..., description="Medical question")
    context: Optional[str] = Field(None, description="Additional context")
    evidence_level: str = Field("high", description="Required evidence level")

class DocumentIndexingRequest(BaseModel):
    text: str = Field(..., description="Document text")
    title: str = Field(..., description="Document title")
    document_type: str = Field(..., description="Document type")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")

# Response models
class AIResponse(BaseModel):
    success: bool
    data: Dict[str, Any]
    confidence: float
    processing_time: float
    models_used: List[str]
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    services: Dict[str, Any]
    timestamp: str

# Main AI endpoints
@router.post("/analyze-medical-content", response_model=AIResponse)
async def analyze_medical_content(request: MedicalAnalysisRequest):
    """
    Analyze medical content using advanced NLP and AI
    Extracts entities, provides insights, and generates recommendations
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.MEDICAL_CONTENT_ANALYSIS,
            input_data={
                'text': request.text,
                'patient_id': request.patient_id
            },
            user_context={'include_recommendations': request.include_recommendations}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Medical analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search-clinical-trials", response_model=AIResponse)
async def search_clinical_trials(request: ClinicalTrialSearchRequest):
    """
    Find matching clinical trials using AI-powered semantic search
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.CLINICAL_TRIAL_MATCHING,
            input_data={
                'condition': request.condition,
                'location': request.location,
                'phase': request.phase,
                'recruiting_only': request.recruiting_only,
                'top_k': request.top_k
            },
            user_context={'search_type': 'clinical_trials'}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Clinical trial search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/recommend-experts", response_model=AIResponse)
async def recommend_experts(request: ExpertRecommendationRequest):
    """
    Get AI-powered expert recommendations based on medical condition
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.EXPERT_RECOMMENDATION,
            input_data={
                'condition': request.condition,
                'specialty': request.specialty,
                'location': request.location,
                'online_consultation': request.online_consultation
            },
            user_context={'recommendation_type': 'experts'}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Expert recommendation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/find-research-collaborators", response_model=AIResponse)
async def find_research_collaborators(request: ResearchCollaborationRequest):
    """
    Find potential research collaborators using AI matching
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.RESEARCH_COLLABORATION,
            input_data={
                'interests': request.interests,
                'institution': request.institution,
                'type': request.collaboration_type,
                'experience_level': request.experience_level
            },
            user_context={'collaboration_type': request.collaboration_type}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Research collaboration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process-patient-query", response_model=AIResponse)
async def process_patient_query(request: PatientQueryRequest):
    """
    Process patient queries with comprehensive AI analysis
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.PATIENT_QUERY_PROCESSING,
            input_data={
                'query': request.query,
                'patient_id': request.patient_id,
                'urgency': request.urgency,
                'include_resources': request.include_resources
            },
            user_context={'query_type': 'patient'}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Patient query processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize-publication", response_model=AIResponse)
async def summarize_publication(request: PublicationSummarizationRequest):
    """
    Summarize medical publications with AI-powered insights
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.PUBLICATION_SUMMARIZATION,
            input_data={
                'text': request.text,
                'audience': request.audience,
                'include_insights': request.include_insights,
                'max_length': request.max_length
            },
            user_context={'audience': request.audience}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Publication summarization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/semantic-search", response_model=AIResponse)
async def semantic_search(request: SemanticSearchRequest):
    """
    Perform semantic search across medical documents
    """
    try:
        # Validate document type
        try:
            doc_type = DocumentType(request.document_type)
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid document type: {request.document_type}"
            )
        
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.SEMANTIC_SEARCH,
            input_data={
                'query': request.query,
                'document_type': doc_type.value,
                'filters': request.filters,
                'top_k': request.top_k
            },
            user_context={'search_type': 'semantic'}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Semantic search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/medical-qa", response_model=AIResponse)
async def medical_qa(request: MedicalQARequest):
    """
    Answer medical questions with evidence-based responses
    """
    try:
        orchestrator_request = OrchestratorRequest(
            task=OrchestratorTask.MEDICAL_QA,
            input_data={
                'question': request.question,
                'context': request.context,
                'evidence_level': request.evidence_level
            },
            user_context={'qa_type': 'medical'}
        )
        
        response = await ai_orchestrator_service.process_request(orchestrator_request)
        
        return AIResponse(
            success=True,
            data=response.result,
            confidence=response.confidence,
            processing_time=response.processing_time,
            models_used=response.models_used,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Medical QA error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Document management endpoints
@router.post("/index-document", response_model=AIResponse)
async def index_document(request: DocumentIndexingRequest, background_tasks: BackgroundTasks):
    """
    Index document in vector database for semantic search
    """
    try:
        # Validate document type
        try:
            doc_type = DocumentType(request.document_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid document type: {request.document_type}"
            )
        
        # Create vector document
        document = VectorDocument(
            id=str(datetime.utcnow().timestamp()),
            text=request.text,
            title=request.title,
            metadata=request.metadata or {},
            document_type=doc_type,
            created_at=datetime.utcnow().isoformat()
        )
        
        # Index in background
        background_tasks.add_task(
            vector_db_service.index_document,
            document
        )
        
        return AIResponse(
            success=True,
            data={
                'document_id': document.id,
                'status': 'indexing',
                'message': 'Document is being indexed in the background'
            },
            confidence=1.0,
            processing_time=0.001,
            models_used=['sentence_transformer'],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document indexing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/document/{document_id}")
async def delete_document(document_id: str, document_type: str):
    """
    Delete document from vector database
    """
    try:
        # Validate document type
        try:
            doc_type = DocumentType(document_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid document type: {document_type}"
            )
        
        success = await vector_db_service.delete_document(document_id, doc_type)
        
        if success:
            return {"success": True, "message": "Document deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document deletion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Batch processing endpoints
@router.post("/batch-analyze", response_model=AIResponse)
async def batch_analyze(requests: List[MedicalAnalysisRequest]):
    """
    Process multiple medical analysis requests in batch
    """
    try:
        results = []
        
        for req in requests:
            orchestrator_request = OrchestratorRequest(
                task=OrchestratorTask.MEDICAL_CONTENT_ANALYSIS,
                input_data={'text': req.text, 'patient_id': req.patient_id},
                user_context={'include_recommendations': req.include_recommendations}
            )
            
            response = await ai_orchestrator_service.process_request(orchestrator_request)
            results.append(response.result)
        
        return AIResponse(
            success=True,
            data={'results': results, 'total_processed': len(results)},
            confidence=0.9,
            processing_time=0,  # Will be calculated by caller
            models_used=['biobert', 'gpt-4'],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Batch analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Health and metrics endpoints
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Comprehensive health check for all AI services
    """
    try:
        health = await ai_orchestrator_service.health_check()
        
        return HealthResponse(
            status=health['status'],
            services=health['services'],
            timestamp=health['timestamp']
        )
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return HealthResponse(
            status="unhealthy",
            services={"error": str(e)},
            timestamp=datetime.utcnow().isoformat()
        )

@router.get("/metrics")
async def get_metrics():
    """
    Get performance metrics for AI services
    """
    try:
        metrics = await ai_orchestrator_service.get_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Metrics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Model management endpoints
@router.get("/models")
async def get_available_models():
    """
    Get list of available AI models and their status
    """
    try:
        models = {
            "pipeline_models": {
                "gpt-4": {"status": "available", "description": "General purpose AI model"},
                "claude-3": {"status": "available", "description": "Advanced reasoning model"},
                "gemini-pro": {"status": "available", "description": "Google's AI model"},
                "biobert": {"status": "available", "description": "Medical domain-specific model"}
            },
            "nlp_models": {
                "spacy": {"status": "available", "description": "General NLP processing"},
                "medspacy": {"status": "available", "description": "Medical NLP processing"},
                "sentence_transformer": {"status": "available", "description": "Semantic similarity"}
            },
            "vector_databases": {
                "pinecone": {"status": "configured" if settings.PINECONE_API_KEY else "not_configured"},
                "weaviate": {"status": "configured" if settings.WEAVIATE_URL else "not_configured"}
            }
        }
        
        return {"models": models, "timestamp": datetime.utcnow().isoformat()}
        
    except Exception as e:
        logger.error(f"Models status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Configuration endpoints
@router.get("/config")
async def get_ai_config():
    """
    Get AI service configuration (public info only)
    """
    try:
        config = {
            "features": {
                "medical_analysis": True,
                "clinical_trial_search": True,
                "expert_recommendations": True,
                "research_collaboration": True,
                "patient_query_processing": True,
                "publication_summarization": True,
                "semantic_search": True,
                "medical_qa": True
            },
            "limits": {
                "max_text_length": 10000,
                "max_batch_size": 50,
                "request_timeout": 30
            },
            "version": "2.0.0"
        }
        
        return config
        
    except Exception as e:
        logger.error(f"Config error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
