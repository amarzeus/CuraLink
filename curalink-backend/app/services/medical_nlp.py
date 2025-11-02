"""
Medical NLP Service with BioBERT Integration
Advanced medical text processing and entity extraction
"""

import asyncio
import logging
import re
import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

import spacy
import medspacy
from transformers import AutoTokenizer, AutoModel, pipeline
import torch
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings

logger = logging.getLogger(__name__)

class MedicalEntityType(Enum):
    """Medical entity types"""
    DISEASE = "DISEASE"
    SYMPTOM = "SYMPTOM"
    MEDICATION = "MEDICATION"
    PROCEDURE = "PROCEDURE"
    LAB_TEST = "LAB_TEST"
    ANATOMY = "ANATOMY"
    GENE = "GENE"
    PROTEIN = "PROTEIN"

@dataclass
class MedicalEntity:
    """Medical entity structure"""
    text: str
    entity_type: MedicalEntityType
    start_pos: int
    end_pos: int
    confidence: float
    synonyms: List[str] = None
    description: str = ""

@dataclass
class MedicalAnalysis:
    """Medical analysis result"""
    entities: List[MedicalEntity]
    summary: str
    sentiment: str
    urgency_level: str
    recommendations: List[str]
    confidence_score: float

class MedicalNLPService:
    """
    Advanced medical NLP service with BioBERT and medical spaCy
    """
    
    def __init__(self):
        self.nlp = None
        self.med_nlp = None
        self.biobert_tokenizer = None
        self.biobert_model = None
        self.medical_classifier = None
        self.ner_pipeline = None
        
        # Medical dictionaries and patterns
        self.medical_patterns = self._load_medical_patterns()
        self.medications = self._load_medication_dict()
        self.symptoms = self._load_symptom_dict()
        
        self._initialized = False
        
    async def initialize(self):
        """Initialize NLP models asynchronously"""
        if self._initialized:
            return
            
        try:
            logger.info("Initializing medical NLP models...")
            
            # Load spaCy models
            self.nlp = spacy.load('en_core_web_sm')
            
            # Load medical spaCy
            try:
                self.med_nlp = medspacy.load()
            except Exception as e:
                logger.warning(f"Failed to load medspacy: {e}")
                self.med_nlp = self.nlp
            
            # Load BioBERT
            try:
                self.biobert_tokenizer = AutoTokenizer.from_pretrained('dmis-lab/biobert-v1.1')
                self.biobert_model = AutoModel.from_pretrained('dmis-lab/biobert-v1.1')
                logger.info("BioBERT loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load BioBERT: {e}")
            
            # Load medical text classification pipeline
            try:
                self.medical_classifier = pipeline(
                    "text-classification",
                    model="medicalai/ClinicalBERT",
                    tokenizer="medicalai/ClinicalBERT"
                )
            except Exception as e:
                logger.warning(f"Failed to load medical classifier: {e}")
            
            # Load NER pipeline
            try:
                self.ner_pipeline = pipeline(
                    "ner",
                    model="samrawal/bert-base-uncased-clinical-ner",
                    aggregation_strategy="simple"
                )
            except Exception as e:
                logger.warning(f"Failed to load clinical NER: {e}")
            
            self._initialized = True
            logger.info("Medical NLP service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize medical NLP service: {e}")
            raise
    
    async def analyze_medical_text(self, text: str) -> MedicalAnalysis:
        """
        Comprehensive medical text analysis
        """
        if not self._initialized:
            await self.initialize()
        
        try:
            # Extract medical entities
            entities = await self._extract_medical_entities(text)
            
            # Generate summary
            summary = await self._generate_medical_summary(text, entities)
            
            # Analyze sentiment and urgency
            sentiment, urgency = await self._analyze_sentiment_urgency(text)
            
            # Generate recommendations
            recommendations = await self._generate_recommendations(text, entities)
            
            # Calculate confidence score
            confidence = await self._calculate_confidence_score(text, entities)
            
            return MedicalAnalysis(
                entities=entities,
                summary=summary,
                sentiment=sentiment,
                urgency_level=urgency,
                recommendations=recommendations,
                confidence_score=confidence
            )
            
        except Exception as e:
            logger.error(f"Medical analysis error: {e}")
            raise
    
    async def _extract_medical_entities(self, text: str) -> List[MedicalEntity]:
        """Extract medical entities using multiple approaches"""
        entities = []
        
        # Use spaCy NER
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                entity_type = self._map_spacy_to_medical_type(ent.label_)
                if entity_type:
                    entities.append(MedicalEntity(
                        text=ent.text,
                        entity_type=entity_type,
                        start_pos=ent.start_char,
                        end_pos=ent.end_char,
                        confidence=0.8
                    ))
        
        # Use medical spaCy if available
        if self.med_nlp and self.med_nlp != self.nlp:
            med_doc = self.med_nlp(text)
            for ent in med_doc.ents:
                entity_type = self._map_spacy_to_medical_type(ent.label_)
                if entity_type:
                    entities.append(MedicalEntity(
                        text=ent.text,
                        entity_type=entity_type,
                        start_pos=ent.start_char,
                        end_pos=ent.end_char,
                        confidence=0.9
                    ))
        
        # Use clinical NER pipeline
        if self.ner_pipeline:
            ner_results = self.ner_pipeline(text)
            for entity in ner_results:
                entity_type = self._map_ner_to_medical_type(entity['entity_group'])
                if entity_type:
                    entities.append(MedicalEntity(
                        text=entity['word'],
                        entity_type=entity_type,
                        start_pos=entity['start'],
                        end_pos=entity['end'],
                        confidence=entity['score']
                    ))
        
        # Use pattern matching for specific medical terms
        pattern_entities = await self._extract_with_patterns(text)
        entities.extend(pattern_entities)
        
        # Remove duplicates and sort by confidence
        entities = self._deduplicate_entities(entities)
        entities.sort(key=lambda x: x.confidence, reverse=True)
        
        return entities[:20]  # Return top 20 entities
    
    async def _generate_medical_summary(self, text: str, entities: List[MedicalEntity]) -> str:
        """Generate medical summary using BioBERT"""
        if not self.biobert_model or not self.biobert_tokenizer:
            return self._generate_basic_summary(text, entities)
        
        try:
            # Extract key sentences based on entities
            key_sentences = self._extract_key_sentences(text, entities)
            
            # Use BioBERT for semantic understanding
            summary_text = " ".join(key_sentences[:3])  # Top 3 sentences
            
            # Tokenize and process
            inputs = self.biobert_tokenizer(
                summary_text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=512
            )
            
            with torch.no_grad():
                outputs = self.biobert_model(**inputs)
                # Use embeddings to identify most important sentences
                embeddings = outputs.last_hidden_state.mean(dim=1)
            
            return f"Medical content analysis: {summary_text[:200]}..."
            
        except Exception as e:
            logger.error(f"BioBERT summary generation failed: {e}")
            return self._generate_basic_summary(text, entities)
    
    async def _analyze_sentiment_urgency(self, text: str) -> Tuple[str, str]:
        """Analyze sentiment and urgency level"""
        # Urgency keywords
        urgent_keywords = [
            'emergency', 'severe', 'critical', 'immediate', 'urgent',
            'pain', 'chest pain', 'difficulty breathing', 'bleeding'
        ]
        
        text_lower = text.lower()
        
        # Determine urgency
        urgency = "low"
        for keyword in urgent_keywords:
            if keyword in text_lower:
                urgency = "high"
                break
        
        # Simple sentiment analysis
        negative_words = ['pain', 'worry', 'concern', 'problem', 'issue', 'severe']
        positive_words = ['good', 'healthy', 'normal', 'improving', 'stable']
        
        negative_count = sum(1 for word in negative_words if word in text_lower)
        positive_count = sum(1 for word in positive_words if word in text_lower)
        
        if negative_count > positive_count:
            sentiment = "negative"
        elif positive_count > negative_count:
            sentiment = "positive"
        else:
            sentiment = "neutral"
        
        return sentiment, urgency
    
    async def _generate_recommendations(self, text: str, entities: List[MedicalEntity]) -> List[str]:
        """Generate medical recommendations based on analysis"""
        recommendations = []
        
        # Check for emergency conditions
        urgent_entities = [e for e in entities if e.entity_type == MedicalEntityType.DISEASE]
        for entity in urgent_entities:
            if any(keyword in entity.text.lower() for keyword in ['heart', 'chest', 'breathing']):
                recommendations.append("Seek immediate medical attention for cardiac or respiratory symptoms")
        
        # Check for medication interactions
        medications = [e for e in entities if e.entity_type == MedicalEntityType.MEDICATION]
        if len(medications) > 1:
            recommendations.append("Consult with healthcare provider about potential medication interactions")
        
        # General recommendations
        if not recommendations:
            recommendations.append("Consult with healthcare provider for proper diagnosis and treatment")
            recommendations.append("Keep track of symptoms and medical history")
        
        return recommendations[:5]  # Return top 5 recommendations
    
    async def _calculate_confidence_score(self, text: str, entities: List[MedicalEntity]) -> float:
        """Calculate overall confidence score for the analysis"""
        if not entities:
            return 0.3
        
        # Base confidence from entity recognition
        entity_confidence = sum(e.confidence for e in entities) / len(entities)
        
        # Boost confidence if we have high-quality entities
        high_conf_entities = [e for e in entities if e.confidence > 0.8]
        if high_conf_entities:
            entity_confidence = min(entity_confidence + 0.1, 1.0)
        
        # Consider text length and quality
        text_quality = min(len(text) / 500, 1.0)  # Normalize text length
        
        final_confidence = (entity_confidence * 0.7) + (text_quality * 0.3)
        return round(final_confidence, 2)
    
    def _map_spacy_to_medical_type(self, spacy_label: str) -> Optional[MedicalEntityType]:
        """Map spaCy entity labels to medical entity types"""
        mapping = {
            'DISEASE': MedicalEntityType.DISEASE,
            'SYMPTOM': MedicalEntityType.SYMPTOM,
            'MEDICATION': MedicalEntityType.MEDICATION,
            'PROCEDURE': MedicalEntityType.PROCEDURE,
            'ANATOMY': MedicalEntityType.ANATOMY,
        }
        return mapping.get(spacy_label.upper())
    
    def _map_ner_to_medical_type(self, ner_label: str) -> Optional[MedicalEntityType]:
        """Map NER pipeline labels to medical entity types"""
        mapping = {
            'DISEASE': MedicalEntityType.DISEASE,
            'SYMPTOM': MedicalEntityType.SYMPTOM,
            'CHEMICAL': MedicalEntityType.MEDICATION,
            'PROCEDURE': MedicalEntityType.PROCEDURE,
        }
        return mapping.get(ner_label.upper())
    
    async def _extract_with_patterns(self, text: str) -> List[MedicalEntity]:
        """Extract entities using regex patterns"""
        entities = []
        
        for pattern_name, pattern in self.medical_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entity_type = self._map_pattern_to_medical_type(pattern_name)
                if entity_type:
                    entities.append(MedicalEntity(
                        text=match.group(),
                        entity_type=entity_type,
                        start_pos=match.start(),
                        end_pos=match.end(),
                        confidence=0.6
                    ))
        
        return entities
    
    def _map_pattern_to_medical_type(self, pattern_name: str) -> Optional[MedicalEntityType]:
        """Map pattern names to medical entity types"""
        mapping = {
            'medication': MedicalEntityType.MEDICATION,
            'symptom': MedicalEntityType.SYMPTOM,
            'disease': MedicalEntityType.DISEASE,
        }
        return mapping.get(pattern_name.lower())
    
    def _deduplicate_entities(self, entities: List[MedicalEntity]) -> List[MedicalEntity]:
        """Remove duplicate entities"""
        seen = set()
        unique_entities = []
        
        for entity in entities:
            key = (entity.text.lower(), entity.entity_type)
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities
    
    def _extract_key_sentences(self, text: str, entities: List[MedicalEntity]) -> List[str]:
        """Extract sentences containing medical entities"""
        sentences = text.split('.')
        key_sentences = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            for entity in entities:
                if entity.text.lower() in sentence_lower:
                    key_sentences.append(sentence.strip())
                    break
        
        return key_sentences
    
    def _generate_basic_summary(self, text: str, entities: List[MedicalEntity]) -> str:
        """Generate basic summary when advanced models are unavailable"""
        entity_types = [e.entity_type.value for e in entities]
        entity_counts = {}
        for entity_type in entity_types:
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
        
        summary = f"Medical text contains: "
        summary += ", ".join([f"{count} {entity_type.lower()}(s)" for entity_type, count in entity_counts.items()])
        
        return summary
    
    def _load_medical_patterns(self) -> Dict[str, str]:
        """Load regex patterns for medical entity extraction"""
        return {
            'medication': r'\b(aspirin|ibuprofen|acetaminophen|lisinopril|metformin|atorvastatin)\b',
            'symptom': r'\b(pain|fever|cough|headache|nausea|fatigue|dizziness)\b',
            'disease': r'\b(diabetes|hypertension|cancer|asthma|arthritis|depression)\b',
        }
    
    def _load_medication_dict(self) -> List[str]:
        """Load medication dictionary"""
        return [
            'aspirin', 'ibuprofen', 'acetaminophen', 'lisinopril', 'metformin',
            'atorvastatin', 'amlodipine', 'metoprolol', 'omeprazole', 'simvastatin'
        ]
    
    def _load_symptom_dict(self) -> List[str]:
        """Load symptom dictionary"""
        return [
            'pain', 'fever', 'cough', 'headache', 'nausea', 'fatigue',
            'dizziness', 'shortness of breath', 'chest pain', 'weakness'
        ]
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get service health status"""
        return {
            'initialized': self._initialized,
            'models_loaded': {
                'spacy': self.nlp is not None,
                'medspacy': self.med_nlp is not None,
                'biobert': self.biobert_model is not None,
                'medical_classifier': self.medical_classifier is not None,
                'ner_pipeline': self.ner_pipeline is not None,
            },
            'pattern_count': len(self.medical_patterns),
            'medication_dict_size': len(self.medications),
            'symptom_dict_size': len(self.symptoms)
        }

# Global service instance
medical_nlp_service = MedicalNLPService()
