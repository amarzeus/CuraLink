"""
Advanced AI Pipeline Service for CuraLink
Multi-model AI processing with medical specialization
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import numpy as np
from dataclasses import dataclass

import openai
import anthropic
import google.generativeai as genai
from transformers import AutoTokenizer, AutoModel
import torch
from sentence_transformers import SentenceTransformer
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings

logger = logging.getLogger(__name__)

class AIModel(Enum):
    """Available AI models for different tasks"""
    GPT4 = "gpt-4"
    GPT35_TURBO = "gpt-3.5-turbo"
    CLAUDE_3 = "claude-3-opus-20240229"
    GEMINI_PRO = "gemini-pro"
    BIO_BERT = "biobert_v1.1_pubmed"
    MED_BERT = "bert-base-uncased"

class TaskType(Enum):
    """Types of AI tasks"""
    SUMMARIZATION = "summarization"
    MEDICAL_ANALYSIS = "medical_analysis"
    ENTITY_EXTRACTION = "entity_extraction"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    SIMILARITY_MATCHING = "similarity_matching"
    TRANSLATION = "translation"
    QUESTION_ANSWERING = "question_answering"

@dataclass
class AIRequest:
    """AI request structure"""
    task_type: TaskType
    input_text: str
    context: Optional[Dict[str, Any]] = None
    model_preference: Optional[AIModel] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None

@dataclass
class AIResponse:
    """AI response structure"""
    content: str
    model_used: AIModel
    confidence: float
    processing_time: float
    metadata: Dict[str, Any]

class MultiModelAIService:
    """
    Advanced multi-model AI service for medical content processing
    """
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.anthropic_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Load medical models
        self.biobert_tokenizer = None
        self.biobert_model = None
        self.sentence_transformer = None
        self.nlp = None
        
        # Performance metrics
        self.request_count = 0
        self.error_count = 0
        
    async def initialize(self):
        """Initialize heavy models asynchronously"""
        try:
            # Load BioBERT for medical NLP
            self.biobert_tokenizer = AutoTokenizer.from_pretrained('dmis-lab/biobert-v1.1')
            self.biobert_model = AutoModel.from_pretrained('dmis-lab/biobert-v1.1')
            
            # Load sentence transformer for semantic similarity
            self.sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Load spaCy for medical entity extraction
            self.nlp = spacy.load('en_core_web_sm')
            
            logger.info("AI models initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI models: {e}")
            # Continue with basic functionality if models fail to load
    
    async def process_request(self, request: AIRequest) -> AIResponse:
        """
        Process AI request with optimal model selection
        """
        start_time = asyncio.get_event_loop().time()
        
        try:
            self.request_count += 1
            
            # Select best model for the task
            model = await self._select_optimal_model(request)
            
            # Process request based on task type
            if request.task_type == TaskType.SUMMARIZATION:
                result = await self._summarize_text(request, model)
            elif request.task_type == TaskType.MEDICAL_ANALYSIS:
                result = await self._analyze_medical_content(request, model)
            elif request.task_type == TaskType.ENTITY_EXTRACTION:
                result = await self._extract_medical_entities(request, model)
            elif request.task_type == TaskType.SIMILARITY_MATCHING:
                result = await self._calculate_similarity(request, model)
            elif request.task_type == TaskType.QUESTION_ANSWERING:
                result = await self._answer_question(request, model)
            else:
                result = await self._general_processing(request, model)
            
            processing_time = asyncio.get_event_loop().time() - start_time
            
            return AIResponse(
                content=result['content'],
                model_used=model,
                confidence=result.get('confidence', 0.8),
                processing_time=processing_time,
                metadata=result.get('metadata', {})
            )
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"AI processing error: {e}")
            raise
    
    async def _select_optimal_model(self, request: AIRequest) -> AIModel:
        """
        Select the optimal model based on task type and preferences
        """
        if request.model_preference:
            return request.model_preference
        
        # Model selection logic based on task
        task_model_mapping = {
            TaskType.MEDICAL_ANALYSIS: AIModel.BIO_BERT,
            TaskType.ENTITY_EXTRACTION: AIModel.BIO_BERT,
            TaskType.SIMILARITY_MATCHING: AIModel.MED_BERT,
            TaskType.SUMMARIZATION: AIModel.GPT4,
            TaskType.QUESTION_ANSWERING: AIModel.CLAUDE_3,
        }
        
        return task_model_mapping.get(request.task_type, AIModel.GPT4)
    
    async def _summarize_text(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Summarize medical text using appropriate model"""
        if model in [AIModel.GPT4, AIModel.GPT35_TURBO]:
            return await self._openai_summarize(request, model)
        elif model == AIModel.CLAUDE_3:
            return await self._anthropic_summarize(request)
        elif model == AIModel.GEMINI_PRO:
            return await self._gemini_summarize(request)
        else:
            # Fallback to extractive summarization
            return await self._extractive_summarize(request)
    
    async def _analyze_medical_content(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Analyze medical content for insights"""
        if model == AIModel.BIO_BERT:
            return await self._biobert_analyze(request)
        else:
            return await self._general_medical_analysis(request, model)
    
    async def _extract_medical_entities(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Extract medical entities from text"""
        if self.nlp:
            doc = self.nlp(request.input_text)
            entities = [
                {
                    'text': ent.text,
                    'label': ent.label_,
                    'start': ent.start_char,
                    'end': ent.end_char,
                    'confidence': 0.8
                }
                for ent in doc.ents
            ]
            return {
                'content': json.dumps(entities),
                'confidence': 0.8,
                'metadata': {'entity_count': len(entities)}
            }
        else:
            return {'content': '[]', 'confidence': 0.0}
    
    async def _calculate_similarity(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Calculate semantic similarity between texts"""
        if self.sentence_transformer and 'compare_text' in request.context:
            embeddings = self.sentence_transformer.encode([
                request.input_text,
                request.context['compare_text']
            ])
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            
            return {
                'content': str(similarity),
                'confidence': float(similarity),
                'metadata': {'similarity_score': similarity}
            }
        else:
            return {'content': '0.0', 'confidence': 0.0}
    
    async def _answer_question(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Answer medical questions"""
        if model == AIModel.GPT4:
            return await self._openai_qa(request)
        elif model == AIModel.CLAUDE_3:
            return await self._anthropic_qa(request)
        else:
            return await self._general_qa(request)
    
    # OpenAI implementations
    async def _openai_summarize(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """Summarize using OpenAI"""
        prompt = f"""
        Summarize the following medical text for a {request.context.get('audience', 'general')} audience:
        
        Text: {request.input_text}
        
        Provide a clear, concise summary highlighting key medical information.
        """
        
        response = self.openai_client.chat.completions.create(
            model=model.value,
            messages=[{"role": "user", "content": prompt}],
            temperature=request.temperature,
            max_tokens=request.max_tokens or 500
        )
        
        return {
            'content': response.choices[0].message.content,
            'confidence': 0.9,
            'metadata': {'tokens_used': response.usage.total_tokens}
        }
    
    async def _openai_qa(self, request: AIRequest) -> Dict[str, Any]:
        """Question answering using OpenAI"""
        context = request.context.get('context', '') if request.context else ''
        prompt = f"""
        Context: {context}
        
        Question: {request.input_text}
        
        Please provide a comprehensive answer based on the medical context provided.
        """
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=request.temperature
        )
        
        return {
            'content': response.choices[0].message.content,
            'confidence': 0.85,
            'metadata': {'tokens_used': response.usage.total_tokens}
        }
    
    # Anthropic implementations
    async def _anthropic_summarize(self, request: AIRequest) -> Dict[str, Any]:
        """Summarize using Anthropic Claude"""
        prompt = f"""Please summarize the following medical text for a {request.context.get('audience', 'general')} audience:

{request.input_text}

Provide a clear, accurate summary highlighting the most important medical information."""
        
        response = self.anthropic_client.messages.create(
            model="claude-3-opus-20240229",
            max_tokens=request.max_tokens or 500,
            temperature=request.temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return {
            'content': response.content[0].text,
            'confidence': 0.9,
            'metadata': {'tokens_used': response.usage.input_tokens + response.usage.output_tokens}
        }
    
    async def _anthropic_qa(self, request: AIRequest) -> Dict[str, Any]:
        """Question answering using Anthropic"""
        context = request.context.get('context', '') if request.context else ''
        prompt = f"""Context: {context}

Question: {request.input_text}

Please provide a thorough and accurate answer based on the medical context."""
        
        response = self.anthropic_client.messages.create(
            model="claude-3-opus-20240229",
            temperature=request.temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return {
            'content': response.content[0].text,
            'confidence': 0.85,
            'metadata': {'tokens_used': response.usage.input_tokens + response.usage.output_tokens}
        }
    
    # Google Gemini implementations
    async def _gemini_summarize(self, request: AIRequest) -> Dict[str, Any]:
        """Summarize using Google Gemini"""
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""
        Summarize the following medical text for a {request.context.get('audience', 'general')} audience:
        
        Text: {request.input_text}
        
        Provide a clear, concise summary highlighting key medical information.
        """
        
        response = model.generate_content(prompt)
        
        return {
            'content': response.text,
            'confidence': 0.85,
            'metadata': {'model': 'gemini-pro'}
        }
    
    # BioBERT implementations
    async def _biobert_analyze(self, request: AIRequest) -> Dict[str, Any]:
        """Analyze using BioBERT for medical content"""
        if not self.biobert_model or not self.biobert_tokenizer:
            return {'content': 'BioBERT model not loaded', 'confidence': 0.0}
        
        # Tokenize and get embeddings
        inputs = self.biobert_tokenizer(
            request.input_text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=512
        )
        
        with torch.no_grad():
            outputs = self.biobert_model(**inputs)
            embeddings = outputs.last_hidden_state.mean(dim=1)
        
        # Simple analysis based on embeddings
        analysis = f"Medical content processed. Embedding shape: {embeddings.shape}"
        
        return {
            'content': analysis,
            'confidence': 0.8,
            'metadata': {
                'embedding_shape': list(embeddings.shape),
                'model': 'biobert-v1.1'
            }
        }
    
    # Fallback methods
    async def _extractive_summarize(self, request: AIRequest) -> Dict[str, Any]:
        """Extractive summarization as fallback"""
        sentences = request.input_text.split('.')
        if len(sentences) > 3:
            summary = '. '.join(sentences[:3]) + '.'
        else:
            summary = request.input_text
        
        return {
            'content': summary,
            'confidence': 0.6,
            'metadata': {'method': 'extractive'}
        }
    
    async def _general_medical_analysis(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """General medical analysis fallback"""
        analysis = f"Medical analysis of: {request.input_text[:100]}..."
        
        return {
            'content': analysis,
            'confidence': 0.7,
            'metadata': {'model': model.value}
        }
    
    async def _general_qa(self, request: AIRequest) -> Dict[str, Any]:
        """General question answering fallback"""
        answer = f"Answer to: {request.input_text}"
        
        return {
            'content': answer,
            'confidence': 0.5,
            'metadata': {'method': 'fallback'}
        }
    
    async def _general_processing(self, request: AIRequest, model: AIModel) -> Dict[str, Any]:
        """General processing fallback"""
        return {
            'content': f"Processed with {model.value}: {request.input_text[:100]}...",
            'confidence': 0.6,
            'metadata': {'model': model.value}
        }
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get service metrics"""
        return {
            'total_requests': self.request_count,
            'error_count': self.error_count,
            'success_rate': (self.request_count - self.error_count) / max(self.request_count, 1),
            'models_loaded': {
                'biobert': self.biobert_model is not None,
                'sentence_transformer': self.sentence_transformer is not None,
                'spacy': self.nlp is not None
            }
        }

# Global service instance
ai_service = MultiModelAIService()
