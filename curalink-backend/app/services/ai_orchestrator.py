"""
AI Model Orchestrator Service for CuraLink
Coordinates all AI services and provides intelligent routing
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from app.services.ai_pipeline import (
    MultiModelAIService, 
    AIRequest, 
    AIResponse, 
    TaskType, 
    AIModel,
    ai_service
)
from app.services.medical_nlp import (
    MedicalNLPService,
    MedicalAnalysis,
    medical_nlp_service
)
from app.services.vector_db import (
    VectorDBService,
    VectorDocument,
    DocumentType,
    SearchResult,
    vector_db_service
)
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)

class OrchestratorTask(Enum):
    """High-level orchestrator tasks"""
    MEDICAL_CONTENT_ANALYSIS = "medical_content_analysis"
    CLINICAL_TRIAL_MATCHING = "clinical_trial_matching"
    EXPERT_RECOMMENDATION = "expert_recommendation"
    RESEARCH_COLLABORATION = "research_collaboration"
    PATIENT_QUERY_PROCESSING = "patient_query_processing"
    PUBLICATION_SUMMARIZATION = "publication_summarization"
    SEMANTIC_SEARCH = "semantic_search"
    MEDICAL_QA = "medical_qa"

@dataclass
class OrchestratorRequest:
    """Orchestrator request structure"""
    task: OrchestratorTask
    input_data: Dict[str, Any]
    user_context: Dict[str, Any]
    priority: str = "normal"  # low, normal, high, urgent
    timeout: int = 30

@dataclass
class OrchestratorResponse:
    """Orchestrator response structure"""
    task: OrchestratorTask
    result: Any
    confidence: float
    processing_time: float
    models_used: List[str]
    metadata: Dict[str, Any]

class AIOrchestratorService:
    """
    Advanced AI orchestrator that coordinates multiple AI services
    """
    
    def __init__(self):
        self.ai_pipeline = ai_service
        self.medical_nlp = medical_nlp_service
        self.vector_db = vector_db_service
        self.cache = cache_service
        
        # Task routing configuration
        self.task_routing = self._setup_task_routing()
        
        # Performance metrics
        self.metrics = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'average_processing_time': 0.0,
            'model_usage': {}
        }
        
        self._initialized = False
    
    async def initialize(self):
        """Initialize all AI services"""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing AI orchestrator...")
            
            # Initialize all services
            await asyncio.gather(
                self.ai_pipeline.initialize(),
                self.medical_nlp.initialize(),
                self.vector_db.initialize(),
                self.cache.connect()
            )
            
            self._initialized = True
            logger.info("AI orchestrator initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI orchestrator: {e}")
            raise
    
    def _setup_task_routing(self) -> Dict[OrchestratorTask, List[str]]:
        """Setup task routing to different AI services"""
        return {
            OrchestratorTask.MEDICAL_CONTENT_ANALYSIS: [
                'medical_nlp',
                'ai_pipeline'
            ],
            OrchestratorTask.CLINICAL_TRIAL_MATCHING: [
                'vector_db',
                'medical_nlp',
                'ai_pipeline'
            ],
            OrchestratorTask.EXPERT_RECOMMENDATION: [
                'vector_db',
                'ai_pipeline'
            ],
            OrchestratorTask.RESEARCH_COLLABORATION: [
                'vector_db',
                'ai_pipeline'
            ],
            OrchestratorTask.PATIENT_QUERY_PROCESSING: [
                'medical_nlp',
                'ai_pipeline',
                'vector_db'
            ],
            OrchestratorTask.PUBLICATION_SUMMARIZATION: [
                'ai_pipeline'
            ],
            OrchestratorTask.SEMANTIC_SEARCH: [
                'vector_db'
            ],
            OrchestratorTask.MEDICAL_QA: [
                'medical_nlp',
                'ai_pipeline'
            ]
        }
    
    async def process_request(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """
        Process orchestrator request with intelligent routing
        """
        if not self._initialized:
            await self.initialize()
        
        start_time = asyncio.get_event_loop().time()
        
        try:
            self.metrics['total_requests'] += 1
            
            # Check cache for similar requests
            cache_key = await self._generate_cache_key(request)
            cached_result = await self.cache.get(cache_key)
            
            if cached_result:
                logger.info(f"Cache hit for task {request.task.value}")
                return OrchestratorResponse(
                    task=request.task,
                    result=cached_result['result'],
                    confidence=cached_result['confidence'],
                    processing_time=0.001,  # Very fast from cache
                    models_used=cached_result['models_used'],
                    metadata={'cached': True}
                )
            
            # Route to appropriate services
            result = await self._route_request(request)
            
            processing_time = asyncio.get_event_loop().time() - start_time
            
            # Update metrics
            self.metrics['successful_requests'] += 1
            self._update_processing_time(processing_time)
            
            # Cache successful results
            if result.confidence > 0.7:
                await self.cache.set(
                    cache_key,
                    {
                        'result': result.result,
                        'confidence': result.confidence,
                        'models_used': result.models_used
                    },
                    ttl=1800  # 30 minutes
                )
            
            return result
            
        except Exception as e:
            self.metrics['failed_requests'] += 1
            logger.error(f"Orchestrator request failed: {e}")
            
            # Return error response
            return OrchestratorResponse(
                task=request.task,
                result={'error': str(e)},
                confidence=0.0,
                processing_time=asyncio.get_event_loop().time() - start_time,
                models_used=[],
                metadata={'error': True}
            )
    
    async def _route_request(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Route request to appropriate AI services"""
        
        if request.task == OrchestratorTask.MEDICAL_CONTENT_ANALYSIS:
            return await self._handle_medical_content_analysis(request)
        elif request.task == OrchestratorTask.CLINICAL_TRIAL_MATCHING:
            return await self._handle_clinical_trial_matching(request)
        elif request.task == OrchestratorTask.EXPERT_RECOMMENDATION:
            return await self._handle_expert_recommendation(request)
        elif request.task == OrchestratorTask.RESEARCH_COLLABORATION:
            return await self._handle_research_collaboration(request)
        elif request.task == OrchestratorTask.PATIENT_QUERY_PROCESSING:
            return await self._handle_patient_query_processing(request)
        elif request.task == OrchestratorTask.PUBLICATION_SUMMARIZATION:
            return await self._handle_publication_summarization(request)
        elif request.task == OrchestratorTask.SEMANTIC_SEARCH:
            return await self._handle_semantic_search(request)
        elif request.task == OrchestratorTask.MEDICAL_QA:
            return await self._handle_medical_qa(request)
        else:
            raise ValueError(f"Unknown task: {request.task}")
    
    async def _handle_medical_content_analysis(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle medical content analysis"""
        text = request.input_data.get('text', '')
        
        # Perform medical NLP analysis
        medical_analysis = await self.medical_nlp.analyze_medical_text(text)
        
        # Generate AI summary
        ai_request = AIRequest(
            task_type=TaskType.MEDICAL_ANALYSIS,
            input_text=text,
            context={'analysis': medical_analysis},
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        # Combine results
        result = {
            'medical_analysis': {
                'entities': [
                    {
                        'text': entity.text,
                        'type': entity.entity_type.value,
                        'confidence': entity.confidence
                    } for entity in medical_analysis.entities
                ],
                'summary': medical_analysis.summary,
                'sentiment': medical_analysis.sentiment,
                'urgency': medical_analysis.urgency_level,
                'recommendations': medical_analysis.recommendations
            },
            'ai_insights': ai_response.content,
            'overall_confidence': (medical_analysis.confidence_score + ai_response.confidence) / 2
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=result['overall_confidence'],
            processing_time=0,  # Will be set by caller
            models_used=['biobert', 'gpt-4'],
            metadata={'entity_count': len(medical_analysis.entities)}
        )
    
    async def _handle_clinical_trial_matching(self, request: OrchestratorTask) -> OrchestratorResponse:
        """Handle clinical trial matching"""
        patient_condition = request.input_data.get('condition', '')
        patient_location = request.input_data.get('location', '')
        preferences = request.input_data.get('preferences', {})
        
        # Extract medical entities
        medical_analysis = await self.medical_nlp.analyze_medical_text(patient_condition)
        
        # Search for matching clinical trials
        search_query = f"Clinical trial for {patient_condition}"
        if patient_location:
            search_query += f" in {patient_location}"
        
        search_results = await self.vector_db.search_similar(
            query=search_query,
            document_type=DocumentType.CLINICAL_TRIAL,
            top_k=10,
            filters={'status': 'recruiting'} if preferences.get('recruiting_only') else None
        )
        
        # Rank and filter results
        ranked_trials = await self._rank_clinical_trials(search_results, medical_analysis, preferences)
        
        # Generate AI recommendations
        ai_request = AIRequest(
            task_type=TaskType.SUMMARIZATION,
            input_text=f"Patient condition: {patient_condition}. Found {len(ranked_trials)} matching trials.",
            context={'trials': ranked_trials, 'patient_analysis': medical_analysis},
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        result = {
            'patient_analysis': {
                'condition': patient_condition,
                'entities': [entity.text for entity in medical_analysis.entities],
                'urgency': medical_analysis.urgency_level
            },
            'matched_trials': ranked_trials,
            'ai_recommendations': ai_response.content,
            'total_matches': len(ranked_trials)
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=0.85,
            processing_time=0,
            models_used=['biobert', 'sentence_transformer', 'gpt-4'],
            metadata={'trial_count': len(ranked_trials)}
        )
    
    async def _handle_expert_recommendation(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle expert recommendation"""
        medical_condition = request.input_data.get('condition', '')
        specialty_needed = request.input_data.get('specialty', '')
        location = request.input_data.get('location', '')
        
        # Build search query
        search_query = f"Medical expert {specialty_needed} for {medical_condition}"
        if location:
            search_query += f" in {location}"
        
        # Search for experts
        search_results = await self.vector_db.search_similar(
            query=search_query,
            document_type=DocumentType.EXPERT_PROFILE,
            top_k=10
        )
        
        # Rank experts by relevance
        ranked_experts = await self._rank_experts(search_results, medical_condition, specialty_needed)
        
        # Generate AI summary
        ai_request = AIRequest(
            task_type=TaskType.SUMMARIZATION,
            input_text=f"Find experts for {medical_condition} with specialty {specialty_needed}",
            context={'experts': ranked_experts},
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        result = {
            'search_criteria': {
                'condition': medical_condition,
                'specialty': specialty_needed,
                'location': location
            },
            'recommended_experts': ranked_experts,
            'ai_summary': ai_response.content,
            'total_experts': len(ranked_experts)
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=0.8,
            processing_time=0,
            models_used=['sentence_transformer', 'gpt-4'],
            metadata={'expert_count': len(ranked_experts)}
        )
    
    async def _handle_research_collaboration(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle research collaboration matching"""
        research_interests = request.input_data.get('interests', [])
        current_institution = request.input_data.get('institution', '')
        collaboration_type = request.input_data.get('type', 'research')
        
        # Search for potential collaborators
        search_query = f"Research collaboration {' '.join(research_interests)}"
        
        search_results = await self.vector_db.search_similar(
            query=search_query,
            document_type=DocumentType.EXPERT_PROFILE,
            top_k=15
        )
        
        # Filter and rank collaborators
        potential_collaborators = await self._rank_collaborators(
            search_results, 
            research_interests, 
            current_institution
        )
        
        # Generate collaboration suggestions
        ai_request = AIRequest(
            task_type=TaskType.SUMMARIZATION,
            input_text=f"Find research collaborators for interests: {', '.join(research_interests)}",
            context={'collaborators': potential_collaborators},
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        result = {
            'research_profile': {
                'interests': research_interests,
                'institution': current_institution,
                'collaboration_type': collaboration_type
            },
            'potential_collaborators': potential_collaborators,
            'ai_suggestions': ai_response.content,
            'total_matches': len(potential_collaborators)
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=0.75,
            processing_time=0,
            models_used=['sentence_transformer', 'gpt-4'],
            metadata={'collaborator_count': len(potential_collaborators)}
        )
    
    async def _handle_patient_query_processing(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle patient query processing"""
        query = request.input_data.get('query', '')
        patient_history = request.input_data.get('history', {})
        
        # Analyze query with medical NLP
        medical_analysis = await self.medical_nlp.analyze_medical_text(query)
        
        # Generate comprehensive response
        ai_request = AIRequest(
            task_type=TaskType.QUESTION_ANSWERING,
            input_text=query,
            context={
                'medical_analysis': medical_analysis,
                'patient_history': patient_history,
                'audience': 'patient'
            },
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        # Find related resources
        related_resources = await self._find_related_resources(query, medical_analysis)
        
        result = {
            'query_analysis': {
                'original_query': query,
                'entities': [entity.text for entity in medical_analysis.entities],
                'urgency': medical_analysis.urgency_level,
                'sentiment': medical_analysis.sentiment
            },
            'ai_response': ai_response.content,
            'recommendations': medical_analysis.recommendations,
            'related_resources': related_resources
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=0.8,
            processing_time=0,
            models_used=['biobert', 'gpt-4'],
            metadata={'entity_count': len(medical_analysis.entities)}
        )
    
    async def _handle_publication_summarization(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle publication summarization"""
        publication_text = request.input_data.get('text', '')
        audience = request.input_data.get('audience', 'general')
        
        # Generate summary with AI
        ai_request = AIRequest(
            task_type=TaskType.SUMMARIZATION,
            input_text=publication_text,
            context={'audience': audience},
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        # Extract key insights
        insights_request = AIRequest(
            task_type=TaskType.MEDICAL_ANALYSIS,
            input_text=publication_text,
            context={'task': 'extract_key_insights'},
            model_preference=AIModel.CLAUDE_3
        )
        
        insights_response = await self.ai_pipeline.process_request(insights_request)
        
        result = {
            'summary': ai_response.content,
            'key_insights': insights_response.content,
            'audience': audience,
            'original_length': len(publication_text)
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=ai_response.confidence,
            processing_time=0,
            models_used=['gpt-4', 'claude-3'],
            metadata={'original_length': len(publication_text)}
        )
    
    async def _handle_semantic_search(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle semantic search"""
        query = request.input_data.get('query', '')
        document_type = DocumentType(request.input_data.get('document_type', 'publication'))
        filters = request.input_data.get('filters', {})
        top_k = request.input_data.get('top_k', 10)
        
        # Perform semantic search
        search_results = await self.vector_db.search_similar(
            query=query,
            document_type=document_type,
            top_k=top_k,
            filters=filters
        )
        
        # Process results
        processed_results = []
        for result in search_results:
            processed_results.append({
                'id': result.document.id,
                'title': result.document.metadata.get('title', ''),
                'description': result.document.text[:500],
                'score': result.score,
                'relevance': result.relevance,
                'metadata': result.document.metadata
            })
        
        result = {
            'query': query,
            'document_type': document_type.value,
            'results': processed_results,
            'total_results': len(processed_results),
            'filters': filters
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=0.9,
            processing_time=0,
            models_used=['sentence_transformer'],
            metadata={'result_count': len(processed_results)}
        )
    
    async def _handle_medical_qa(self, request: OrchestratorRequest) -> OrchestratorResponse:
        """Handle medical Q&A"""
        question = request.input_data.get('question', '')
        context = request.input_data.get('context', '')
        
        # Analyze question
        medical_analysis = await self.medical_nlp.analyze_medical_text(question)
        
        # Generate answer
        ai_request = AIRequest(
            task_type=TaskType.QUESTION_ANSWERING,
            input_text=question,
            context={
                'medical_context': context,
                'question_analysis': medical_analysis,
                'audience': 'medical_professional'
            },
            model_preference=AIModel.GPT4
        )
        
        ai_response = await self.ai_pipeline.process_request(ai_request)
        
        # Find supporting evidence
        evidence = await self._find_supporting_evidence(question, context)
        
        result = {
            'question': question,
            'answer': ai_response.content,
            'confidence': ai_response.confidence,
            'supporting_evidence': evidence,
            'question_analysis': {
                'entities': [entity.text for entity in medical_analysis.entities],
                'complexity': 'high' if len(medical_analysis.entities) > 5 else 'medium' if len(medical_analysis.entities) > 2 else 'low'
            }
        }
        
        return OrchestratorResponse(
            task=request.task,
            result=result,
            confidence=ai_response.confidence,
            processing_time=0,
            models_used=['biobert', 'gpt-4'],
            metadata={'evidence_count': len(evidence)}
        )
    
    # Helper methods
    async def _generate_cache_key(self, request: OrchestratorRequest) -> str:
        """Generate cache key for request"""
        import hashlib
        key_data = f"{request.task.value}:{json.dumps(request.input_data, sort_keys=True)}"
        return f"orchestrator:{hashlib.md5(key_data.encode()).hexdigest()}"
    
    async def _rank_clinical_trials(self, search_results: List[SearchResult], analysis, preferences) -> List[Dict]:
        """Rank clinical trials by relevance"""
        ranked = []
        for result in search_results:
            trial_data = result.document.metadata
            score = result.score
            
            # Boost score based on patient preferences
            if preferences.get('recruiting_only') and trial_data.get('status') == 'recruiting':
                score *= 1.2
            
            if preferences.get('location') and trial_data.get('location'):
                # Simple location matching boost
                if preferences['location'].lower() in trial_data['location'].lower():
                    score *= 1.1
            
            ranked.append({
                'trial': trial_data,
                'relevance_score': score,
                'match_reasons': ['Semantic similarity', 'Status match'] if score > 0.8 else ['Basic match']
            })
        
        # Sort by relevance score
        ranked.sort(key=lambda x: x['relevance_score'], reverse=True)
        return ranked[:5]  # Return top 5
    
    async def _rank_experts(self, search_results: List[SearchResult], condition: str, specialty: str) -> List[Dict]:
        """Rank experts by relevance"""
        ranked = []
        for result in search_results:
            expert_data = result.document.metadata
            
            # Calculate relevance score
            score = result.score
            if specialty.lower() in expert_data.get('specialties', '').lower():
                score *= 1.3
            
            ranked.append({
                'expert': expert_data,
                'relevance_score': score,
                'match_reasons': ['Specialty match', 'Experience']
            })
        
        ranked.sort(key=lambda x: x['relevance_score'], reverse=True)
        return ranked[:5]
    
    async def _rank_collaborators(self, search_results: List[SearchResult], interests: List[str], institution: str) -> List[Dict]:
        """Rank research collaborators"""
        ranked = []
        for result in search_results:
            collaborator_data = result.document.metadata
            
            # Calculate compatibility score
            score = result.score
            
            # Boost for shared interests
            collaborator_interests = collaborator_data.get('researchInterests', '').lower()
            shared_interests = sum(1 for interest in interests if interest.lower() in collaborator_interests)
            if shared_interests > 0:
                score *= (1 + shared_interests * 0.1)
            
            ranked.append({
                'collaborator': collaborator_data,
                'compatibility_score': score,
                'shared_interests': shared_interests
            })
        
        ranked.sort(key=lambda x: x['compatibility_score'], reverse=True)
        return ranked[:5]
    
    async def _find_related_resources(self, query: str, analysis) -> List[Dict]:
        """Find related resources for patient query"""
        resources = []
        
        # Search for related publications
        pub_results = await self.vector_db.search_similar(
            query=query,
            document_type=DocumentType.PUBLICATION,
            top_k=3
        )
        
        for result in pub_results:
            resources.append({
                'type': 'publication',
                'title': result.document.metadata.get('title', ''),
                'relevance': result.relevance
            })
        
        # Search for related trials
        trial_results = await self.vector_db.search_similar(
            query=query,
            document_type=DocumentType.CLINICAL_TRIAL,
            top_k=2
        )
        
        for result in trial_results:
            resources.append({
                'type': 'clinical_trial',
                'title': result.document.metadata.get('title', ''),
                'relevance': result.relevance
            })
        
        return resources
    
    async def _find_supporting_evidence(self, question: str, context: str) -> List[Dict]:
        """Find supporting evidence for medical answers"""
        evidence = []
        
        # Search for relevant publications
        search_query = f"{question} {context}"
        pub_results = await self.vector_db.search_similar(
            query=search_query,
            document_type=DocumentType.PUBLICATION,
            top_k=3
        )
        
        for result in pub_results:
            evidence.append({
                'type': 'publication',
                'title': result.document.metadata.get('title', ''),
                'excerpt': result.document.text[:200],
                'confidence': result.score
            })
        
        return evidence
    
    def _update_processing_time(self, processing_time: float):
        """Update average processing time"""
        current_avg = self.metrics['average_processing_time']
        total_requests = self.metrics['total_requests']
        
        # Calculate new average
        new_avg = ((current_avg * (total_requests - 1)) + processing_time) / total_requests
        self.metrics['average_processing_time'] = new_avg
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get orchestrator metrics"""
        return {
            'metrics': self.metrics.copy(),
            'services': {
                'ai_pipeline': self.ai_pipeline.get_metrics(),
                'medical_nlp': self.medical_nlp.get_health_status(),
                'vector_db': await self.vector_db.get_stats(),
                'cache': await self.cache.get_stats()
            }
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        health = {
            'status': 'healthy',
            'services': {},
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Check all services
        try:
            # AI Pipeline
            ai_metrics = self.ai_pipeline.get_metrics()
            health['services']['ai_pipeline'] = {
                'status': 'healthy' if ai_metrics['success_rate'] > 0.8 else 'degraded',
                'success_rate': ai_metrics['success_rate']
            }
            
            # Medical NLP
            nlp_health = self.medical_nlp.get_health_status()
            health['services']['medical_nlp'] = {
                'status': 'healthy' if nlp_health['initialized'] else 'unhealthy',
                'models_loaded': nlp_health['models_loaded']
            }
            
            # Vector Database
            vector_health = await self.vector_db.health_check()
            health['services']['vector_db'] = vector_health
            
            # Cache
            cache_health = await self.cache.health_check()
            health['services']['cache'] = cache_health
            
            # Overall status
            service_statuses = [s.get('status', 'unhealthy') for s in health['services'].values()]
            if all(status == 'healthy' for status in service_statuses):
                health['status'] = 'healthy'
            elif any(status == 'unhealthy' for status in service_statuses):
                health['status'] = 'unhealthy'
            else:
                health['status'] = 'degraded'
                
        except Exception as e:
            health['status'] = 'unhealthy'
            health['error'] = str(e)
        
        return health

# Global AI orchestrator service instance
ai_orchestrator_service = AIOrchestratorService()
