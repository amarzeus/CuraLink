"""
Vector Database Service for CuraLink
Semantic search with Pinecone and Weaviate integration
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import uuid
import json
import numpy as np
from datetime import datetime

from sentence_transformers import SentenceTransformer
import pinecone
import weaviate

from app.core.config import settings
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)

class VectorDBType(Enum):
    """Vector database types"""
    PINECONE = "pinecone"
    WEAVIATE = "weaviate"
    FAISS = "faiss"

class DocumentType(Enum):
    """Document types for vector storage"""
    CLINICAL_TRIAL = "clinical_trial"
    PUBLICATION = "publication"
    EXPERT_PROFILE = "expert_profile"
    PATIENT_QUERY = "patient_query"
    FORUM_POST = "forum_post"
    RESEARCH_PAPER = "research_paper"

@dataclass
class VectorDocument:
    """Vector document structure"""
    id: str
    text: str
    metadata: Dict[str, Any]
    document_type: DocumentType
    embedding: Optional[np.ndarray] = None
    created_at: Optional[str] = None

@dataclass
class SearchResult:
    """Search result structure"""
    document: VectorDocument
    score: float
    relevance: str

class VectorDBService:
    """
    Advanced vector database service for semantic search
    """
    
    def __init__(self):
        # Sentence transformer for embeddings
        self.sentence_model = None
        
        # Vector database clients
        self.pinecone_client = None
        self.weaviate_client = None
        
        # Configuration
        self.embedding_dimension = 384  # For all-MiniLM-L6-v2
        self.primary_db = VectorDBType.PINECONE
        self.fallback_db = VectorDBType.WEAVIATE
        
        # Index names
        self.pinecone_indexes = {
            DocumentType.CLINICAL_TRIAL: "clinical-trials",
            DocumentType.PUBLICATION: "publications",
            DocumentType.EXPERT_PROFILE: "experts",
            DocumentType.PATIENT_QUERY: "patient-queries",
            DocumentType.FORUM_POST: "forum-posts",
            DocumentType.RESEARCH_PAPER: "research-papers"
        }
        
        # Statistics
        self.stats = {
            'documents_indexed': 0,
            'searches_performed': 0,
            'index_updates': 0,
            'errors': 0
        }
        
        self._initialized = False
    
    async def initialize(self):
        """Initialize vector database connections and models"""
        if self._initialized:
            return
        
        try:
            logger.info("Initializing vector database service...")
            
            # Initialize sentence transformer
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Sentence transformer loaded")
            
            # Initialize Pinecone
            await self._initialize_pinecone()
            
            # Initialize Weaviate
            await self._initialize_weaviate()
            
            self._initialized = True
            logger.info("Vector database service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector database service: {e}")
            raise
    
    async def _initialize_pinecone(self):
        """Initialize Pinecone client"""
        try:
            if settings.PINECONE_API_KEY:
                pinecone.init(
                    api_key=settings.PINECONE_API_KEY,
                    environment=settings.PINECONE_ENVIRONMENT
                )
                self.pinecone_client = pinecone
                logger.info("Pinecone client initialized")
                
                # Create indexes if they don't exist
                await self._create_pinecone_indexes()
            else:
                logger.warning("Pinecone API key not provided")
                
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
    
    async def _initialize_weaviate(self):
        """Initialize Weaviate client"""
        try:
            if settings.WEAVIATE_URL:
                auth_config = None
                if settings.WEAVIATE_API_KEY:
                    auth_config = weaviate.auth.AuthApiKey(api_key=settings.WEAVIATE_API_KEY)
                
                self.weaviate_client = weaviate.Client(
                    url=settings.WEAVIATE_URL,
                    auth_client_secret=auth_config
                )
                logger.info("Weaviate client initialized")
                
                # Create schema if needed
                await self._create_weaviate_schema()
            else:
                logger.warning("Weaviate URL not provided")
                
        except Exception as e:
            logger.error(f"Failed to initialize Weaviate: {e}")
    
    async def _create_pinecone_indexes(self):
        """Create Pinecone indexes for different document types"""
        for doc_type, index_name in self.pinecone_indexes.items():
            try:
                if index_name not in self.pinecone_client.list_indexes():
                    self.pinecone_client.create_index(
                        name=index_name,
                        dimension=self.embedding_dimension,
                        metric="cosine"
                    )
                    logger.info(f"Created Pinecone index: {index_name}")
            except Exception as e:
                logger.error(f"Failed to create Pinecone index {index_name}: {e}")
    
    async def _create_weaviate_schema(self):
        """Create Weaviate schema for medical documents"""
        schema = {
            "classes": [
                {
                    "class": "ClinicalTrial",
                    "description": "Clinical trial documents",
                    "properties": [
                        {"name": "title", "dataType": ["text"]},
                        {"name": "description", "dataType": ["text"]},
                        {"name": "conditions", "dataType": ["text"]},
                        {"name": "phase", "dataType": ["string"]},
                        {"name": "status", "dataType": ["string"]},
                        {"name": "location", "dataType": ["geoCoordinates"]},
                        {"name": "sourceUrl", "dataType": ["string"]},
                    ]
                },
                {
                    "class": "MedicalPublication",
                    "description": "Medical research publications",
                    "properties": [
                        {"name": "title", "dataType": ["text"]},
                        {"name": "abstract", "dataType": ["text"]},
                        {"name": "authors", "dataType": ["text"]},
                        {"name": "journal", "dataType": ["string"]},
                        {"name": "publicationDate", "dataType": ["date"]},
                        {"name": "doi", "dataType": ["string"]},
                        {"name": "keywords", "dataType": ["text"]},
                    ]
                },
                {
                    "class": "ExpertProfile",
                    "description": "Medical expert profiles",
                    "properties": [
                        {"name": "name", "dataType": ["text"]},
                        {"name": "specialties", "dataType": ["text"]},
                        {"name": "researchInterests", "dataType": ["text"]},
                        {"name": "institution", "dataType": ["string"]},
                        {"name": "location", "dataType": ["geoCoordinates"]},
                        {"name": "publications", "dataType": ["text"]},
                    ]
                }
            ]
        }
        
        try:
            # Check if schema already exists
            existing_classes = [cls["class"] for cls in self.weaviate_client.schema.get()["classes"]]
            
            for class_obj in schema["classes"]:
                if class_obj["class"] not in existing_classes:
                    self.weaviate_client.schema.create_class(class_obj)
                    logger.info(f"Created Weaviate class: {class_obj['class']}")
                    
        except Exception as e:
            logger.error(f"Failed to create Weaviate schema: {e}")
    
    async def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text"""
        if not self.sentence_model:
            await self.initialize()
        
        try:
            embedding = self.sentence_model.encode(text)
            return embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise
    
    async def index_document(self, document: VectorDocument) -> bool:
        """Index document in vector database"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Generate embedding if not provided
            if document.embedding is None:
                document.embedding = await self.generate_embedding(document.text)
            
            # Index in primary database
            success = await self._index_in_pinecone(document)
            
            # Fallback to secondary database if primary fails
            if not success:
                success = await self._index_in_weaviate(document)
            
            if success:
                self.stats['documents_indexed'] += 1
                
                # Cache document metadata
                cache_key = f"vector_doc:{document.id}"
                await cache_service.set(cache_key, {
                    'id': document.id,
                    'document_type': document.document_type.value,
                    'metadata': document.metadata,
                    'created_at': document.created_at
                }, ttl=86400)  # 24 hours
            
            return success
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Failed to index document {document.id}: {e}")
            return False
    
    async def _index_in_pinecone(self, document: VectorDocument) -> bool:
        """Index document in Pinecone"""
        try:
            if not self.pinecone_client:
                return False
            
            index_name = self.pinecone_indexes.get(document.document_type)
            if not index_name:
                return False
            
            index = self.pinecone_client.Index(index_name)
            
            # Prepare vector for Pinecone
            vector_data = {
                'id': document.id,
                'values': document.embedding.tolist(),
                'metadata': {
                    'text': document.text[:1000],  # Limit text length
                    **document.metadata
                }
            }
            
            # Upsert to Pinecone
            index.upsert(vectors=[vector_data])
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to index in Pinecone: {e}")
            return False
    
    async def _index_in_weaviate(self, document: VectorDocument) -> bool:
        """Index document in Weaviate"""
        try:
            if not self.weaviate_client:
                return False
            
            # Map document types to Weaviate classes
            class_mapping = {
                DocumentType.CLINICAL_TRIAL: "ClinicalTrial",
                DocumentType.PUBLICATION: "MedicalPublication",
                DocumentType.EXPERT_PROFILE: "ExpertProfile",
            }
            
            class_name = class_mapping.get(document.document_type)
            if not class_name:
                return False
            
            # Prepare data object for Weaviate
            data_object = {
                'title': document.metadata.get('title', ''),
                'description': document.text[:1000],  # Limit text length
                **document.metadata
            }
            
            # Create in Weaviate
            self.weaviate_client.data_object.create(
                data_object=data_object,
                class_name=class_name,
                uuid=document.id
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to index in Weaviate: {e}")
            return False
    
    async def search_similar(
        self,
        query: str,
        document_type: DocumentType,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """Search for similar documents"""
        if not self._initialized:
            await self.initialize()
        
        try:
            # Generate query embedding
            query_embedding = await self.generate_embedding(query)
            
            # Search in primary database
            results = await self._search_pinecone(query_embedding, document_type, top_k, filters)
            
            # Fallback to secondary database if no results
            if not results:
                results = await self._search_weaviate(query, document_type, top_k, filters)
            
            self.stats['searches_performed'] += 1
            return results
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Search failed: {e}")
            return []
    
    async def _search_pinecone(
        self,
        query_embedding: np.ndarray,
        document_type: DocumentType,
        top_k: int,
        filters: Optional[Dict[str, Any]]
    ) -> List[SearchResult]:
        """Search in Pinecone"""
        try:
            if not self.pinecone_client:
                return []
            
            index_name = self.pinecone_indexes.get(document_type)
            if not index_name:
                return []
            
            index = self.pinecone_client.Index(index_name)
            
            # Build filter
            pinecone_filter = None
            if filters:
                pinecone_filter = self._build_pinecone_filter(filters)
            
            # Query Pinecone
            response = index.query(
                vector=query_embedding.tolist(),
                top_k=top_k,
                filter=pinecone_filter,
                include_metadata=True
            )
            
            # Convert to search results
            results = []
            for match in response['matches']:
                document = VectorDocument(
                    id=match['id'],
                    text=match['metadata'].get('text', ''),
                    metadata=match['metadata'],
                    document_type=document_type,
                    embedding=None  # Not needed for search results
                )
                
                result = SearchResult(
                    document=document,
                    score=match['score'],
                    relevance=self._calculate_relevance(match['score'])
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Pinecone search failed: {e}")
            return []
    
    async def _search_weaviate(
        self,
        query: str,
        document_type: DocumentType,
        top_k: int,
        filters: Optional[Dict[str, Any]]
    ) -> List[SearchResult]:
        """Search in Weaviate"""
        try:
            if not self.weaviate_client:
                return []
            
            # Map document types to Weaviate classes
            class_mapping = {
                DocumentType.CLINICAL_TRIAL: "ClinicalTrial",
                DocumentType.PUBLICATION: "MedicalPublication",
                DocumentType.EXPERT_PROFILE: "ExpertProfile",
            }
            
            class_name = class_mapping.get(document_type)
            if not class_name:
                return []
            
            # Build query
            near_text = {"concepts": [query]}
            if filters:
                near_text["certainty"] = filters.get("certainty", 0.7)
            
            # Query Weaviate
            response = (
                self.weaviate_client.query
                .get(class_name, ["title", "description", "publicationDate", "specialties"])
                .with_near_text(near_text)
                .with_limit(top_k)
                .with_additional(["certainty", "id"])
                .do()
            )
            
            # Convert to search results
            results = []
            if "data" in response and "Get" in response["data"]:
                items = response["data"]["Get"].get(class_name, [])
                for item in items:
                    document = VectorDocument(
                        id=item["_additional"]["id"],
                        text=item.get("description", ""),
                        metadata=item,
                        document_type=document_type
                    )
                    
                    result = SearchResult(
                        document=document,
                        score=item["_additional"]["certainty"],
                        relevance=self._calculate_relevance(item["_additional"]["certainty"])
                    )
                    results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"Weaviate search failed: {e}")
            return []
    
    def _build_pinecone_filter(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Build Pinecone filter from filters dict"""
        pinecone_filter = {}
        
        for key, value in filters.items():
            if isinstance(value, str):
                pinecone_filter[key] = {"$eq": value}
            elif isinstance(value, list):
                pinecone_filter[key] = {"$in": value}
            elif isinstance(value, dict):
                pinecone_filter[key] = value
        
        return pinecone_filter
    
    def _calculate_relevance(self, score: float) -> str:
        """Calculate relevance category from score"""
        if score >= 0.9:
            return "very_high"
        elif score >= 0.8:
            return "high"
        elif score >= 0.7:
            return "medium"
        elif score >= 0.6:
            return "low"
        else:
            return "very_low"
    
    async def delete_document(self, document_id: str, document_type: DocumentType) -> bool:
        """Delete document from vector database"""
        try:
            # Delete from Pinecone
            success_pinecone = await self._delete_from_pinecone(document_id, document_type)
            
            # Delete from Weaviate
            success_weaviate = await self._delete_from_weaviate(document_id, document_type)
            
            # Remove from cache
            cache_key = f"vector_doc:{document_id}"
            await cache_service.delete(cache_key)
            
            return success_pinecone or success_weaviate
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Failed to delete document {document_id}: {e}")
            return False
    
    async def _delete_from_pinecone(self, document_id: str, document_type: DocumentType) -> bool:
        """Delete from Pinecone"""
        try:
            if not self.pinecone_client:
                return False
            
            index_name = self.pinecone_indexes.get(document_type)
            if not index_name:
                return False
            
            index = self.pinecone_client.Index(index_name)
            index.delete(ids=[document_id])
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete from Pinecone: {e}")
            return False
    
    async def _delete_from_weaviate(self, document_id: str, document_type: DocumentType) -> bool:
        """Delete from Weaviate"""
        try:
            if not self.weaviate_client:
                return False
            
            # Map document types to Weaviate classes
            class_mapping = {
                DocumentType.CLINICAL_TRIAL: "ClinicalTrial",
                DocumentType.PUBLICATION: "MedicalPublication",
                DocumentType.EXPERT_PROFILE: "ExpertProfile",
            }
            
            class_name = class_mapping.get(document_type)
            if not class_name:
                return False
            
            self.weaviate_client.data_object.delete(
                uuid=document_id,
                class_name=class_name
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete from Weaviate: {e}")
            return False
    
    async def get_document_by_id(self, document_id: str) -> Optional[VectorDocument]:
        """Get document by ID from cache or database"""
        # Try cache first
        cache_key = f"vector_doc:{document_id}"
        cached_doc = await cache_service.get(cache_key)
        
        if cached_doc:
            return VectorDocument(
                id=cached_doc['id'],
                text="",  # Text not cached
                metadata=cached_doc['metadata'],
                document_type=DocumentType(cached_doc['document_type']),
                created_at=cached_doc['created_at']
            )
        
        # TODO: Implement database retrieval
        return None
    
    async def update_document(self, document: VectorDocument) -> bool:
        """Update existing document"""
        try:
            # Delete old version
            await self.delete_document(document.id, document.document_type)
            
            # Index new version
            success = await self.index_document(document)
            
            if success:
                self.stats['index_updates'] += 1
            
            return success
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Failed to update document {document.id}: {e}")
            return False
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        return {
            'initialized': self._initialized,
            'stats': self.stats.copy(),
            'databases': {
                'pinecone': self.pinecone_client is not None,
                'weaviate': self.weaviate_client is not None,
                'primary': self.primary_db.value,
                'fallback': self.fallback_db.value
            },
            'indexes': list(self.pinecone_indexes.keys())
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check"""
        health = {
            'status': 'healthy',
            'databases': {},
            'timestamp': None
        }
        
        try:
            # Check Pinecone
            if self.pinecone_client:
                try:
                    indexes = self.pinecone_client.list_indexes()
                    health['databases']['pinecone'] = {
                        'status': 'healthy',
                        'indexes': len(indexes)
                    }
                except Exception as e:
                    health['databases']['pinecone'] = {
                        'status': 'unhealthy',
                        'error': str(e)
                    }
                    health['status'] = 'degraded'
            
            # Check Weaviate
            if self.weaviate_client:
                try:
                    nodes = self.weaviate_client.cluster.get_nodes_status()
                    health['databases']['weaviate'] = {
                        'status': 'healthy',
                        'nodes': len(nodes)
                    }
                except Exception as e:
                    health['databases']['weaviate'] = {
                        'status': 'unhealthy',
                        'error': str(e)
                    }
                    health['status'] = 'degraded'
            
            health['timestamp'] = datetime.utcnow().isoformat()
            
        except Exception as e:
            health['status'] = 'unhealthy'
            health['error'] = str(e)
        
        return health

# Global vector database service instance
vector_db_service = VectorDBService()
