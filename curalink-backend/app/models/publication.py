from sqlalchemy import Column, String, DateTime, Text, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base

class Publication(Base):
    __tablename__ = "publications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    pubmed_id = Column(String(50), unique=True, index=True)
    title = Column(Text, nullable=False)
    abstract = Column(Text)
    authors = Column(ARRAY(String))
    journal = Column(String(200))
    publication_date = Column(DateTime)
    doi = Column(Text)
    keywords = Column(ARRAY(String))
    ai_summary = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
